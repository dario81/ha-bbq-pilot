# Gas, pellet, electric and other grills

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/altri-bbq.md)

> **Experimental.** These types have only been tried on simulated grills, never on a real one. Check the temperature
> often at first, and if the advice looks wrong [send the cook](reports.md#sending-a-cook).

Eleven cooks from start to end: [Examples: gas, pellet, electric and other grills](other-grill-examples.md).

Meat times, rest, probes, alerts and diary work as they do for charcoal. Only the advice on the heat is different.

| Type | What it advises |
|---|---|
| Gas grill | Which knob to turn, and how far |
| Pellet grill, electric grill, charcoal with an automatic fan | What to set the grill to |
| Other: offset smokers, ovens and everything else | Nothing to set: forecast, and alerts when it is too cold or too hot |

You choose the type when you add the grill. To change it, add the integration again.

## Gas

<img src="../images/en/gas.png" alt="Advice to keep only one burner lit" width="320" align="right">

1. Count only the burners under the grate, not the side or rear ones.
2. Before you start the cook, tell the card how the knobs are turned.
3. For slow cooks put the meat on the side that is off. Below 160 °C BBQ Pilot prefers to keep few burners lit.
4. Turn the knobs as advised and press **Done, I turned them**.

Positions go from low to high: **Half** is halfway between the two. BBQ Pilot treats all the burners as equal. If you
want to light a different one from the one it advises, do it and tell the card.

**Is the flame out?** If the grill goes cold by itself you get an alert. Check it at once: if the flame is out, turn off
the gas, open the lid and wait 5 minutes before lighting it again.

> BBQ Pilot **is not a safety device**. It only notices that the flame is out from the drop in temperature, after
> several minutes, and it may not notice at all. It doesn't detect gas. Don't leave the grill unattended.

<br clear="right">

## Pellet, electric, and charcoal with a fan

<img src="../images/en/pellet.png" alt="Advice to set the grill to 125 degrees instead of 110" width="320" align="right">

These grills look after themselves, but their own probe is often far from the meat. Set to 110 °C, a grill may have 94
at the grate. After about half an hour at a steady temperature, BBQ Pilot sees the difference and tells you what to set.
The next time it remembers, and tells you right away.

If the grill is already in Home Assistant, choose its thermostat in **Temperature it is set to** during the setup: BBQ
Pilot reads the value by itself and there is nothing to confirm. It only reads it, **it never changes it**. Otherwise,
tell the card what the grill is set to.

The alert **The grill is going cold** comes when the temperature collapses: no more pellets, fire out or no power.

<br clear="right">

*The pictures come from simulated cooks.*

## Other grills

With nothing to set, you still get the 30 minute forecast and the alerts when it is too cold or too hot. The forecast
follows the last few minutes: it can't know when you are going to add wood.
