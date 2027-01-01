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
cut and of the size you entered, then it corrects them by comparing itself with the readings of the probe. The reference
times and their sources are in [How the times of the meat are estimated](times.md).

It also works out the rest: how much more the core will rise away from the fire, and so at what temperature to take
the meat off. That is at most 8 °C early, 3 °C for poultry. It is zero for low & slow and hot & fast cooks, ground meat, legs
and fish, which have to reach their temperature on the grill.

The rate of rise is the slope of the line through the readings of the last 20 minutes. With thermometers that show whole degrees it
is 40 minutes, and above 60 °C an hour 5 are enough. "Speeding up" and "slowing down" compare it with the rate over
the same time before: the difference has to be at least 1.5 °C an hour and a quarter. If you say that you put the meat on or
moved the probe, the readings from before and from the next 4 minutes don't count.

When you move it to the oven, the temperature around the meat becomes that of the oven. If you say that another spot is behind, the
earlier readings are scaled down to that spot. In the first 20-30 minutes the times can be quite wrong: look at the range.

## The probes

- A core can't change by many degrees in half a minute, and neither can a closed grill. A reading that does so is set
  aside: it counts only if the next ones confirm it, 2 for the grill and 3 for the meat.
- A probe that keeps jumping is reported, for example after two jumps in an hour that come back. If another probe has
  the same job, only that one counts from then on.
- With more probes on the grill their mean is used. If one is lost, its usual difference from the others is still taken
  into account: the temperature doesn't make a fake step.
- Jumps of a few degrees can't be told from normal changes, and aren't reported.

## How accurate they are

The results in the table come **only from simulated cooks**, with wind, an open lid, fading charcoal and imprecise probes. Real
cooks may go worse.

| What | Result in simulations |
|---|---|
| Time within 10 °C of the target, following the advice and opening the lid twice | about 90% in the typical cook, 77% in the worst |
| Moves of the vents in 8 hours | 4 or 5 in the typical cook, 14 at most |
| Forecast of the grill at 30 minutes, touching nothing | typical error between 1.1 and 1.4 °C |
| When to take off low & slow cuts | typical error 16% of the whole length at a tenth of the cook, 15% halfway, 3% at three quarters |
| When to take off roasts and grilled cuts | typical error 5 or 6% halfway, 3 or 4% at three quarters |
| How often the real end falls in the range | 80% or more, except for roasts at a quarter of the cook: 67% |

The meat figures come from 120 cooks with random size, moisture, probe position and open lid. If the meat holds less water
than usual, the error halfway through low & slow cooks rises to 22%, and the end falls in the range 75% of the time.

The four strategies give almost the same results in simulations: only the diary can tell which one is best on your grill.

**A real cook.** So far there is only one: pulled pork on a 57 cm Master-Touch, on a snake and without foil, taken off after 9 and a half hours.
Played again with today's calculations, some of which were corrected thanks to that very cook:

| What | Result |
|---|---|
| Forecast of the grill at 30 minutes, touching nothing | typical error 3 °C |
| When to take the meat off | 1 h 50 early at a quarter of the cook, 50 minutes early halfway, 10 minutes early at three quarters |
| The real end was in the range | yes, all three times |

Known limits:

- in long cooks, times are not very reliable until the stall is over: look at the range;
- the charcoal alert can come late, or when it isn't needed;
- for thin cuts, times are only a rough guide. For ribs, in simulations, they were too late even by two hours or more;
- without a probe on the grill, its temperature is guessed from the meat and times are less accurate.
