# How to set the vents

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/prese.md)

Air comes in from below, feeds the charcoal and goes out at the top. It has to pass both vents, so the most closed one
decides: with the top vent at a quarter, for example, opening the bottom one beyond half hardly changes anything.

## The strategies

You choose them in the card, below the two vents.

| Strategy | Vent that is regulated | The other vent | When to choose it |
|---|---|---|---|
| **Bottom vent, with the top at 1/4** (initial choice) | Bottom, by very little | Top still at 1/4 | Low & slow, if you have a hand for small touches |
| **Bottom vent, with the top open** | Bottom, by very little | Top fully open | If you want the smoke to leave freely. It is the most common one in forums |
| **Weber: top vent, with the bottom open** | Top, between 1/4 and 1/8 for low & slow | Bottom fully open | If the bottom lever is stiff or imprecise. [Weber](https://amer.weber.com/en-us/blogs/burning-questions/how-to-control-the-temperature-of-your-charcoal-grill) suggests it |
| **Both vents** | Whichever helps most | Where you put it | If you don't want constraints |

The still vent moves only when the other one isn't enough, for example to reach 200 °C. The card tells you when that is so.

### Changing strategy during a cook

<img src="../images/en/strategia.png" alt="Changing to the Weber strategy during a cook" width="320" align="right">

Choose the new strategy in the card. BBQ Pilot works out where to put **both** vents to stay close to the target, and
tells you with **Set the vents**. Move them one right after the other and press **Done, I moved them**. In simulated cooks
the change moves the temperature by a few degrees.

If the grill is still heating up, the advice comes when it gets close to the target: before that it needs all the air.

At the end the diary shows, for each strategy used for at least 10 minutes, its length, time in the range and moves. For
a fair comparison use the same strategy for a whole cook and repeat the test: wind and charcoal matter a lot.

In automations use `select.bbq_vent_strategy`, with the values `bottom`, `bottom_open`, `weber` and `both`.

<br clear="right">

### If the position in the card was wrong

Tap the vent, choose **It already was here** and then the real position. BBQ Pilot corrects it without counting it as a
move: otherwise it would expect a change of temperature that never comes.

### Charcoal in a snake

In a snake the briquettes are in a line and burn a little at a time, for many hours. Choose **Snake, in a line** under
**Charcoal**: small, slow drops are no longer taken for charcoal that is running out. If the grill gets colder, you are
first told to open the vents; the charcoal alert comes only if they are almost fully open and that is not enough.

### What the guides say

Weber's guides are not all the same: for the
[Master-Touch Plus](https://anz.weber.com/blogs/grill-skills/master-touch-plus-low-and-slow-cooking) the bottom lever
goes to the smoking position and then the top vent is regulated; with the
[snake method](https://anz.weber.com/blogs/grill-skills/57cm-kettle-charcoal-barbecue-setup-low-and-slow-cooking-snake-method)
the top vent is closed halfway. Those who regulate from below talk about tiny openings:
[3–4.5 mm](https://tvwbb.com/threads/22.58598) on One-Touch kettles for about 120 °C.

## What each position is worth

Temperatures at which a 57 cm kettle settles according to BBQ Pilot, before it has learnt what yours is like. It is
15 °C outside and there is enough lit charcoal.

| Bottom | Top | Temperature |
|---|---|---|
| Fully open | Fully open | 245 °C |
| Fully open | Half | 190 °C |
| Fully open | 1/4 | 140 °C |
| Fully open | 1/8 | 105 °C |
| 1/8 | Fully open | 115 °C |
| 1/4 | 1/4 | 130 °C |
| 1/8 | 1/4 | 110 °C |
| 1/16 | 1/4 | 85 °C |

The values with the bottom vent open follow Weber's table; the others are an estimate. Charcoal, wind and seals change a
lot from one grill to another: BBQ Pilot corrects these numbers during the cook and remembers them for the next one.

## The bottom vent, a touch at a time

Below a quarter every touch counts: with the top one at 1/4, going from 1/16 to 1/8 is worth more than 20 °C. That is why
there are positions in between:

1/16 · just under 1/8 · 1/8 · just over 1/8 · 3/16 · just under 1/4 · 1/4

The fraction says how open the slots are, not where the lever is. It helps to mark on the bowl, with a high temperature
marker or with tape to remove before lighting, where the lever is when the vent is closed, at 1/8, at 1/4 and fully open.
It doesn't matter if your fractions aren't exact: what counts is to always use the same ones.

## The vents of the Master-Touch

With the option **Draw the vents of the Weber Master-Touch** the card shows the vents as you see them on the grill. Where
to move them is in orange.

<img src="../images/en/master-touch.png" alt="The lever under the round holes and the disc on the lid" width="400">

**Bottom**: count the round holes from the left and look at where the lever enters its slot:

| Slots | Lever |
|---|---|
| Closed | Hole 1, and up to halfway to hole 2 |
| 1/8 | A little before hole 2 |
| 1/4 | Hole 2 |
| Half | Between holes 2 and 3 |
| 3/4 | Hole 3 |
| Fully open | Hole 4 |

**Top**: look at how wide the clear sliver is compared with the hole. The holes are round, so a thin sliver lets through
less air than it seems:

| Opening | Width of the sliver |
|---|---|
| 1/8 | A little less than a quarter of the hole |
| 1/4 | A little more than a third |
| Half | 60% |
| 3/4 | 80% |

These come from photos of a single 57 cm Master-Touch; the positions in between are calculated. Before trusting them,
check yours with the grill cold: lever at hole 1, slots closed; lever at hole 4, fully open. If it doesn't match, leave
the option off.

## Some rules

- **Close early.** Start before you reach the target: cooling down a grill that is too hot takes much longer than
  heating it up.
- **One small move, then wait 15 minutes.** The effect isn't immediate.
- **Don't close the top vent completely** while cooking. BBQ Pilot doesn't go below 1/8, unless the temperature is
  running away.
- **Keep the bottom slots clear.** Ash blocks them, and the temperature drops for no apparent reason.
- **Keep the lid closed.** Every time you open it, air comes in and wakes up the fire.
