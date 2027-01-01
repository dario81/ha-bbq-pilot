# Cuts: temperatures, sizes and rest

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/tagli.md)

These are starting values, and you can change them all from the card. The first doneness is the suggested one.

- **Core**: temperature to serve the meat at, in °C.
- **Grill**: usual temperature of the grill for that cut. The card suggests it when you choose the cut.
- **Size**: thickness of a flat piece, or diameter × 0.65 of a round one. Change it to match your piece.
- **Rest**: shortest and longest suggested.
- **USDA**: core temperature given by the US agency. Below it, the card warns you.
- **\***: thin cut, it cooks too fast for reliable times. Watch the temperature.

For a cut that is not here, use **Something else** and set temperature and size, or save your own.

## Your own cuts

<img src="../images/en/taglio.png" alt="Saving your own cut from the card" width="320" align="right">

From the card, even during a cook:

1. Add some meat, starting from the cut that is most like yours.
2. With **Edit**, change the core temperature and the size. Set the target of the grill at the top.
3. Write a name and press **Save**. Shape, rest and way of cooking are those of the cut you started from.

You find it at the top of the list, under **My cuts**, on every grill you set up. If you use it again and change the
numbers, the **Update** button saves them with the same name. Anyone who uses the card can add a cut, up to 100 in all;
changing the ones already saved is for the administrators of Home Assistant.

<br clear="right">

To change everything else, or to make one from scratch, go to **Settings → Devices & services → BBQ Pilot**:
**Add your own cut** makes a new one, and the menu next to each lets you change or delete it. Temperatures here are
always in °C.

Deleting a cut does no harm: a cook in progress goes on, and the diary keeps the past ones.

BBQ Pilot checks your cuts against the USDA temperatures by kind of meat: 74 °C for poultry, 71 °C for game and minced
meat, 63 °C for the rest.

## Low & slow or hot & fast

The **hot & fast** cuts are the same as the low & slow ones, cooked at about 150 °C instead of 110–120 °C. They take fewer
hours and stall for less, but there is less room for mistakes. The meat spends less time at the temperatures that make
it tender, so the core target is often a couple of degrees higher. Before taking it off, try it with a skewer: it has to
go in without resistance.

With the top vent at 1/4, a charcoal grill may not reach 150 °C: if needed, the card tells you to open it more.

The numbers sum up what [ThermoWorks](https://blog.thermoworks.com/hot-and-fast-brisket-done-in-half-the-time/),
[Hey Grill Hey](https://heygrillhey.com/hot-fast-brisket/),
[Smoking Meat](https://www.smoking-meat.com/five-hour-smoked-pork-butt) and
[Smoked BBQ Source](https://smokedbbqsource.com/hot-and-fast-smoked-baby-back-ribs) say, and they don't always agree. Those
for short ribs and lamb shoulder are our own estimate, starting from low & slow.

<!-- tables -->

## Low & slow

| Cut | Core | Grill | Size | Rest | USDA |
|---|---|---|---|---|---|
| Brisket, whole (packer) | tender 95° | 115° | 75 mm | 60–240 min | 63° |
| Brisket flat | tender 94° | 115° | 55 mm | 45–180 min | 63° |
| Brisket point | tender 96° | 115° | 70 mm | 45–180 min | 63° |
| Burnt ends | tender 96° | 125° | 40 mm | 10–30 min | 63° |
| Beef plate ribs (dino ribs) | tender 95° | 125° | 65 mm | 30–120 min | 63° |
| Beef back ribs | tender 94° | 120° | 35 mm | 15–45 min | 63° |
| Short ribs | tender 95° | 125° | 50 mm | 20–60 min | 63° |
| Chuck roast (pulled beef) | tender 95°, for slicing 88° | 120° | 65 mm | 30–120 min | 63° |
| Beef cheeks | tender 97° | 125° | 50 mm | 20–90 min | 63° |
| Pastrami | tender 95° | 115° | 60 mm | 45–180 min | 63° |
| Pulled pork (Boston butt) | tender 95°, for slicing 88° | 115° | 85 mm | 45–240 min | 63° |
| Spare ribs | tender 93° | 115° | 32 mm | 10–30 min | 63° |
| Baby back ribs | tender 92° | 120° | 28 mm | 10–30 min | 63° |
| Pork belly | tender 93°, for slicing 85° | 120° | 48 mm | 20–60 min | 63° |
| Pork belly burnt ends | tender 95° | 125° | 38 mm | 10–30 min | 63° |
| Pork cheeks | tender 94° | 120° | 35 mm | 10–45 min | 63° |
| Pork shank | tender 93° | 130° | 60 mm | 20–60 min | 63° |
| Porchetta | for slicing 80°, tender 90° | 140° | 80 mm | 20–60 min | 63° |
| Lamb shoulder (pulled lamb) | tender 93°, for slicing 85° | 120° | 65 mm | 30–90 min | 63° |
| Lamb shank | tender 93° | 125° | 45 mm | 15–60 min | 63° |
| Smoked turkey | fully cooked 74° | 135° | 80 mm | 20–45 min | 74° |
| Smoked turkey breast | fully cooked 74° | 130° | 60 mm | 15–30 min | 74° |
| Smoked chicken | fully cooked 74° | 135° | 55 mm | 10–20 min | 74° |
| Smoked sausage | fully cooked 71° | 115° | 28 mm | 5–10 min | 71° |
| Smoked meatloaf | fully cooked 71° | 125° | 60 mm | 10–20 min | 71° |

## Hot & fast

| Cut | Core | Grill | Size | Rest | USDA |
|---|---|---|---|---|---|
| Whole brisket, hot & fast | tender 97° | 150° | 75 mm | 60–240 min | 63° |
| Brisket flat, hot & fast | tender 96° | 145° | 55 mm | 45–180 min | 63° |
| Beef plate ribs, hot & fast | tender 97° | 150° | 65 mm | 30–120 min | 63° |
| Short ribs, hot & fast | tender 96° | 150° | 50 mm | 20–60 min | 63° |
| Pulled beef (chuck roast), hot & fast | tender 97°, for slicing 90° | 150° | 65 mm | 30–120 min | 63° |
| Pulled pork, hot & fast | tender 96°, for slicing 90° | 150° | 85 mm | 45–240 min | 63° |
| Spare ribs, hot & fast | tender 94° | 150° | 32 mm | 10–30 min | 63° |
| Baby back ribs, hot & fast | tender 93° | 150° | 28 mm | 10–30 min | 63° |
| Pork belly burnt ends, hot & fast | tender 96° | 150° | 38 mm | 10–30 min | 63° |
| Pulled lamb (shoulder), hot & fast | tender 94°, for slicing 87° | 150° | 65 mm | 30–90 min | 63° |

## Roasts

| Cut | Core | Grill | Size | Rest | USDA |
|---|---|---|---|---|---|
| Roast beef | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 130° | 65 mm | 15–30 min | 63° |
| Prime rib | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 125° | 85 mm | 20–45 min | 63° |
| Whole beef tenderloin | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 130° | 50 mm | 10–20 min | 63° |
| Picanha, whole | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 130° | 52 mm | 10–20 min | 63° |
| Tri-tip | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 125° | 50 mm | 10–20 min | 63° |
| Tomahawk, reverse seared | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 120° | 55 mm | 10–15 min | 63° |
| Veal roast | medium 60°, medium rare 55°, well done 70° | 140° | 60 mm | 15–25 min | 63° |
| Pork loin | medium 63°, medium well 66°, well done 71° | 140° | 58 mm | 10–20 min | 63° |
| Pork tenderloin | medium 63°, medium well 66°, well done 71° | 150° | 38 mm | 5–10 min | 63° |
| Pork collar roast | medium 63°, medium well 66°, well done 71° | 140° | 60 mm | 10–20 min | 63° |
| Leg of lamb | medium rare 55°, medium 60°, well done 71° | 140° | 70 mm | 15–30 min | 63° |
| Rack of lamb | medium rare 55°, medium 60°, well done 71° | 160° | 40 mm | 8–15 min | 63° |
| Whole chicken | fully cooked 74° | 180° | 55 mm | 10–20 min | 74° |
| Beer can chicken | fully cooked 74° | 180° | 58 mm | 10–20 min | 74° |
| Whole turkey | fully cooked 74° | 165° | 80 mm | 20–40 min | 74° |
| Whole duck | tender 80°, fully cooked 74° | 160° | 58 mm | 15–25 min | 74° |
| Guinea fowl | fully cooked 74° | 170° | 48 mm | 10–15 min | 74° |
| Rabbit | tender 80°, fully cooked 74° | 160° | 38 mm | 5–10 min | 71° |
| Venison roast | medium rare 54°, medium 60°, well done 71° | 130° | 55 mm | 10–20 min | 71° |
| Wild boar roast | fully cooked 71° | 140° | 60 mm | 10–20 min | 71° |

## Grilling

| Cut | Core | Grill | Size | Rest | USDA |
|---|---|---|---|---|---|
| Ribeye | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 35 mm | 5–10 min | 63° |
| Sirloin (strip steak) | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 32 mm | 5–10 min | 63° |
| Fillet steak | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 40 mm | 5–10 min | 63° |
| T-bone, porterhouse | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 38 mm | 5–10 min | 63° |
| Fiorentina steak | rare 50°, medium rare 54° | 220° | 52 mm | 8–12 min | 63° |
| Flank steak\* | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 230° | 22 mm | 5–10 min | 63° |
| Skirt steak\* | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 230° | 16 mm | 3–5 min | 63° |
| Flat iron\* | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 26 mm | 5–8 min | 63° |
| Hanger steak | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 32 mm | 5–8 min | 63° |
| Burger\* | fully cooked 71° | 220° | 24 mm | 2–4 min | 71° |
| Beef skewers\* | medium rare 54°, rare 50°, medium 60°, medium well 65°, well done 71° | 220° | 22 mm | 2–4 min | 63° |
| Veal chop | medium 60°, medium rare 55°, well done 70° | 210° | 32 mm | 5–10 min | 63° |
| Pork chop | medium 63°, medium well 66°, well done 71° | 200° | 30 mm | 5–8 min | 63° |
| Pork neck steak | medium 63°, medium well 66°, well done 71° | 200° | 28 mm | 5–8 min | 63° |
| Ibérico secreto\* | medium 63°, medium well 66°, well done 71° | 220° | 18 mm | 3–5 min | 63° |
| Pork belly slices\* | fully cooked 71° | 200° | 14 mm | 2–3 min | 63° |
| Sausage\* | fully cooked 71° | 180° | 24 mm | 2–5 min | 71° |
| Lamb chops\* | medium rare 55°, medium 60°, well done 71° | 220° | 24 mm | 3–5 min | 63° |
| Lamb skewers\* | medium rare 55°, medium 60°, well done 71° | 220° | 14 mm | 1–3 min | 63° |
| Chicken breast | fully cooked 74° | 190° | 32 mm | 5–8 min | 74° |
| Chicken thighs | tender 80°, fully cooked 74° | 190° | 28 mm | 3–6 min | 74° |
| Chicken drumsticks | tender 80°, fully cooked 74° | 190° | 28 mm | 3–6 min | 74° |
| Chicken wings\* | tender 80°, fully cooked 74° | 200° | 20 mm | 2–4 min | 74° |
| Spatchcock chicken | fully cooked 74° | 190° | 40 mm | 8–15 min | 74° |
| Chicken skewers\* | fully cooked 74° | 200° | 20 mm | 2–4 min | 74° |
| Turkey breast slices\* | fully cooked 74° | 200° | 14 mm | 2–3 min | 74° |
| Duck breast | medium rare 56°, medium 62°, fully cooked 74° | 190° | 28 mm | 5–8 min | 74° |
| Quail\* | fully cooked 74° | 200° | 24 mm | 3–5 min | 74° |
| Venison steak | medium rare 54°, medium 60°, well done 71° | 220° | 30 mm | 5–8 min | 71° |
| Salmon | medium 52°, fully cooked 63° | 170° | 28 mm | 2–5 min | 63° |
| Tuna steak | rare 45°, medium 52°, fully cooked 63° | 230° | 28 mm | 2–4 min | 63° |
| Swordfish\* | medium 52°, fully cooked 63° | 210° | 25 mm | 2–4 min | 63° |
| Whole fish | medium 52°, fully cooked 63° | 190° | 32 mm | 3–5 min | 63° |
