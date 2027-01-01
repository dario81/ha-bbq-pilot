# Entities, alerts and automations

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/automazioni.md)

These are the names for a grill called "BBQ" with Home Assistant in English. Yours can be different: you find them in
the page of the integration.

## The grill

| Entity | What it holds |
|---|---|
| `switch.bbq_cook` | Starts and ends the cook |
| `sensor.bbq_temperature` | Temperature read by the grill probe |
| `sensor.bbq_forecast_in_30_minutes` | Where it will be in half an hour if you change nothing |
| `sensor.bbq_advice` | `hold`, `open`, `close`, `wait`, `lid`, `heating`, `fuel`, `hot`, `change`; on other grills also `raise`, `lower`, `out`, `low`, `high`. Attributes: advised positions `bottom` and `top` (0–100), expected temperature if you follow it `if_followed`, minutes before it leaves the range `leaves_range_in` |
| `number.bbq_grill_target` | Temperature to keep |
| `select.bbq_bottom_vent`, `select.bbq_top_vent` | Current position of the vents |
| `select.bbq_burner_1` and so on | Gas: how far each knob is turned |
| `number.bbq_grill_set_to` | Pellet and the like: what the grill is set to, if it isn't read from Home Assistant |
| `select.bbq_vent_strategy` | Strategy: `bottom`, `bottom_open`, `weber`, `both` |
| `select.bbq_charcoal` | How the charcoal is laid: `pile`, `snake` |
| `button.bbq_done_as_advised` | Marks vents, knobs or set temperature as advised |
| `button.bbq_new_cook_on_the_grill` | Starts another cook while the meat of this one goes on in the oven. Available only when nothing is left on the grill |
| `event.bbq_alert` | The last alert |

There is also a selection for each probe, which sets what it measures. During a cook its attribute `problem`
is `lost_probe` or `jumpy` if something is wrong with the probe.

## Each piece of meat

There are as many places for the meat as probes: **Meat 1**, **Meat 2** and so on.

| Entity | What it holds |
|---|---|
| `select.meat_1_cut`, `select.meat_1_doneness` | Cut and doneness |
| `number.meat_1_core_target`, `number.meat_1_thickness` | Temperature and size |
| `sensor.meat_1_core` | Core temperature |
| `sensor.meat_1_rate_of_rise` | How many degrees the core goes up in an hour, in °C/h or °F/h. The attribute `trend` is `faster`, `steady` or `slower`. There is no value once the meat is off, or while there are few readings |
| `sensor.meat_1_phase` | `waiting`, `estimating`, `cooking`, `stalled`, `nearly`, `remove`, `resting`, `ready`. Attributes include `remove_at_temperature`, `earliest`, `latest`, `expected_peak`, `rest_minutes` |
| `sensor.meat_1_take_off_at`, `sensor.meat_1_time_left` | When to take it off, and in how many minutes |
| `sensor.meat_1_serve_at` | When it will have rested enough |
| `switch.meat_1_wrapped`, `switch.meat_1_taken_off` | To turn on when you wrap it or take it off |
| `button.meat_1_meat_put_on_now` | To press when the meat goes on: earlier readings don't count |
| `switch.meat_1_in_the_oven`, `number.meat_1_oven` | To turn on when you move it to the oven, and how hot that is. If it is wrapped, turn on `switch.meat_1_wrapped` too |
| `button.meat_1_another_spot_is_behind` | To press when you move the probe to a spot that is less done. If you had taken the meat off, it goes back to cooking |
| `button.meat_1_probe_moved` | To press when you move the probe within the same meat |
| `button.meat_1_finished` | Ends the meat that goes on in the oven from the cook before, and frees its place. Available only for that meat |

While a piece of meat goes on in the oven, `switch.bbq_cook` is only about the cook on the grill. The entities of the meat in the
oven keep working when it is off too.

## The alerts

If you chose who to alert, there is nothing else to do: alerts arrive by themselves, with the buttons **Done**,
**Wrapped** and **Taken off** when they are needed. If you cook the same cut twice, the title also says which meat it is. The same alert isn't repeated within 10 minutes.

| Type | When |
|---|---|
| `open`, `close` | The vents should be opened or closed |
| `change` | The vents should be set as the chosen strategy needs |
| `fuel` | The charcoal seems to be running out |
| `raise`, `lower` | The gas, or the set temperature, has to go up or down |
| `out` | The grill is going cold by itself: flame out, or no more pellets |
| `low`, `high` | Too cold or too hot, and BBQ Pilot has nothing else to advise |
| `lid` | The lid is open |
| `lost_pit`, `lost` | The probe of the grill, or of a piece of meat, hasn't answered for 5 minutes or hasn't changed for 10-20. In the stall the meat can stay the same for up to 50 minutes |
| `lost_probe` | A probe hasn't answered for 5 minutes or hasn't changed for 10-20, but another one has the same job |
| `jumpy` | The temperature of a probe keeps jumping |
| `apart` | The grill probes have been more than 25 °C apart for 10 minutes |
| `stalled` | The meat is in the stall |
| `wrap` | The meat has reached 68 °C and can be wrapped |
| `nearly` | About 5 minutes left |
| `remove` | Time to take it off |
| `ready` | It has rested enough |
| `short` | Taken off, but it stayed below the target |

The alerts of a piece of meat have the attributes `meat` and `cut`, those of the vents `bottom` and `top`, with gas `burner_1` and so on, with pellets `setpoint`,
`lost_probe` and `jumpy` have `probe` and `job`, `apart` has `degrees`.

## Announcing that the meat should come off

```yaml
alias: BBQ, take the meat off
triggers:
  - trigger: state
    entity_id: event.bbq_alert
    not_from: unavailable
conditions:
  - condition: state
    entity_id: event.bbq_alert
    attribute: event_type
    state: remove
actions:
  - action: tts.speak
    target:
      entity_id: tts.google_translate_en_com
    data:
      media_player_entity_id: media_player.kitchen
      message: The meat is ready to come off the grill.
```

Change the voice and the speaker to yours.

## A warning half an hour before

```yaml
alias: BBQ, half an hour left
triggers:
  - trigger: numeric_state
    entity_id: sensor.meat_1_time_left
    below: 30
actions:
  - action: notify.mobile_app_phone
    data:
      message: >-
        Take Meat 1 off at about
        {{ states('sensor.meat_1_take_off_at') | as_datetime | as_local | as_timestamp | timestamp_custom('%H:%M') }}.
```

The forecast can move back and forth, so the warning can come more than once.

## Actions

| Action | What it does |
|---|---|
| `bbq_pilot.get_diary` | Returns the past cooks in `cooks`. With `cook`, the id of a cook, it returns all its readings and moves in `log` |
| `bbq_pilot.resume_cook` | Goes on with the last cook, if you ended it by mistake. With another cook on the grill, only meat that was in the oven can go on |

Both ask for `config_entry_id`: in **Developer tools → Actions** you choose the grill from a list. The diary keeps
200 cooks; for the last 40 it also keeps every reading.
