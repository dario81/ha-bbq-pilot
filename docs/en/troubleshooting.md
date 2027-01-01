# Troubleshooting

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/problemi.md)

| Problem | What to check |
|---|---|
| The probe isn't among those to choose | It must be a temperature sensor of Home Assistant. Open the sensor and check that it is in °C or °F |
| The probe doesn't answer | BBQ Pilot trusts a reading for 5 minutes. Check the battery and the distance of the thermometer |
| The temperature doesn't move | When some thermometers disconnect, Home Assistant keeps their last value. While cooking, BBQ Pilot tells you if all the probes of a thermometer stay the same for 10 minutes, or 20 if it only shows whole degrees. If the thermometer has a single probe and the temperature really is steady, the alert can be wrong: it goes on by itself at the first change. Between 55 and 85 °C meat can really stop: there it waits longer, up to 50 minutes |
| "It can't be trusted" about a probe | Its temperature jumps by many degrees and comes back: usually a dirty or damp plug, a bent cable or water in the tip. Dry and clean the plug; if it goes on, use another probe |
| "The grill probes don't agree" | They have been more than 25 °C apart for 10 minutes. Check that none is above the coals, touching the meat or outside the grill |
| It stops when the lid is closed | Metal blocks the signal of wireless thermometers: move the receiver closer |
| The thermometer doesn't update | Close the manufacturer's app: the thermometer usually accepts only one connection |
| No advice about the vents | You need a probe set to **Grill** and a cook that has started. The first advice comes after some minutes |
| The advice looks wrong | Check that the positions of the vents in the card are the real ones. If one was wrong, correct it with [**It already was here**](vents.md#if-the-position-in-the-card-was-wrong) |
| Too much advice, or too many alerts | Raise the tolerance with the gear of the integration: [in an example](charcoal-examples.md#whole-brisket), from 8 to 12 °C the moves go from 16 to 4 |
| "Lid open", but it is closed | The temperature is falling fast. With gas check the flame at once; while a pellet grill heats up it can happen, and it goes away by itself |
| The times of the meat don't appear | The core has to rise by about 8 °C. Also check that the probe is assigned to that meat |
| The times change a lot | It is normal at first. Check the size of the piece, and that the tip is in the middle |
| "It doesn't get to the target" | With the grill at this temperature the core won't reach its target: raise the one of the grill |
| The card doesn't appear | Restart Home Assistant after installing, then reload the page |
| Home Assistant restarted during a cook | The cook goes on by itself, with the previous readings |

## When a probe has a problem

During a cook the problem appears in red under the name of the probe, in the card.

<img src="../images/en/sonde.png" alt="A probe with readings that jump and one that doesn't answer" width="408">

*Example: the two warnings were turned on just for the picture.*

## Reporting a problem

The table isn't enough? [Reporting a problem or an improvement](reports.md) explains what to collect, how to download the
diagnostics, what they have in them and what not to publish.
