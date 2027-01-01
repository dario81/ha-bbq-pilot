# Your first cook, step by step

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/prima-cottura.md)

This guide is for all grills. To see a whole cook on your type, read the examples [for charcoal](charcoal-examples.md) or
[for gas, pellet, electric and others](other-grill-examples.md). What each part of the card shows is in
[The card, part by part](card.md).

## A few days before

Test the connection of the probes: turn the thermometer on, put it where it will be during the cook, close the lid
and wait 10 minutes. The temperatures must keep updating in Home Assistant. Many Bluetooth thermometers accept only
one connection at a time: keep the manufacturer's app closed.

## Before lighting

<img src="../images/en/carne.png" alt="Choosing the cut, the doneness and the thickness" width="320" align="right">

1. Put a probe on the grate, near the meat but not touching it, and not above the coals.
2. In the card, under **Probes**, choose what each one measures. You can put more than one on the grill: their mean is
   used. With more in the same meat, the coldest one decides.
3. Press **Add some meat**, then choose the cut and the doneness. You can adjust the core temperature,
   and [save the numbers as your own cut](cuts.md#your-own-cuts).
4. Measure the thickness. For a flat piece it is the thickness at its highest point; for a round one it is the diameter
   times 0.65. A 13 cm cylinder, for example, counts as about 85 mm.
5. Under the name of the cut you find the suggested grill temperature: press **Set** to use it as the target.

<br clear="right">

## Starting

1. Light the charcoal and set the vents.
2. Tell the card the real position of both vents: the advice starts from there. If you don't know where to begin, read
   [how to set the vents](vents.md). Choose the strategy too: you can change it during the cook.
   In **Charcoal** say whether it is all together or in a [snake](vents.md#charcoal-in-a-snake).
3. Press **Start the cook**, then put the meat on, with the probe in the middle of the thickest part, away from bone and fat.
   If the probe was already on and assigned, press **Meat goes on now** twice: earlier readings don't count.

If the grill is still cold, advice comes after about ten minutes of readings.

## While cooking

<img src="../images/en/telefono-bbq.png" alt="Advice to close the top vent a little" width="320" align="right">

The dotted line is the forecast, the green band is the tolerance. When the temperature is about to leave it, you get
advice. Move the vent it names and press **Done, I moved them**. If you set them differently, choose that position: what
matters is that the card knows how they really are.

| Advice | What to do |
|---|---|
| All good | Nothing |
| Open the vents, Close the vents | Move them to the positions shown |
| Set the vents | Move both of them where shown: the strategy you chose needs them that way |
| Wait | You have just moved the vents or closed the lid: it takes about 15 minutes to see the effect |
| Lid open | Close it: advice starts again by itself |
| Heating up | Nothing, it is already rising |
| Add charcoal | Air is no longer enough: add lit charcoal |
| Too hot, wait | The vents are not enough: keep the lid closed and wait for it to come down |

<br clear="right">

The times of the meat appear when the core has risen by about 8 °C. The margin is wide at first, then it narrows.

**The rate.** Below the core temperature you read how many degrees it goes up in an hour, for example "+7.1°/h, speeding up".
Near zero the meat is in the stall; when the number goes up again, the stall is ending. It appears after about a quarter
of an hour of readings, half an hour with thermometers that only show whole degrees.

**The stall.** Between 55 and 85 °C the core of large pieces can stop for hours, because the surface dries and cools
down. It is normal. From 68 °C, for the cuts that suit it, you are told to check the bark: if it is dark and
firm, and doesn't come off with a fingernail, you can wrap the meat. If it is soft or wet, wait. When you wrap it, press
**I wrapped it**, so that the times are worked out again. **I wrapped it** and **I took it off** need two taps: the second one confirms.

**If you move the probe** within the same meat, press **I moved the probe** twice. The readings from before stay good for the
spot where it was, and the jump isn't taken for a fault.

## Taking it off and resting

| Time to take it off | The rest |
|---|---|
| <img src="../images/en/telefono-togli.png" alt="Alert to take the meat off" width="320"> | <img src="../images/en/telefono-riposo.png" alt="The meat resting, dark theme" width="320"> |

For roasts and steaks the alert comes before the temperature you chose, because the core keeps rising while it rests.
Press **I took it off** and leave the probe in: you will see the highest temperature reached and when to serve. If it
stays below the target, you can press **Back on the grill**.

**Try it in several spots.** The probe only knows the spot it is in. If you find one that is less done, move the probe there and
press **Another spot is behind** twice: the meat goes back to cooking, and after about 5 minutes you have the new times.

## Finishing in the oven

<img src="../images/en/forno.png" alt="Moving to the oven: temperature, and wrapped or uncovered" width="320" align="right">

You can smoke on the grill and finish in the oven, usually with the meat wrapped. Leave the probe in, then:

1. Press **Moved to the oven** and set how hot the oven is.
2. Choose **Wrapped or covered**, or **Uncovered**.

From then on times and alerts use the temperature of the oven. If you change it, change it in the card too. If no other meat is
left on the grill, advice and alerts about the fire stop and you can put it out. **Back on the grill** is for when you move it back. Don't
press **End** while the meat is in the oven, unless you have already started another cook: its times and alerts would end too.

The calculation trusts the temperature you enter: many ovens are off by 10 °C or more.

### Cooking something else on the grill meanwhile

When nothing is left on the grill, press **New cook on the grill** twice. A new cook starts, with its own time, charts and
advice: choose target, meats and probes as usual. The meat in the oven moves under **From the cook before** and goes on by
itself, with its own probe, times and alerts.

| 1. Nothing on the grill | 2. The new cook | 3. Both meats |
|---|---|---|
| <img src="../images/en/niente-sul-bbq.png" alt="Nothing on the grill, with the button New cook" width="240"> | <img src="../images/en/nuova-cottura.png" alt="The new cook, with a target of 180 degrees" width="240"> | <img src="../images/en/due-cotture.png" alt="The chicken on the grill and the pulled pork in the oven" width="240"> |

*An example, from a simulated cook:* at 12:40 the pulled pork, at 68°, is wrapped and goes into an oven at 130°. At 12:50 a new cook starts,
with a target of 180° and the Weber strategy, and the vents are opened. At 13:36 a chicken goes on. The pulled pork is ready at 14:53, the
chicken at 15:05.

- **End** closes only the cook on the grill. The meat from before is closed with **End this meat**, two taps.
- The diary gets two cooks. The one of the meat finished in the oven includes its time on the grill. If more meats of the same
  cook were in the oven, they stay together in one entry, written when you end the last one.
- The meat in the oven keeps its place. If there are no places left, end a piece of meat to free one.
- If you put it back on the grill while another cook is running, leave it in the oven in the card and set the oven as hot as the
  grill. If the grill is free, use **Back on the grill** instead: its own cook goes on there.
- **Resume the last one** also works for meat in the oven that you ended by mistake, if its place is still free.

## At the end

Press **End** twice: the second time confirms. The cook goes into the diary with its length, average temperature, time
spent in the range and number of moves. If you ended it by mistake, use **Resume the last one**.

Tap a cook of the diary to open it again. You will find the charts of the grill and of each meat, also with its rate of rise, with the target and the
range of that day, and the list of what happened: vents moved, lid opened, meat wrapped and taken off. You can rate it,
write notes and delete it. The last 40 cooks have their charts.

<img src="../images/en/diario.png" alt="The diary of the cooks" width="560">

<img src="../images/en/passata.png" alt="Charts of a past cook: grill, meat finished in the oven and how fast it went up" width="320">

After a cook of at least an hour, BBQ Pilot remembers how much your grill heats, and starts from there next time.

Did something go wrong, or was the advice mistaken? [Send the cook](reports.md#sending-a-cook) before you end another one.
