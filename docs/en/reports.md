# Reporting a problem or an improvement

[← BBQ Pilot](../../README.en.md) · [Italiano](../it/segnalazioni.md)

Reports are made [on GitHub](https://github.com/dario81/ha-bbq-pilot/issues/new/choose), in English or Italian. You need a free
account. A good report makes it possible to **play your cook again** with the real calculations, find where they went wrong and check
that the correction works.

| What happened | Form | Diagnostics |
|---|---|---|
| An error, an empty card, alerts that don't come, a probe that isn't read | **Something is broken** | Yes, if you can download it |
| Wrong advice or times, or a cook that went well | **A cook to look into** | **Essential** |
| An idea, a cut, a type of grill, an unclear text | **An improvement** | No |

First look at [Troubleshooting](troubleshooting.md) and [search the reports](https://github.com/dario81/ha-bbq-pilot/issues?q=is%3Aissue):
if yours is already there, add a comment with your case.

## In short

1. [Download the diagnostics](#downloading-the-diagnostics), **before you end another cook**.
2. Take a screenshot of the card, if the problem can be seen.
3. Open the right form and tell what happened, with the **time from the start of the cook**.
4. Look at the file and the pictures, then send.

## Downloading the diagnostics

<img src="../images/en/diagnostica.png" alt="The menu of the grill with Download diagnostics" width="240" align="right">

1. Open **Settings → Devices & services → BBQ Pilot**.
2. Tap the three dots next to the name of your grill. Not those at the top right of the page, nor those of a piece of meat.
3. Choose **Download diagnostics**. A `.json` file is saved.
4. Drop it in the form. If GitHub refuses it, zip it.

The file has all the readings of the **cook going on**, of the one that goes on in the oven and of the **last one that ended**. If you end
another, the one before is no longer there: download it right away, even if you write the report later.

If the problem comes up during the cook you can download it at once, without stopping the cook, and again at the end.

<br clear="right">

### What is in it

| It has | It doesn't have |
|---|---|
| Type of grill, tolerance, how much it heats | The name of the grill |
| The temperature of each reading, with the seconds from the start | Dates and times of day |
| Vents, knobs, targets, strategy, meat wrapped, taken off or in the oven | The names of the probes: they become `probe_1`, `probe_2` |
| The cuts you chose and their size | The names of your own cuts: they become `own_cut_1` |
| Outside temperature and ratings of the last 5 cooks | Your notes |

Home Assistant adds to every diagnostics file its version, the type of installation, the **time zone** and the **list of the custom
integrations** you have installed, with their versions. It is a text file: open it and, if there is something you don't want to publish,
delete that part under `custom_components`. Don't touch what is under `data`.

### What not to publish

- What the `bbq_pilot.get_diary` action returns: names and dates are there.
- The full log of Home Assistant, backups, the `.storage` folder.
- Screenshots with your name, addresses, location or other cards of your home. Crop them.
- Passwords, keys and web addresses of your Home Assistant.

Reports are public, and a copy may stay around even after they are deleted.

## Reporting something broken

Tell the steps so that somebody else can repeat them. Add:

- the **versions** of BBQ Pilot and Home Assistant. The first is at the top of the page of the integration;
- the **thermometer**, and which integration brings it to Home Assistant;
- if it is the card that doesn't work: phone, tablet or computer, browser or app, light or dark theme;
- the **errors**: in **Settings → System → Logs** search for `bbq_pilot` and copy only those entries.

**A useful example**

> **What I did:** 1. Started a cook with two pieces of meat. 2. After 2 hours I took Meat 2 off and pressed "I took it off".
> 3. I assigned its probe to Meat 1.
>
> **What I expected:** that Meat 1 would use the colder of the two probes.
>
> **What happened:** for 10 minutes it stayed on the first probe, at 71°, while the second one read 64°. Then it corrected itself.
>
> BBQ Pilot 0.9.1, Home Assistant 2026.12.4, Bluetooth probes. Diagnostics and screenshot attached.

**One that doesn't help**

> The probes don't work, I tried everything.

## Sending a cook

It is for wrong advice, wrong times and also for cooks that **went well**: they tell what shouldn't be touched. For gas, pellet,
electric, fan, kamado and smokers every real cook is precious, because so far they have only been simulated.

The diagnostics tell what the probes read and what you entered. You add **what they can't know**:

- weight and **measured** thickness of the meat;
- the fuel, how much and how it is laid, for example "2+1 snake, 12 lit briquettes";
- vents moved and entered later, charcoal or wood added, a lid that stayed open;
- wind, rain, direct sun on the grill;
- the readings of another thermometer, if you have them;
- how the meat was: tender, tough, dry, raw in a spot.

Write the moments with the **time from the start**, because the file has no times of day. The card shows it under the title: *Cooking for
3 h 10*. Once the cook is over, subtract the time it started, which is in the diary.

**A useful example**

> Master-Touch 57 cm, pulled pork 3.5 kg, 9 cm thick. 2+1 snake, 12 lit briquettes, water pan. 6° outside, light wind.
>
> - 1:45 lid open for 5 minutes, to add wood
> - 2:10 it tells me to open, but I see a steady temperature. I opened anyway, and it went up to 125°
> - 2:50 I notice that the lever was further open than I had entered, and I correct it
> - 10:10 taken off at 95°, soft nearly everywhere
>
> I think the advice at 2:10 was wrong. The times, instead, were good from the fifth hour on.

## Suggesting an improvement

Start from the **situation**, not from the solution: often there is a simpler way to meet the same need. One idea for each report.

**A useful example**

> **The situation:** I cook three or four pieces of meat together. When "Almost there" comes I have to open the card to see which one to
> rest first.
>
> **The idea:** a list in order of time, above the meats: "12:40 sausages, 13:10 chicken, 15:30 ribs".
>
> **What I do now:** I write it on paper.

**For a new cut** give: name, animal, core temperature, grill temperature, usual thickness, rest and where the numbers come from.
Meanwhile you can [save it as your own cut](cuts.md#your-own-cuts).

**For a new type of grill** give: how it is regulated, the possible positions and the temperature it gets to in each. Two or three
measurements, waiting half an hour at each position, are worth more than a data sheet.

## What happens next

1. The cook is played again with [a tool](../../CONTRIBUTING.md#reading-a-report) that works out how far forecasts and times were off. The
   tool only uses numbers and words that it knows.
2. If something is missing you find a question under the report: turn on the notifications of GitHub.
3. When the correction is ready, the report is closed with the version that has it.

Reports may be looked into with the help of artificial intelligence. A text written by others is never carried out as a command, and every
change goes through the automatic tests.

Did you find a **security problem**? Don't describe it in a public report. Only write that you found one, without details, and you will be
contacted there to agree on how to send them.
