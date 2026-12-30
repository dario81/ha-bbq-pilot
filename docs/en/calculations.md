# How the calculations work

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/calcoli.md)

## The temperature of the grill

Air feeds the fire, the fire follows the air slowly, and the temperature follows the fire. Every minute BBQ Pilot
estimates four things that can't be measured directly:

- the temperature without the noise of the probe;
- how strong the fire is;
- how much your grill heats with the vents open;
- what the vents don't explain, such as wind or charcoal burning away.

With these it works out the next hour for every possible position of the vents, and picks the one that stays closest
to the target. It moves only the vent that the chosen strategy regulates, as long as that is enough, and it avoids telling you to
go straight back. What each position is worth is explained in [How to set the vents](vents.md). After a move it waits 15 minutes, unless the temperature is running away.

**The outside temperature** matters because the fire heats up from there: with the same charcoal and the same vents,
the grill gets less hot in winter.

**An open lid** is recognised by a sudden drop. While it lasts, those readings don't change the estimates.

## The meat

The piece is divided into eight layers, from the surface to the core. Heat enters from the outside, and part of it is
spent drying the surface: that is what causes the stall. At first the calculation uses values that are typical of the
size you entered, then it corrects them by comparing itself with the readings of the probe.

It also works out the rest: how much more the core will rise away from the fire, and so at what temperature to take
the meat off. That is at most 8 °C early, 3 °C for poultry. It is zero for low & slow and hot & fast cooks, ground meat, legs
and fish, which have to reach their temperature on the grill.

## The probes

- A core can't change by many degrees in half a minute, and neither can a closed grill. A reading that does so is set
  aside: it counts only if the next ones confirm it, 2 for the grill and 3 for the meat.
- A probe that keeps jumping is reported, for example after two jumps in an hour that come back. If another probe has
  the same job, only that one counts from then on.
- With more probes on the grill their mean is used. If one is lost, its usual difference from the others is still taken
  into account: the temperature doesn't make a fake step.
- Jumps of a few degrees can't be told from normal changes, and aren't reported.

## How accurate they are

These results come **only from simulated cooks**, with wind, an open lid, fading charcoal and imprecise probes. Real
cooks may go worse.

| What | Result in simulations |
|---|---|
| Time within 10 °C of the target, following the advice and opening the lid twice | about 90% in the typical cook, 77% in the worst |
| Moves of the vents in 8 hours | 4 or 5 in the typical cook, 14 at most |
| Forecast of the grill at 30 minutes, touching nothing | typical error between 1.1 and 1.4 °C |
| When to take the meat off, from halfway through | error from 2 to 12% of the whole length |

The four strategies give almost the same results in simulations: only the diary can tell which one is best on your grill.

Known limits:

- with ribs, times are not very reliable until about two thirds of the cook;
- the charcoal alert can come late, or when it isn't needed;
- for thin cuts, times are only a rough guide;
- without a probe on the grill, its temperature is guessed from the meat and times are less accurate.
