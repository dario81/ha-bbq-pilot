# The card, part by part

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/scheda.md)

On a phone the parts are one below the other, in this order. On tablets and computers the grill is on the left and the meats on the right.

<img src="../images/en/tablet.png" alt="The card on a tablet: the grill on the left, the meats on the right" width="720">

## The grill

<img src="../images/en/esempio-sfera-pulled.png" alt="The part of the grill: temperature, target, advice, vents, strategy, charcoal and chart" width="320" align="right">

From top to bottom:

1. **Title and length.** *Cooking for 3 h 31* counts from when you pressed **Start the cook**. **End** needs two taps.
2. **Temperature now**, in large. With more probes on the grill it is their mean. Next to it: where it will be **in 30 minutes** if you
   touch nothing, and the temperature **outside**.
3. **Grill target**, to change with − and +. It is the one near the meat, not the one on the display of the grill.
4. **The advice.** Orange if there is something to do, red if it is urgent. *If nothing changes* tells where it will get if left like
   this; *This way* where it will get if you follow the advice.
5. **The blue button**, to press *after* doing what is written. It enters all the advised positions at once.
6. **Vents, knobs or set temperature.** The orange border shows which one to move, the arrow from where to where. Tap a vent to enter a
   different position.
7. **Strategy** and **Charcoal**, only for grills with vents.
8. **The chart.** Solid line: what happened. Dotted: the forecast. Green: target and tolerance. The small triangles at the bottom are the
   times when you moved the vents.

<br clear="right">

What changes with the type of grill:

| Vents | Gas knobs | Set temperature | Nothing to set |
|---|---|---|---|
| <img src="../images/en/esempio-smoker-brisket.png" alt="Smoker with its two vents" width="200"> | <img src="../images/en/esempio-gas-ribs.png" alt="Gas with three knobs" width="200"> | <img src="../images/en/esempio-pellet-brisket.png" alt="Pellet with the temperature to set" width="200"> | <img src="../images/en/esempio-offset.png" alt="Offset, forecast only" width="200"> |

## Each piece of meat

<img src="../images/en/esempio-pellet-tacchino.png" alt="The panel of a piece of meat" width="320" align="right">

1. **The cut**, the suggested grill temperature and the **state**. **Edit** opens cut, doneness, core temperature and thickness.
2. **Take off at**: the most likely time.
3. **Core**: temperature now / target, and how much it goes up in an hour.
4. **The range**, for example *between 12:13 and 14:12*. It matters more than the single time, above all at first.
5. **At how many degrees to take it off**, how far it will go up while it rests and from when it can be served.
6. **The chart**, with the dotted forecast.
7. **The buttons**: only the ones that are useful at that moment appear.

<br clear="right">

| State | Meaning |
|---|---|
| Waiting | No reading from the probe |
| Estimating | The meat has to warm up by about 8 °C before a time is given |
| Cooking | All is going on |
| Stall | The temperature has stopped. It is normal, and can last hours |
| Almost there | About 5 minutes left |
| Take it off now | It is time |
| Resting | You took it off. The probe follows the highest temperature |
| Ready | It has rested enough |

## The buttons of the meat

Those that change the calculations need **two taps**: after the first one the text changes, for example *Tap again: I wrapped it*. If you
don't confirm, nothing happens.

| Button | When to press it |
|---|---|
| **Meat goes on now** | When you put the meat on, if its probe was already turned on |
| **I wrapped it** / **I unwrapped it** | As soon as you close or open the foil or the paper |
| **I took it off** / **Back on the grill** | When you take it off, or put it back |
| **I moved the probe** | The probe is in another spot of the same meat |
| **Another spot is behind** | You found a spot that is less done, and put the probe there |
| **Moved to the oven** / **Back on the grill** | When you [finish in the oven](first-cook.md#finishing-in-the-oven), or take it back to the grill |
| **End this meat** | Only for meat in the oven from the cook before |

If you forgot one, press it as soon as you remember: better late than never.

## The probes

<img src="../images/en/sonde.png" alt="The probes with their job and two warnings" width="408">

A list with all your thermometers. For each probe choose **Grill**, **Meat 1**, **Meat 2**… or **Not used**. You can change it during a cook
too. The warnings in red are explained in [Troubleshooting](troubleshooting.md#when-a-probe-has-a-problem).

The most common ways:

| You have | How to assign them |
|---|---|
| One probe | To the meat if you want the times, to the grill if you want advice on the temperature |
| Two probes | One to the grill, one to the meat |
| Three probes | Grill, Meat 1 and Meat 2; or the grill and two in the same meat: the coldest one counts |
| A thermometer for the grill and one for the meat | As above: they can be of different brands |

## Past cooks

<img src="../images/en/diario.png" alt="The diary of the cooks" width="560">

Tap a cook to open its charts, timeline, rating and notes again. The notes are the right place for weight, wood and what to change next time.
**Resume the last one** is for when you ended it by mistake. The option `diary: false` hides this part.

## Two cards, one for the kitchen

You can put the card in more dashboards: they all show the same cook. For example, on the kitchen tablet without the diary:

```yaml
type: custom:bbq-pilot-card
title: Cooking
diary: false
```

With more than one grill, use a card for each and choose which one to show in the editor, under **Grill**.
