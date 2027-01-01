"""The integration in Home Assistant."""

from datetime import timedelta
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.bbq_pilot.card import WATCHING, snapshot
from custom_components.bbq_pilot.const import DOMAIN
from custom_components.bbq_pilot.diagnostics import async_get_config_entry_diagnostics
from custom_components.bbq_pilot.engine.cuts import CUTS
from custom_components.bbq_pilot.engine.pit import GRILLS
from custom_components.bbq_pilot.engine.session import Event, Session
from custom_components.bbq_pilot.event import KINDS
from custom_components.bbq_pilot.messages import ANSWERS, MESSAGES, POSITIONS
from custom_components.bbq_pilot.notifications import async_notify
from custom_components.bbq_pilot.own_cuts import MOST_CUTS, USUAL, own_cuts, save_cut
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .conftest import PROBES, show
from .kitchen import GasGrill, Kettle, PelletGrill, Slab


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
    # Moves are told only when there are some, and the lid never
    assert len(sent) == 2 * (len(KINDS) - 6)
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
    assert last["meats"][0]["pace"] == pytest.approx(60, abs=1)
    pace = hass.states.get(entity(hass, grill, "pace", "meat_1"))
    assert float(pace.state) == pytest.approx(60, abs=1)
    assert pace.attributes["unit_of_measurement"] == "°C/h"
    assert "trend" in pace.attributes
    assert last["meats"][0]["curve"][-1][0] == pytest.approx(last["meats"][0]["remove_at"], abs=300)
    await client.send_json_auto_id({"type": f"{DOMAIN}/subscribe", "entry_id": "no"})
    assert not (await client.receive_json())["success"]


async def test_past_cooks(hass, grill, freezer, hass_ws_client) -> None:
    """A cook of the diary can be looked at again, judged and deleted."""
    pilot = grill.runtime_data
    await choose(hass, grill, "charcoal", "snake")
    await choose(hass, grill, "cut", "picanha", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    assert pilot.session.pit.charcoal == "snake"
    for minute in range(20):
        show(hass, PROBES[0], 100 + minute)
        show(hass, PROBES[1], 10 + minute)
        await tick(hass, freezer, 60)
    client = await hass_ws_client(hass)

    async def ask(what: str, **data):
        await client.send_json_auto_id({"type": f"{DOMAIN}/{what}", **data})
        return await client.receive_json()

    # The vent was already there: it isn't a move
    assert (await ask("correct", control="bottom", value=0.25))["success"]
    assert pilot.vents[0] == pilot.session.pit.vents.bottom == 0.25
    assert pilot.session.pit.moved is None
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    (page,) = pilot.diary
    assert (page["charcoal"], page["moves"]) == ("snake", 0)

    told = (await ask("cook", cook=page["id"]))["result"]
    assert told["air"][-1][1] == 119
    assert told["vents"][-1][1:] == [[0.25, pilot.vents[1]], True]
    assert (told["meats"][0]["cut"], told["meats"][0]["highest"]) == ("picanha", 29)
    assert told["meats"][0]["paces"][-1][1] == pytest.approx(60, abs=1)
    assert (await ask("note", cook=page["id"], note=" Good ", stars=4))["success"]
    assert (pilot.diary[0]["note"], pilot.diary[0]["stars"]) == ("Good", 4)
    assert not (await ask("note", cook=page["id"], note="", stars=6))["success"]
    assert "Good" not in json.dumps(await async_get_config_entry_diagnostics(hass, grill))

    for what, more in (("cook", {}), ("note", {"note": "", "stars": 0}), ("erase", {})):
        assert (await ask(what, cook="no", **more))["error"]["code"] == "not_found"
    assert (await ask("erase", cook=page["id"]))["success"]
    assert pilot.diary == []
    assert await pilot.async_log(page["id"]) is None


async def test_meat_buttons(hass, grill, freezer) -> None:
    """The meat goes on, and later its probe is moved."""
    pilot = grill.runtime_data
    placed, moved = (entity(hass, grill, key, "meat_1") for key in ("placed", "moved"))
    assert hass.states.get(placed).state == "unavailable"
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    hass.states.async_remove(PROBES[1])
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    assert hass.states.get(placed).state != "unavailable"
    assert hass.states.get(moved).state == "unavailable"
    await do(hass, "button", "press", placed)
    assert snapshot(pilot)["meats"][0]["placed"] == pilot.joint("meat_1").placed is not None
    for minute in range(5):
        show(hass, PROBES[1], 5 + minute)
        await tick(hass, freezer, 60)
    await do(hass, "button", "press", moved)
    assert pilot.joint("meat_1").moved
    with pytest.raises(ServiceValidationError):
        await pilot.async_note_meat("meat_2", "move")


async def test_oven(hass, grill, freezer, hass_ws_client) -> None:
    """The meat goes on in an oven, and a spot of it is behind."""
    pilot = grill.runtime_data
    inside, heat, removed, behind = (
        entity(hass, grill, key, "meat_1") for key in ("in_oven", "oven", "removed", "behind")
    )
    assert hass.states.get(heat).state == "unavailable"
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    assert float(hass.states.get(heat).state) == 125
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    for minute in range(10):
        show(hass, PROBES[0], 110)
        show(hass, PROBES[1], 20 + minute)
        await tick(hass, freezer, 60)
    client = await hass_ws_client(hass)

    async def oven(**data):
        await client.send_json_auto_id({"type": f"{DOMAIN}/oven", "wrapped": True, **data})
        return await client.receive_json()

    assert (await oven(place="meat_2", degrees=130))["error"]["code"] == "no_meat"
    assert not (await oven(place="meat_1", degrees=20))["success"]
    assert (await oven(place="meat_1", degrees=130))["success"]
    joint = pilot.joint("meat_1")
    assert joint.oven == 130
    assert joint.wrapped is not None
    assert hass.states.get(inside).state == "on"
    told = snapshot(pilot)
    assert told["idle"]
    assert "advice" not in told
    assert (told["meats"][0]["in_oven"], told["meats"][0]["oven"]) == (True, 130)
    await do(hass, "number", "set_value", heat, value=140)
    assert joint.oven == 140
    moves = len(joint.ovens)
    await do(hass, "switch", "turn_on", inside)
    assert len(joint.ovens) == moves
    await do(hass, "switch", "turn_on", removed)
    assert hass.states.get(inside).state == "off"
    await do(hass, "button", "press", behind)
    assert joint.removed is None
    assert hass.states.get(inside).state == "on"
    await do(hass, "switch", "turn_off", inside)
    assert joint.oven is None
    assert not snapshot(pilot)["idle"]
    # What was chosen for the oven is there also after a restart
    await hass.config_entries.async_reload(grill.entry_id)
    await hass.async_block_till_done()
    assert float(hass.states.get(heat).state) == 140


async def warm(hass, grill, freezer, minutes, every=1, **probes):
    """Let some minutes go by, with readings that change: where each begins, and how fast it goes."""
    for minute in range(0, minutes, every):
        for name, (begin, step) in probes.items():
            show(hass, f"sensor.{name}", round(begin + minute * step, 1))
        await tick(hass, freezer, 60 * every)


async def to_oven(hass, grill, freezer):
    """A pulled pork smoked for a while, and moved to the oven."""
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await warm(hass, grill, freezer, 40, ink_1=(110, 0.01), ink_2=(20, 1))
    await do(hass, "switch", "turn_on", entity(hass, grill, "in_oven", "meat_1"))


async def test_another_cook_on_the_grill(hass, grill, freezer, hass_storage) -> None:
    """The meat in the oven goes on by itself, with restarts, and each cook has its page."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    pilot = grill.runtime_data
    button, finished = entity(hass, grill, "next_cook"), entity(hass, grill, "finished", "meat_1")
    assert {hass.states.get(name).state for name in (button, finished)} == {"unavailable"}
    with pytest.raises(ServiceValidationError, match="all the meat is in the oven"):
        await pilot.async_next()
    await to_oven(hass, grill, freezer)
    first = pilot.session
    assert hass.states.get(button).state != "unavailable"
    with pytest.raises(ServiceValidationError, match="by itself"):
        await pilot.async_finish("meat_1")
    await warm(hass, grill, freezer, 5, ink_1=(80, -2), ink_2=(60, 1))

    await do(hass, "button", "press", button)
    assert pilot.away == [first]
    assert pilot.session is not first
    assert hass.states.get(button).state == "unavailable"
    assert hass.states.get(finished).state != "unavailable"
    assert pilot.learnt is None  # It didn't last an hour
    # It begins clean
    assert pilot.session.log[0][0] > first.log[0][0]
    assert pilot.session.joints == {}
    assert len(pilot.session.air) == 1
    assert pilot.session.jobs == {PROBES[0]: "pit"}
    assert first.jobs == {PROBES[0]: "off", PROBES[1]: "meat_1"}
    # The same cut, in another place
    await choose(hass, grill, "cut", "pulled_pork", "meat_2")
    await do(hass, "number", "set_value", entity(hass, grill, "target"), value=130)
    assert (pilot.session.target, first.target) == (130, 110)
    await warm(hass, grill, freezer, 15, ink_1=(130, 0.01), ink_2=(65, 1), other_1=(10, 1))
    assert pilot.temperature("meat_1") == 79
    assert pilot.temperature("meat_2") == 24
    assert pilot.joint("meat_1").plan is not None
    told = snapshot(pilot)
    assert [("since" in meat, meat["in_oven"]) for meat in told["meats"]] == [(True, True), (False, False)]
    assert (told["idle"], told["meats"][0]["since"]) == (False, first.log[0][0])
    assert told["air"][0][0] >= round(pilot.session.log[0][0])

    # What is done to one doesn't touch the other
    await do(hass, "number", "set_value", entity(hass, grill, "oven", "meat_1"), value=150)
    await do(hass, "switch", "turn_on", entity(hass, grill, "wrapped", "meat_1"))
    assert (pilot.joint("meat_1").oven, pilot.joint("meat_2").oven) == (150, None)
    assert pilot.joint("meat_2").wrapped is None
    await do(hass, "number", "set_value", entity(hass, grill, "meat_target", "meat_1"), value=92)
    assert (pilot.joint("meat_1").target, pilot.joint("meat_2").target) == (92, 95)
    with pytest.raises(ServiceValidationError, match="Another cook is on the grill"):
        await do(hass, "switch", "turn_off", entity(hass, grill, "in_oven", "meat_1"))
    with pytest.raises(ServiceValidationError, match="Another cook is on the grill"):
        await do(hass, "button", "press", entity(hass, grill, "placed", "meat_1"))
    assert pilot.joint("meat_1").oven == 150

    # A restart
    before = {place: (pilot.joint(place).core, pilot.joint(place).ovens) for place in ("meat_1", "meat_2")}
    assert await hass.config_entries.async_reload(grill.entry_id)
    await hass.async_block_till_done()
    pilot = grill.runtime_data
    assert len(pilot.away) == 1
    assert pilot.detached("meat_1") is pilot.away[0]
    for place, (core, ovens) in before.items():
        assert pilot.joint(place).core[: len(core)] == core
        assert pilot.joint(place).ovens == ovens
    assert "sensor." not in json.dumps(await async_get_config_entry_diagnostics(hass, grill))

    # Its alerts come, and their buttons work
    sent.clear()
    await warm(hass, grill, freezer, 14, ink_1=(130, 0.01), ink_2=(80, 1), other_1=(25, 0.5))
    titles = [call.data["title"] for call in sent if "carne 1" in call.data["title"]]
    assert [title.split(": ")[1] for title in titles] == ["ci siamo quasi", "togli adesso"]
    event = hass.states.get(entity(hass, grill, "alert")).attributes
    assert (event["event_type"], event["meat"]) == ("remove", "meat_1")
    (action,) = sent[-1].data["data"]["actions"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": action["action"]})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert pilot.joint("meat_1").removed is not None
    # Another spot is behind, and in the oven again
    await do(hass, "button", "press", entity(hass, grill, "behind", "meat_1"))
    assert (pilot.joint("meat_1").removed, pilot.joint("meat_1").oven) == (None, 150)
    await do(hass, "switch", "turn_on", entity(hass, grill, "removed", "meat_1"))

    # The cook on the grill ends first
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    assert hass.states.get(entity(hass, grill, "cook")).state == "off"
    assert [[meat["cut"] for meat in page["meats"]] for page in pilot.diary] == [["pulled_pork"]]
    assert pilot.diary[0]["target"] == 130
    assert hass.states.get(entity(hass, grill, "phase", "meat_1")).state == "resting"
    assert hass.states.get(entity(hass, grill, "phase", "meat_2")).state == "unknown"
    # Also with nothing on the grill it survives a restart
    assert await hass.config_entries.async_reload(grill.entry_id)
    await hass.async_block_till_done()
    pilot = grill.runtime_data
    assert pilot.session is None
    assert hass.states.get(entity(hass, grill, "phase", "meat_1")).state == "resting"
    sent.clear()
    await warm(hass, grill, freezer, 70, 3, ink_2=(92, -0.2))
    assert hass.states.get(entity(hass, grill, "phase", "meat_1")).state == "ready"
    assert [call.data["title"] for call in sent] == ["Pulled pork (spalla, coppa): pronto"]

    await do(hass, "button", "press", entity(hass, grill, "finished", "meat_1"))
    assert (pilot.away, pilot.joint("meat_1"), list(pilot.meats)) == ([], None, ["meat_2"])
    assert hass.states.get(entity(hass, grill, "cut", "meat_1")).state == "none"
    oven, fire = pilot.diary
    assert (oven["target"], oven["oven"], fire["oven"]) == (110, True, False)
    assert oven["begun"] < fire["begun"]
    for page, place, degrees in ((oven, "meat_1", 110), (fire, "meat_2", 130)):
        told = await pilot.async_story(page["id"])
        assert list(told.joints) == [place]
        assert told.air[-1][1] == pytest.approx(degrees, abs=1)
        assert told.joints[place].core[0][1] == (20 if place == "meat_1" else 10)
        assert ("oven" in {mark[1] for mark in told.marks}) is (place == "meat_1")
    assert not hass_storage[f"{DOMAIN}.{grill.entry_id}.now"]["data"]["away"]


async def test_meat_in_the_oven_ends_first(hass, grill, freezer) -> None:
    """Its place and its probe are free, and a wrong end can be taken back."""
    pilot = grill.runtime_data
    await to_oven(hass, grill, freezer)
    await do(hass, "button", "press", entity(hass, grill, "next_cook"))
    first, running = pilot.away[0], pilot.session
    await do(hass, "button", "press", entity(hass, grill, "finished", "meat_1"))
    assert pilot.session is running
    assert (pilot.away, len(pilot.diary)) == ([], 1)
    assert PROBES[1] not in running.jobs  # Until there is other meat there
    resume = {"config_entry_id": grill.entry_id}
    await hass.services.async_call(DOMAIN, "resume_cook", resume, blocking=True)
    assert pilot.session is running
    assert pilot.joint("meat_1").core[:40] == first.joints["meat_1"].core[:40]
    assert pilot.joint("meat_1").oven == 125
    assert (pilot.meats["meat_1"]["cut"], pilot.diary) == ("pulled_pork", [])
    # Taken off the list it goes in the diary too, and other meat takes its place
    await choose(hass, grill, "cut", "none", "meat_1")
    assert (pilot.away, len(pilot.diary)) == ([], 1)
    await choose(hass, grill, "cut", "picanha", "meat_1")
    assert pilot.cook("meat_1") is running
    assert running.jobs[PROBES[1]] == "meat_1"
    with pytest.raises(ServiceValidationError, match="used by other meat"):
        await hass.services.async_call(DOMAIN, "resume_cook", resume, blocking=True)
    # The cook on the grill isn't resumed over another one
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    with pytest.raises(ServiceValidationError, match="no cook to resume"):
        await hass.services.async_call(DOMAIN, "resume_cook", resume, blocking=True)


async def test_many_meats_in_the_oven(hass, grill, freezer) -> None:
    """Two go on together, a third has rested; probes are moved by hand."""
    pilot = grill.runtime_data
    for place, cut in (("meat_1", "pulled_pork"), ("meat_2", "brisket"), ("meat_3", "picanha")):
        await choose(hass, grill, "cut", cut, place)
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await warm(hass, grill, freezer, 10, ink_1=(110, 0.1), ink_2=(20, 1), other_1=(20, 1))
    for place in ("meat_1", "meat_2"):
        await do(hass, "switch", "turn_on", entity(hass, grill, "in_oven", place))
    await do(hass, "switch", "turn_on", entity(hass, grill, "removed", "meat_3"))
    await warm(hass, grill, freezer, 30, 3, ink_1=(110, 0.1), ink_2=(30, 0.5), other_1=(30, 0.5))
    assert pilot.joint("meat_3").phase == "ready"
    await do(hass, "button", "press", entity(hass, grill, "next_cook"))
    (first,) = pilot.away
    assert pilot.detached("meat_1") is pilot.detached("meat_2") is first
    # What was ready leaves its place, but not the diary
    assert (pilot.joint("meat_3"), pilot.diary) == (None, [])
    await choose(hass, grill, "cut", "picanha", "meat_3")
    assert pilot.cook("meat_3") is pilot.session
    # A probe goes from the oven to the grill, and back
    await choose(hass, grill, f"{PROBES[2]}_job", "meat_3")
    assert (first.jobs[PROBES[2]], pilot.session.jobs[PROBES[2]]) == ("off", "meat_3")
    await tick(hass, freezer)
    assert pilot.joint("meat_3").core
    assert hass.states.get(entity(hass, grill, "core", "meat_2")).state == "unknown"
    await choose(hass, grill, f"{PROBES[2]}_job", "meat_2")
    assert (first.jobs[PROBES[2]], pilot.session.jobs[PROBES[2]]) == ("meat_2", "off")

    # One is over: the other goes on, also after a restart
    await do(hass, "button", "press", entity(hass, grill, "finished", "meat_2"))
    assert pilot.diary == []
    assert await hass.config_entries.async_reload(grill.entry_id)
    await hass.async_block_till_done()
    pilot = grill.runtime_data
    assert pilot.joint("meat_2") is None
    assert pilot.detached("meat_1")
    # The grill is free again: the meat goes back on it, with its cook
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    await do(hass, "switch", "turn_off", entity(hass, grill, "in_oven", "meat_1"))
    assert pilot.away == []
    assert hass.states.get(entity(hass, grill, "cook")).state == "on"
    assert pilot.session.jobs[PROBES[0]] == "pit"
    assert not pilot.session.idle
    await tick(hass, freezer)
    assert pilot.advice
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    assert [meat["cut"] for meat in pilot.diary[0]["meats"]] == ["pulled_pork", "brisket"]
    assert len(pilot.diary) == 2
    assert list(pilot.meats) == ["meat_1"]  # Not the one chosen for the cook in between


async def test_other_meat_after_the_oven(hass, grill, freezer) -> None:
    """Choosing another cut for meat that was taken off ends it, and the new one is on the grill."""
    pilot = grill.runtime_data
    await to_oven(hass, grill, freezer)
    await do(hass, "switch", "turn_on", entity(hass, grill, "removed", "meat_1"))
    await do(hass, "button", "press", entity(hass, grill, "next_cook"))
    await choose(hass, grill, "cut", "brisket", "meat_1")
    assert (pilot.away, pilot.joint("meat_1").cut.key) == ([], "brisket")
    assert pilot.joint("meat_1").core == [] or pilot.joint("meat_1").core[0][0] >= pilot.session.log[0][0]
    assert pilot.diary[0]["meats"][0]["cut"] == "pulled_pork"
    # When all the meat is ready the cook before simply ends
    await do(hass, "switch", "turn_on", entity(hass, grill, "in_oven", "meat_1"))
    await do(hass, "switch", "turn_on", entity(hass, grill, "removed", "meat_1"))
    await warm(hass, grill, freezer, 70, 3, ink_2=(50, -0.1))
    assert pilot.joint("meat_1").phase == "ready"
    await do(hass, "button", "press", entity(hass, grill, "next_cook"))
    assert (pilot.away, pilot.meats, len(pilot.diary)) == ([], {}, 2)


async def test_fewer_probes_with_meat_in_the_oven(hass, grill, freezer) -> None:
    """The place goes away, and what was cooked there is in the diary."""
    pilot = grill.runtime_data
    await choose(hass, grill, f"{PROBES[1]}_job", "meat_3")
    await choose(hass, grill, "cut", "pulled_pork", "meat_3")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await warm(hass, grill, freezer, 10, ink_1=(110, 0.1), ink_2=(20, 1))
    await do(hass, "switch", "turn_on", entity(hass, grill, "in_oven", "meat_3"))
    await do(hass, "button", "press", entity(hass, grill, "next_cook"))
    hass.config_entries.async_update_entry(grill, options={**grill.options, "probes": PROBES[:2]})
    await hass.async_block_till_done()
    pilot = grill.runtime_data
    assert (pilot.away, len(pilot.diary)) == ([], 1)
    assert pilot.session


@pytest.mark.parametrize("oven", [False, True])
async def test_cook_of_the_version_before(hass, freezer, hass_storage, oven) -> None:
    """What 0.8.0 saved in the middle of a cook is read as it is."""
    now = dt_util.utcnow().timestamp()
    log = [
        [now - 3600, "start", "weber_master_touch", 120, 15.0, [0.5, 0.25], None, 8, "bottom"],
        [now - 3600, "put", "meat_1", "pulled_pork", 95, "", 85],
        [now - 3600, "assign", PROBES[0], "pit"],
        [now - 3600, "assign", PROBES[1], "meat_1"],
    ]
    for step in range(100):
        log += [[now - 3500 + step * 30, "read", PROBES[0], 120]]
        log += [[now - 3500 + step * 30, "read", PROBES[1], 20 + step * 0.4]]
    if oven:
        log.append([now - 300, "oven", "meat_1", 125])
    for probe, value in zip(PROBES, (120, 60, 20), strict=True):
        show(hass, probe, value)
    data = {
        "target": 120,
        "vents": [0.5, 0.25],
        "strategy": "bottom",
        "charcoal": "pile",
        "jobs": dict(zip(PROBES, ("pit", "meat_1", "meat_2"), strict=True)),
        "meats": {"meat_1": {"cut": "pulled_pork", "target": 95, "size": 85, "oven": 125}},
        "learnt": [30.0, 12.0],
        "log": log,
    }
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="BBQ",
        data={"grill": "weber_master_touch"},
        options={"probes": PROBES, "band": 8},
    )
    hass_storage[f"{DOMAIN}.{entry.entry_id}.now"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMAIN}.{entry.entry_id}.now",
        "data": json.loads(json.dumps(data)),
    }
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    pilot = entry.runtime_data
    assert pilot.away == []
    assert pilot.session.log == log
    assert (pilot.session.idle, len(pilot.joint("meat_1").core)) == (oven, 100)
    await tick(hass, freezer)
    assert (pilot.advice is None) is oven
    assert (hass.states.get(entity(hass, entry, "next_cook")).state != "unavailable") is oven
    if oven:
        await do(hass, "button", "press", entity(hass, entry, "next_cook"))
        assert pilot.learnt != (30.0, 12.0)
        learnt = pilot.learnt
        assert pilot.session.log[0][6] == list(learnt)
        await do(hass, "button", "press", entity(hass, entry, "finished", "meat_1"))
        assert pilot.learnt == learnt  # Only once


async def test_stall_is_not_a_lost_probe(hass, grill, freezer) -> None:
    """The same temperature for a quarter of an hour, but only where meat stalls."""
    pilot = grill.runtime_data
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    said = []
    grill.async_on_unload(pilot.async_listen_alerts(lambda event: said.append(event.kind)))
    for step in range(120):
        show(hass, PROBES[0], 110 + step % 3)
        show(hass, PROBES[1], round(68 + step * 0.01, 1))
        await tick(hass, freezer)
    for minutes, lost in ((15, False), (45, True)):
        for step in range(minutes * 2):
            show(hass, PROBES[0], 110 + step % 3)
            await tick(hass, freezer)
        assert ("lost" in said) is lost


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


async def add(hass, kind, **more):
    """Add a grill of another kind."""
    hass.config.language = "it"
    show(hass, "sensor.p", 20)
    options = {"probes": ["sensor.p"], "notify": ["notify.mobile_app_phone"], "band": 8} | more.pop(
        "options", {}
    )
    entry = MockConfigEntry(domain=DOMAIN, title="BBQ", data={"grill": kind, **more}, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def keys(hass, entry):
    """What it has."""
    items = er.async_entries_for_config_entry(er.async_get(hass), entry.entry_id)
    return {item.unique_id.removeprefix(f"{entry.entry_id}_") for item in items}


async def test_gas_config_flow(hass) -> None:
    """It asks how many burners there are."""
    show(hass, "sensor.a", 20)
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": "user"})
    flow = await hass.config_entries.flow.async_configure(flow["flow_id"], {"name": "Gas", "grill": "gas"})
    assert flow["step_id"] == "burners"
    flow = await hass.config_entries.flow.async_configure(flow["flow_id"], {"burners": 2})
    done = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"probes": ["sensor.a"], "band": 8}
    )
    await hass.async_block_till_done()
    assert done["result"].data == {"grill": "gas", "burners": 2}
    assert {"burner_1", "burner_2"} <= keys(hass, done["result"])
    assert not {"burner_3", "strategy", "bottom_vent", "setpoint"} & keys(hass, done["result"])


async def test_gas_cook(hass, freezer) -> None:
    """The phone tells which knob to turn, and that the flame is out."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    entry = await add(hass, "gas", burners=3)
    grill = GasGrill(3)
    grill.knobs = [1.0, 1.0, 1.0]
    await do(hass, "switch", "turn_on", entity(hass, entry, "cook"))
    pilot = entry.runtime_data
    answered = 0
    for minute in range(150):
        show(hass, "sensor.p", grill.reading)
        await tick(hass, freezer, 60)
        for call in sent[answered:]:
            for action in call.data["data"]["actions"]:
                hass.bus.async_fire("mobile_app_notification_action", {"action": action["action"]})
        answered = len(sent)
        await hass.async_block_till_done(wait_background_tasks=True)
        grill.knobs = list(pilot.vents)
        snapshot(pilot)
        if minute == 60:
            assert await hass.config_entries.async_reload(entry.entry_id)
            pilot = entry.runtime_data
        if minute == 110:
            assert abs(grill.air - 110) < 12
            grill.gas = False
        grill.run(60)
    assert pilot.vents != (1.0, 1.0, 1.0)
    assert any("Bruciatore 1: da massimo a" in call.data["message"] for call in sent)
    assert [call.data["title"] for call in sent][-1] == "Fiamma spenta?"
    assert hass.states.get(entity(hass, entry, "advice")).state == "out"
    assert "burner_3" in hass.states.get(entity(hass, entry, "advice")).attributes
    await do(hass, "switch", "turn_off", entity(hass, entry, "cook"))
    assert pilot.diary[0]["strategies"] == []


async def test_pellet_cook(hass, freezer) -> None:
    """The set temperature is read from the grill, and what it gets wrong is remembered."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    hass.states.async_set("climate.grill", "heat", {"temperature": 110})
    entry = await add(hass, "pellet", options={"setpoint": "climate.grill"})
    assert not {"setpoint", "followed"} & keys(hass, entry)
    grill, pilot = PelletGrill(off=15), entry.runtime_data
    await do(hass, "switch", "turn_on", entity(hass, entry, "cook"))
    for _ in range(150):
        show(hass, "sensor.p", grill.reading)
        await tick(hass, freezer, 60)
        advice = pilot.advice
        if advice.action == "raise":
            grill.set = advice.vents.degrees
            hass.states.async_set("climate.grill", "heat", {"temperature": grill.set})
        grill.run(60)
    assert pilot.vents == (125.0,)
    assert abs(grill.air - 110) < 6
    assert any("Imposta il BBQ da 110 a 125 °C" in call.data["message"] for call in sent)
    await do(hass, "switch", "turn_off", entity(hass, entry, "cook"))
    assert -20 < pilot.learnt[0] < -10
    # The next time it is told right away
    hass.states.async_set("climate.grill", "heat", {"temperature": 110})
    await do(hass, "switch", "turn_on", entity(hass, entry, "cook"))
    await tick(hass, freezer)
    assert (pilot.advice.action, pilot.advice.vents.degrees) == ("raise", 125.0)


async def test_nothing_to_set(hass, freezer) -> None:
    """Only the forecast, and the alerts."""
    entry = await add(hass, "other")
    assert not {"followed", "strategy", "bottom_vent", "setpoint", "burner_1"} & keys(hass, entry)
    grill = PelletGrill()
    await do(hass, "switch", "turn_on", entity(hass, entry, "cook"))
    for _ in range(60):
        show(hass, "sensor.p", grill.reading)
        await tick(hass, freezer, 60)
        grill.run(60)
    assert hass.states.get(entity(hass, entry, "advice")).state == "hold"
    snapshot(entry.runtime_data)
    await do(hass, "switch", "turn_off", entity(hass, entry, "cook"))


async def test_thermostat_by_hand(hass) -> None:
    """Without an entity of the grill, who cooks says what it is set to."""
    entry = await add(hass, "electric")
    await do(hass, "number", "set_value", entity(hass, entry, "setpoint"), value=125)
    assert entry.runtime_data.vents == (125,)


async def _add_cut(hass, entry, **changes):
    flow = await hass.config_entries.subentries.async_init(
        (entry.entry_id, "cut"), context={"source": "user"}
    )
    data = {**USUAL, "name": " Coppa di zio ", "target": 92, "form": "round"} | changes
    return await hass.config_entries.subentries.async_configure(flow["flow_id"], data)


async def test_own_cuts(hass, grill, freezer, hass_ws_client) -> None:
    """Add a cut, cook it, change it and delete it in the meantime."""
    pilot = grill.runtime_data
    for wrong, field in (
        ({"name": "brisket"}, "name"),
        ({"name": " "}, "name"),
        ({"grill": 80}, "grill"),
        ({"rest_most": 5}, "rest_most"),
    ):
        assert list((await _add_cut(hass, grill, **wrong))["errors"]) == [field]
    assert (await _add_cut(hass, grill))["type"] == "create_entry"
    await hass.async_block_till_done()
    assert (await _add_cut(hass, grill, name="COPPA DI ZIO"))["errors"] == {"name": "taken"}
    assert grill.runtime_data is pilot  # It didn't begin again
    select = entity(hass, grill, "cut", "meat_1")
    assert "Coppa di zio" in hass.states.get(select).attributes["options"]
    await choose(hass, grill, "cut", "Coppa di zio", "meat_1")
    assert (pilot.cut("meat_1").shape, pilot.meats["meat_1"]["target"]) == (1, 92)
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    for core in range(20, 30):
        show(hass, PROBES[1], core)
        await tick(hass, freezer)

    # Change it from the card, and save it with another name
    await do(hass, "number", "set_value", entity(hass, grill, "meat_target", "meat_1"), value=94)
    client = await hass_ws_client(hass)

    async def keep(name):
        await client.send_json_auto_id({"type": "bbq_pilot/keep_cut", "place": "meat_1", "name": name})
        return await client.receive_json()

    assert (await keep("Coppa mia"))["success"]
    assert (await keep("Coppa di zio"))["error"]["code"] == "taken"
    await do(hass, "number", "set_value", entity(hass, grill, "meat_target", "meat_1"), value=95)
    assert (await keep("Coppa mia"))["success"]
    await hass.async_block_till_done()
    assert own_cuts(hass)["Coppa mia"]["target"] == 95
    assert len(pilot.joint("meat_1").core) == 11
    assert hass.states.get(select).state == "Coppa mia"

    # Rename one, then delete them all and start Home Assistant again
    first = next(iter(grill.subentries.values()))
    flow = await grill.start_subentry_reconfigure_flow(hass, first.subentry_id)
    done = await hass.config_entries.subentries.async_configure(
        flow["flow_id"], {**USUAL, "name": "Coppa di zia"}
    )
    assert done["reason"] == "reconfigure_successful"
    assert list(own_cuts(hass)) == ["Coppa di zia", "Coppa mia"]
    for subentry in list(grill.subentries):
        hass.config_entries.async_remove_subentry(grill, subentry)
    await hass.async_block_till_done()
    assert await hass.config_entries.async_reload(grill.entry_id)
    pilot = grill.runtime_data
    assert (pilot.joint("meat_1").cut.key, len(pilot.joint("meat_1").core)) == ("Coppa mia", 11)
    assert hass.states.get(select).state == "Coppa mia"
    assert snapshot(pilot)["own_cuts"] == []
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    assert pilot.diary[0]["meats"][0]["cut"] == "Coppa mia"
    await choose(hass, grill, "cut", "none", "meat_1")
    with pytest.raises(ServiceValidationError):
        await pilot.async_choose("meat_1", "Coppa mia")


@pytest.mark.parametrize(
    ("frozen", "beat", "minutes"), [(41.3, None, 10), (41, None, 20), (41, "signal", None)]
)
async def test_frozen_thermometer(hass, grill, freezer, frozen, beat, minutes) -> None:
    """A thermometer that went away, but whose last temperature is still there."""
    registry = er.async_get(hass)
    maker = MockConfigEntry(domain="ink")
    maker.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=maker.entry_id, identifiers={("ink", "1")}
    )
    hass.states.async_remove(PROBES[1])  # Or its name would be taken
    for name in ("ink_2", "ink_3", "signal"):
        registry.async_get_or_create("sensor", "ink", name, suggested_object_id=name, device_id=device.id)
    pilot = grill.runtime_data
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    said = []
    grill.async_on_unload(pilot.async_listen_alerts(lambda event: said.append(event.kind)))

    # A steady temperature is good as long as the other probe goes on
    for index in range(50):
        show(hass, PROBES[0], 110 + index % 3)
        show(hass, "sensor.ink_3", 20.2 + index % 2)
        if not index:
            show(hass, PROBES[1], frozen)
        await tick(hass, freezer)
    assert "lost" not in said
    assert pilot.temperature("meat_1") == frozen

    show(hass, "sensor.ink_3", frozen)
    lost = None
    for index in range(60):
        show(hass, PROBES[0], 110 + index % 3)
        if beat:
            hass.states.async_set("sensor.signal", str(-80 - index % 3))
        await tick(hass, freezer)
        if "lost" in said and lost is None:
            lost = (index + 1) / 2
    if minutes is None:
        assert lost is None
        return
    assert minutes <= lost <= minutes + 1.5
    assert pilot.temperature("meat_1") is None
    assert next(p for p in snapshot(pilot)["probes"] if p["probe"] == PROBES[1])["value"] is None
    assert pilot.temperature("pit") > 100
    # It comes back
    show(hass, PROBES[1], 55.5)
    await tick(hass, freezer)
    assert pilot.temperature("meat_1") == 55.5


def press(hass, call, number=0):
    """Press a button of an alert."""
    action = call.data["data"]["actions"][number]["action"]
    hass.bus.async_fire("mobile_app_notification_action", {"action": action})


async def test_old_answers(hass, grill, freezer) -> None:
    """A button only works for the meat and the vents it was about, and once."""
    sent = async_mock_service(hass, "notify", "mobile_app_phone")
    pilot, phones = grill.runtime_data, grill.options["notify"]

    async def alert(kind, meat=None):
        sent.clear()
        await async_notify(pilot, Event(dt_util.utcnow().timestamp(), kind, meat), phones)
        await hass.async_block_till_done()
        return sent[0] if sent else None

    await choose(hass, grill, "cut", "picanha", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await warm(hass, grill, freezer, 20, ink_1=(150, 2), ink_2=(20, 0.5))
    old = await alert("remove", "meat_1")
    assert await alert("remove", "meat_1") is None
    wanted = pilot.advice.vents
    assert wanted != pilot.session.pit.vents
    vents = await alert("close")
    assert vents.data["data"]["actions"]

    # Somebody moves them in the meantime: the old advice isn't followed any more
    freezer.tick(5)
    await pilot.async_move(bottom=0.5)
    press(hass, vents)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert pilot.vents[0] == 0.5

    # Another cook, with other meat in the same place: its alert isn't held back
    await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
    await choose(hass, grill, "cut", "none", "meat_1")
    await choose(hass, grill, "cut", "picanha", "meat_1")
    freezer.tick(5)
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    press(hass, old)
    press(hass, vents)
    await hass.async_block_till_done(wait_background_tasks=True)
    assert (pilot.joint("meat_1").removed, pilot.vents[0]) == (None, 0.5)
    new = await alert("remove", "meat_1")
    press(hass, new)
    await hass.async_block_till_done(wait_background_tasks=True)
    first = pilot.joint("meat_1").removed
    assert first
    freezer.tick(60)
    press(hass, new)
    for action in ("vents.1.2.3", f"vents.{10**400}.1.1.1", "remove.meat_1.x.y", "wrap.meat_1"):
        hass.bus.async_fire(
            "mobile_app_notification_action", {"action": f"{DOMAIN}.{grill.entry_id}.{action}"}
        )
    await hass.async_block_till_done(wait_background_tasks=True)
    assert pilot.joint("meat_1").removed == first


async def test_numbers_that_are_not(hass, grill, hass_storage) -> None:
    """Home Assistant lets them through."""
    await choose(hass, grill, "cut", "picanha", "meat_1")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    pilot = grill.runtime_data
    for act in (
        pilot.async_aim(float("nan")),
        pilot.async_move(bottom=float("nan")),
        pilot.async_adjust("meat_1", size=float("inf")),
        pilot.async_oven("meat_1", float("nan")),
    ):
        with pytest.raises(ServiceValidationError, match="valid number"):
            await act
    assert (pilot.target, pilot.meats["meat_1"]["target"]) == (pilot.session.target, 54)
    # Nor from a file
    await hass.config_entries.async_unload(grill.entry_id)
    hass_storage[f"{DOMAIN}.{grill.entry_id}.now"]["data"]["target"] = None
    assert await hass.config_entries.async_setup(grill.entry_id)
    assert grill.runtime_data.target == 110


async def test_one_cook_fails(hass, grill, freezer, caplog) -> None:
    """The other goes on, alerts too, and everything is saved."""
    await to_oven(hass, grill, freezer)
    pilot = grill.runtime_data
    await pilot.async_next()
    bad, good = pilot.session, pilot.away[0]
    update = Session.update

    def broken(self, time):
        if self is bad:
            raise ZeroDivisionError
        update(self, time)

    points = len(good.joints["meat_1"].core)
    good.events.append(Event(0, "stalled", "meat_1"))
    with (
        patch.object(Session, "update", broken),
        patch("custom_components.bbq_pilot.pilot.async_notify", side_effect=HomeAssistantError),
        patch.object(pilot, "async_save") as save,
    ):
        await warm(hass, grill, freezer, 10, ink_1=(110, 0.01), ink_2=(60, 0.5))
    assert save.called
    assert len(good.joints["meat_1"].core) > points
    assert caplog.text.count("The cook can't be worked out") == 1
    assert "An alert couldn't be sent" in caplog.text


async def test_unreadable_cooks_are_kept(hass, grill, hass_storage) -> None:
    """Also those of the times before, up to a few."""
    key = f"{DOMAIN}.{grill.entry_id}"
    for number in range(7):
        await hass.config_entries.async_unload(grill.entry_id)
        hass_storage[f"{key}.now"] = {
            "version": 1,
            "minor_version": 1,
            "key": f"{key}.now",
            "data": {"log": [[number, "what"]]},
        }
        assert await hass.config_entries.async_setup(grill.entry_id)
        assert grill.runtime_data.session is None
    logs = hass_storage[f"{key}.unreadable"]["data"]["logs"]
    assert [log[0][0] for log in logs] == [6, 5, 4, 3, 2]


async def test_nothing_left_in_the_oven(hass, grill, freezer) -> None:
    """A cook with no meat left to follow goes in the diary, and doesn't stay open for ever."""
    await to_oven(hass, grill, freezer)
    pilot = grill.runtime_data
    for joint in pilot.session.joints.values():
        joint.closed = True
    await pilot.async_next()
    assert (pilot.away, len(pilot.diary)) == ([], 1)


async def test_cook_never_ended(hass, grill, freezer) -> None:
    """Its log doesn't grow for ever, and it isn't lost."""
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    pilot = grill.runtime_data
    with patch("custom_components.bbq_pilot.pilot.MOST_ENTRIES", 20):
        await warm(hass, grill, freezer, 30, ink_1=(110, 0.1), ink_2=(20, 1))
    assert (pilot.session, len(pilot.diary)) == (None, 1)


async def test_who_can_change_cuts(hass, grill, hass_ws_client, hass_admin_user) -> None:
    """Who isn't an administrator adds cuts, and there is a limit to them."""
    pilot = grill.runtime_data
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    client = await hass_ws_client(hass)
    hass_admin_user.groups = []

    async def keep(name):
        await client.send_json_auto_id({"type": f"{DOMAIN}/keep_cut", "place": "meat_1", "name": name})
        return await client.receive_json()

    assert (await keep("Mio"))["success"]
    await pilot.async_adjust("meat_1", target=90)
    assert (await keep("Mio"))["error"]["code"] == "only_admin"
    assert own_cuts(hass)["Mio"]["target"] == 95
    for number in range(MOST_CUTS - 1):
        save_cut(hass, grill, {**own_cuts(hass)["Mio"], "name": f"n{number}"})
    assert (await keep("Uno di troppo"))["error"]["code"] == "too_many_cuts"


async def test_many_cards(hass, grill, hass_ws_client) -> None:
    """They all get the same, worked out once; and the same cook is read once."""
    client = await hass_ws_client(hass)

    async def ask(what, **data):
        await client.send_json_auto_id({"type": f"{DOMAIN}/{what}", **data})
        return await client.receive_json()

    for _ in range(WATCHING):
        assert (await ask("subscribe"))["success"]
        assert (await client.receive_json())["type"] == "event"
    assert (await ask("subscribe"))["error"]["code"] == "too_many"
    with patch("custom_components.bbq_pilot.card.snapshot", return_value={"name": "x"}) as shown:
        grill.runtime_data.tell()
        for _ in range(WATCHING):
            assert (await client.receive_json())["event"] == {"name": "x"}
    assert shown.call_count == 1


async def test_diagnostics_hide(hass, grill, freezer) -> None:
    """Probes that aren't there any more, own cuts and dates."""
    await choose(hass, grill, "cut", "pulled_pork", "meat_1")
    await grill.runtime_data.async_keep("meat_1", "Coppa di zio")
    await do(hass, "switch", "turn_on", entity(hass, grill, "cook"))
    await warm(hass, grill, freezer, 10, ink_1=(110, 0.1), ink_2=(20, 1))
    hass.config_entries.async_update_entry(grill, options={**grill.options, "probes": [PROBES[0]]})
    await hass.config_entries.async_reload(grill.entry_id)
    await hass.async_block_till_done()
    for _ in range(2):  # Going on, and then in the diary
        found = await async_get_config_entry_diagnostics(hass, grill)
        text = json.dumps(found)
        assert found["log"] or found["last"]
        assert not any(name in text for name in ("sensor.", "zio", "begun", str(dt_util.utcnow().year)))
        assert str(dt_util.utcnow().timestamp())[:6] not in text
        assert "probe_2" in text
        await do(hass, "switch", "turn_off", entity(hass, grill, "cook"))
