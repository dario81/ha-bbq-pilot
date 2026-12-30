"""The integration in Home Assistant."""

from datetime import timedelta
import json
from pathlib import Path

import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed, async_mock_service

from custom_components.bbq_pilot.const import DOMAIN
from custom_components.bbq_pilot.diagnostics import async_get_config_entry_diagnostics
from custom_components.bbq_pilot.engine.cuts import CUTS
from custom_components.bbq_pilot.engine.pit import GRILLS
from custom_components.bbq_pilot.engine.session import Event
from custom_components.bbq_pilot.event import KINDS
from custom_components.bbq_pilot.messages import ANSWERS, MESSAGES, POSITIONS
from custom_components.bbq_pilot.notifications import async_notify
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .conftest import PROBES, show
from .kitchen import Kettle, Slab


def entity(hass, entry, key, place=None):
    """The id of an entity."""
    name = f"{entry.entry_id}_{place}_{key}" if place else f"{entry.entry_id}_{key}"
    return next(
        item.entity_id
        for item in er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
        if item.unique_id == name
    )


async def do(hass, domain, service, entity_id, **data):
    """Use an entity."""
    await hass.services.async_call(domain, service, {"entity_id": entity_id, **data}, blocking=True)


async def choose(hass, entry, key, option, place=None):
    """Choose an option."""
    await do(hass, "select", "select_option", entity(hass, entry, key, place), option=option)


async def tick(hass, freezer, seconds=30):
    """Let some time go by."""
    freezer.tick(timedelta(seconds=seconds))
    async_fire_time_changed(hass)
    await hass.async_block_till_done(wait_background_tasks=True)


async def test_setup(hass, caplog, grill) -> None:
    """Every probe has its job, and there is a place for each one."""
    devices = dr.async_entries_for_config_entry(dr.async_get(hass), grill.entry_id)
    assert sorted(device.name for device in devices) == ["BBQ", "Carne 1", "Carne 2", "Carne 3"]
    assert "will stop working" not in caplog.text
    assert len({device.via_device_id for device in devices}) == 2
    assert grill.runtime_data.jobs == dict(zip(PROBES, ["pit", "meat_1", "meat_2"], strict=True))
    assert hass.states.get(entity(hass, grill, "cook")).state == "off"
    # The temperatures are there also when not cooking
    assert hass.states.get(entity(hass, grill, "temperature")).state == "20.0"
    assert hass.states.get(entity(hass, grill, "advice")).state == "unknown"


async def test_name_of_a_probe_that_is_late(hass, grill) -> None:
    """When its thermometer starts later, the name comes from the registry."""
    late = er.async_get(hass).async_get_or_create("sensor", "ink", "x", original_name="Slow probe")
    assert grill.runtime_data.probe_name(late.entity_id) == "Slow probe"
    assert grill.runtime_data.probe_name("sensor.nobody") == "sensor.nobody"


async def test_config_flow(hass) -> None:
    """Add a grill, and change its probes."""
    show(hass, "sensor.a", 20)
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    flow = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"name": "Weber", "grill": "weber_master_touch"}
    )
    assert flow["step_id"] == "probes"
    failed = await hass.config_entries.flow.async_configure(flow["flow_id"], {"probes": [], "band": 8})
    assert failed["errors"] == {"probes": "no_probes"}
    done = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"probes": ["sensor.a"], "band": 6}
    )
    await hass.async_block_till_done()
    entry = done["result"]
    assert (entry.title, entry.data, entry.options["band"]) == ("Weber", {"grill": "weber_master_touch"}, 6)

    many = [f"sensor.p{index}" for index in range(9)]
    for probe in many:
        show(hass, probe, 20)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    own = entity(hass, entry, "temperature")
    failed = await hass.config_entries.options.async_configure(flow["flow_id"], {"probes": [own], "band": 8})
    assert failed["errors"] == {"probes": "own_probes"}
    await hass.config_entries.options.async_configure(flow["flow_id"], {"probes": many, "band": 8})
    await hass.async_block_till_done()
    assert len(entry.runtime_data.places) == 9
    # With fewer probes, the places that are left over go away
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(flow["flow_id"], {"probes": many[:2], "band": 8})
    await hass.async_block_till_done()
    assert len(dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)) == 3


async def test_whole_cook(hass, grill, freezer) -> None:
    """Cook a picanha as told by the phone, with a restart in the middle."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    await choose(hass, grill, "cut", "picanha", "meat_1")
    assert hass.states.get(entity(hass, grill, "doneness", "meat_1")).state == "medium_rare"
    await choose(hass, grill, "doneness", "medium", "meat_1")
    assert hass.states.get(entity(hass, grill, "meat_target", "meat_1")).state == "60.0"
    await do(hass, "number", "set_value", entity(hass, grill, "target"), value=125)
    kettle, meat = Kettle(charcoal=5), Slab(0.052)
    kettle.run(900)
    show(hass, PROBES[0], kettle.reading)
    show(hass, PROBES[1], meat.core)
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))

    answered = 0
    for minute in range(240):
        # One in Fahrenheit, to be sure
        show(hass, PROBES[0], kettle.reading * 1.8 + 32, "°F")
        show(hass, PROBES[1], meat.core)
        await tick(hass, freezer, 60)
        for call in sent[answered:]:
            for action in call.data["data"]["actions"]:
                hass.bus.async_fire("mobile_app_notification_action", {"action": action["action"]})
        answered = len(sent)
        await hass.async_block_till_done(wait_background_tasks=True)
        pilot = grill.runtime_data
        kettle.bottom, kettle.top = pilot.vents
        off = pilot.joint("meat_1").removed is not None
        kettle.run(60)
        meat.cook(22 if off else kettle.air, 60, 7 if off else 17)
        if minute == 40:
            left = int(hass.states.get(entity(hass, grill, "time_left", "meat_1")).state)
            assert 10 < left < 120
            assert await hass.config_entries.async_reload(grill.entry_id)
            await hass.async_block_till_done()
            assert abs(int(hass.states.get(entity(hass, grill, "time_left", "meat_1")).state) - left) <= 3
        if hass.states.get(entity(hass, grill, "phase", "meat_1")).state == "ready":
            break
    titles = [call.data["title"] for call in sent]
    about = [title for title in titles if title.startswith("Picanha intera")]
    assert [title.split(": ")[1] for title in about] == ["ci siamo quasi", "togli adesso", "pronto"]
    assert any(title.startswith("Prese: ") for title in titles)
    phase = hass.states.get(entity(hass, grill, "phase", "meat_1"))
    assert 57 < phase.attributes["highest"] < 65

    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    diary = await hass.services.async_call(
        DOMAIN, "get_diary", {"config_entry_id": grill.entry_id}, blocking=True, return_response=True
    )
    (page,) = diary["cooks"]
    assert page["meats"][0]["cut"] == "picanha"
    assert page["moves"] >= 1
    assert [way["strategy"] for way in page["strategies"]] == ["bottom"]
    assert grill.runtime_data.learnt
    log = await hass.services.async_call(
        DOMAIN,
        "get_diary",
        {"config_entry_id": grill.entry_id, "cook": page["id"]},
        blocking=True,
        return_response=True,
    )
    assert len(log["log"]) > 100

    # Ended by mistake
    await hass.services.async_call(DOMAIN, "resume_cook", {"config_entry_id": grill.entry_id}, blocking=True)
    assert hass.states.get(entity(hass, grill, "cook")).state == "on"
    assert hass.states.get(entity(hass, grill, "phase", "meat_1")).state == "ready"
    assert grill.runtime_data.diary == []
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(
            DOMAIN, "resume_cook", {"config_entry_id": grill.entry_id}, blocking=True
        )


async def test_changes_while_cooking(hass, grill, freezer) -> None:
    """Probes and meats can change at any time."""
    pilot = grill.runtime_data
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    assert pilot.session.jobs == {PROBES[0]: "pit", PROBES[1]: "meat_1"}
    # A second meat gets the probe that was waiting for it
    await choose(hass, grill, "cut", "brisket", "meat_2")
    assert pilot.session.jobs[PROBES[2]] == "meat_2"
    # Both probes in the first one, and the second one goes away
    await choose(hass, grill, f"{PROBES[2]}_job", "meat_1")
    await choose(hass, grill, "cut", "none", "meat_2")
    assert list(pilot.session.joints) == ["meat_1"]
    assert pilot.session.jobs[PROBES[2]] == "meat_1"
    await choose(hass, grill, "bottom_vent", "25")
    await choose(hass, grill, "top_vent", "62")
    assert (pilot.session.pit.vents.bottom, pilot.session.pit.vents.top) == (0.25, 0.625)
    await choose(hass, grill, "strategy", "weber")
    assert (pilot.strategy, pilot.session.pit.strategy) == ("weber", "weber")
    await do(hass, "switch", "turn_on", entity(hass, grill, "wrapped", "meat_1"))
    assert pilot.joint("meat_1").wrapped
    # A thermometer that turns off
    hass.states.async_set(PROBES[1], "unavailable")
    hass.states.async_set(PROBES[2], "unknown")
    await tick(hass, freezer)
    assert hass.states.get(entity(hass, grill, "core", "meat_1")).state == "unknown"


async def test_outside(hass, grill, freezer) -> None:
    """The weather is followed."""
    hass.states.async_set("weather.home", "sunny", {"temperature": 50, "temperature_unit": "°F"})
    hass.config_entries.async_update_entry(grill, options={**grill.options, "outside": "weather.home"})
    await hass.async_block_till_done()
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    assert grill.runtime_data.session.pit.outside == pytest.approx(10)
    hass.states.async_set("weather.home", "sunny", {"temperature": 41, "temperature_unit": "°F"})
    await tick(hass, freezer)
    assert grill.runtime_data.session.pit.outside == pytest.approx(5)


async def test_every_alert(hass, grill) -> None:
    """All the messages can be written, in every language."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    await choose(hass, grill, "cut", "brisket", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    pilot = grill.runtime_data
    for language in MESSAGES:
        hass.config.language = language
        for kind in KINDS:
            pilot.said = {}
            meat = "meat_1" if "{meat}" in MESSAGES[language].get(kind, ("",))[0] else None
            probe = PROBES[1] if "{probe}" in MESSAGES[language].get(kind, ("",))[0] else None
            await async_notify(pilot, Event(0, kind, meat, probe), grill.options["notify"])
    await hass.async_block_till_done()
    # Moves of the vents are told only when there are some, and the lid never
    assert len(sent) == 2 * (len(KINDS) - 4)
    assert not any("{" in call.data["message"] + call.data["title"] for call in sent)
    # An old answer does no harm
    for action in ("vents.x.y", "remove.meat_9", "what", "remove"):
        hass.bus.async_fire(
            "mobile_app_notification_action", {"action": f"{DOMAIN}.{grill.entry_id}.{action}"}
        )
    await hass.async_block_till_done()


async def test_bad_probes(hass, grill, freezer) -> None:
    """Two probes on the grill: one jumps, then goes quiet."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    await choose(hass, grill, f"{PROBES[1]}_job", "pit")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    job = entity(hass, grill, f"{PROBES[1]}_job")
    for step in range(40):
        show(hass, PROBES[0], 110 + step % 2)
        show(hass, PROBES[1], 116 + (40 if step in (20, 30) else step % 2))
        await tick(hass, freezer)
        if step > 5:
            assert 112 < float(hass.states.get(entity(hass, grill, "temperature")).state) < 115
        assert hass.states.get(job).attributes["problem"] == ("jumpy" if step > 30 else None)
    hass.states.async_set(PROBES[1], "unavailable")
    for step in range(12):
        show(hass, PROBES[0], 110 + step % 2)
        await tick(hass, freezer)
        assert 112 < float(hass.states.get(entity(hass, grill, "temperature")).state) < 115
    assert hass.states.get(job).attributes["problem"] == "lost_probe"
    alert = hass.states.get(entity(hass, grill, "alert")).attributes
    assert (alert["event_type"], alert["probe"], alert["job"]) == ("lost_probe", PROBES[1], "pit")
    titles = [call.data["title"] for call in sent]
    assert [title.split(": ")[1] for title in titles if "ink" in title] == [
        "letture inaffidabili",
        "non risponde",
    ]


async def test_card(hass, grill, freezer, hass_ws_client) -> None:
    """The card gets everything, and again at every change."""
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe"})
    assert (await client.receive_json())["success"]
    first = (await client.receive_json())["event"]
    assert not first["running"]
    assert first["meats"] == []
    assert first["entities"]["meat_1_cut"] == entity(hass, grill, "cut", "meat_1")
    await choose(hass, grill, "cut", "picanha", "meat_1")
    meat = (await client.receive_json())["event"]["meats"][0]
    # With the temperature of the grill that suits it
    assert (meat["cut"], meat["grill"]) == ("picanha", 130)
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    for minute in range(20):
        show(hass, PROBES[0], 100 + minute)
        show(hass, PROBES[1], 10 + minute)
        await tick(hass, freezer, 60)
    # The pretend time closes the connections
    client = await hass_ws_client(hass)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe", "entry_id": grill.entry_id})
    assert (await client.receive_json())["success"]
    last = (await client.receive_json())["event"]
    assert last["advice"]["curve"][0][1] == pytest.approx(119, abs=3)
    assert last["meats"][0]["history"][-1][1] == 29
    assert last["meats"][0]["curve"][-1][0] == pytest.approx(last["meats"][0]["remove_at"], abs=300)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe", "entry_id": "no"})
    assert not (await client.receive_json())["success"]


async def test_diagnostics(hass, grill) -> None:
    """Neither the names of the probes nor the phones are in it."""
    await choose(hass, grill, "cut", "brisket", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    text = json.dumps(await async_get_config_entry_diagnostics(hass, grill))
    assert "sensor." not in text
    assert "mobile_app" not in text


async def test_remove(hass, grill, hass_storage) -> None:
    """Nothing is left behind."""
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    assert any(key.startswith(DOMAIN) for key in hass_storage)
    await hass.config_entries.async_remove(grill.entry_id)
    assert not any(key.startswith(DOMAIN) for key in hass_storage)


def test_translations() -> None:
    """Every language says everything."""
    folder = Path(__file__).parent.parent / "custom_components" / DOMAIN
    english = json.loads((folder / "strings.json").read_text(encoding="utf-8"))

    def names(tree, path=""):
        if not isinstance(tree, dict):
            return {path}
        return {name for key, value in tree.items() for name in names(value, f"{path}/{key}")}

    for file in (folder / "translations").iterdir():
        assert names(json.loads(file.read_text(encoding="utf-8"))) == names(english), file.name
    select = english["entity"]["select"]
    assert set(select["cut"]["state"]) == {"none", *CUTS}
    assert {name for cut in CUTS.values() for name in cut.doneness} | {"other"} == set(
        select["doneness"]["state"]
    )
    for grill in GRILLS.values():
        for which in ("bottom", "top"):
            positions = {str(round(value * 100)) for value in getattr(grill, which)}
            assert positions <= set(select[f"{which}_vent"]["state"])
    assert set(english["entity"]["event"]["alert"]["state_attributes"]["event_type"]["state"]) == set(KINDS)
    for table in (MESSAGES, POSITIONS, ANSWERS):
        for words in table.values():
            assert words.keys() == table["en"].keys()
