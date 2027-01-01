<img src="custom_components/bbq_pilot/brand/icon@2x.png" alt="" width="96" align="right">

# BBQ Pilot

[Italiano](README.md)

A Home Assistant integration for cooking on a grill: charcoal, gas, pellet or electric. It tells you how to keep the
temperature steady, when to take the meat off and how long to rest it. It works with any thermometer that is
already in Home Assistant.

> **Beta version.** The calculations have been checked on simulated cooks and on a single real one, pulled pork on a Weber
> Master-Touch. Use it together with your thermometer and your experience, not instead of them. Your cooks help to improve it:
> [here is how to send them](docs/en/reports.md).

![The card on a tablet, during a simulated cook](docs/images/en/tablet.png)

*The pictures of cooks in progress come from simulated cooks.*

## What it does

- **Grill temperature**: it suggests the one that suits the cut, forecasts where it will be in half an hour and advises
  how far to move the vents, the knobs or the set temperature. For the vents it has four strategies, and you can change
  them even during a cook. It recognises an open lid and warns you when the fire seems to be running out.
- **Meat**: when to take it off, with a margin, at what temperature, how long to rest it and when to serve it.
- **As many probes as you want**, even from different thermometers. At every cook you choose what each one measures: the grill or a piece of meat.
- **It checks the probes**: it discards impossible jumps, and warns you when a probe can't be trusted, doesn't answer or
  disagrees with the others.
- **88 cuts ready to use**: low & slow, hot & fast, roasts and grilling. [Full list](docs/en/cuts.md)
- **Your own cuts**: save temperatures and size from the card, with the name you like. [How to](docs/en/cuts.md#your-own-cuts)
- **Alerts on your phone**, with buttons to answer.
- **Finishing in the oven**: smoke on the grill and go on in the oven, with times and alerts,
  also while you cook something else on the grill. [How to](docs/en/first-cook.md#finishing-in-the-oven)
- **A diary** of past cooks, to open again with charts, timeline, rating and notes.
- **A card** for phones and tablets, in English and Italian, in °C or °F.

BBQ Pilot only gives advice: **it doesn't move the vents and doesn't control the grill**.

## What you need

- Home Assistant 2026.10 or later.
- At least one temperature sensor in Home Assistant. To get everything, you need a probe on the grate and one in the meat.
- A grill. With charcoal, one with a bottom vent and a top vent: Weber Master-Touch, other kettles, bullet smokers,
  kamados. As an experiment, also [gas, pellet, electric and others](docs/en/other-grills.md).

**Known limits of the beta**

- Times of ribs and thin cuts: they can be too late, even by hours. Trust the bend test.
- While a pellet grill heats up, "Lid open" can appear even if it is closed.
- With gas, a flame that goes out is at first taken for an open lid: if the temperature drops fast, check it at once.
- Offsets and wood ovens give many alerts: raise the tolerance to 20 °C.

With a single probe, only the part you gave it to works. Without the grill probe, the times of the meat are less
accurate.

## Installation

**With HACS**

1. In HACS open the three-dot menu and choose **Custom repositories**.
2. Paste `https://github.com/dario81/ha-bbq-pilot`, type **Integration**.
3. Search for **BBQ Pilot**, download it and restart Home Assistant.

**By hand**: copy `custom_components/bbq_pilot` to the `custom_components` folder of Home Assistant and restart.

## Setup

1. **Settings → Devices & services → Add integration → BBQ Pilot**.
2. Choose the name and the type of grill. For gas it also asks how many burners it has.
3. Choose the probes and, if you want, the outside temperature and who to alert.

| The grill | Thermometers and alerts |
|---|---|
| ![The types of grill to choose from](docs/images/en/tipi.png) | ![Probes, outside temperature, alerts and tolerance](docs/images/en/termometri.png) |

| Field | What it is for |
|---|---|
| Type | How the grill is regulated: the advice depends on it. To change it, add the integration again |
| Probes | The temperature sensors of all your thermometers. What each one measures is chosen at every cook |
| Temperature it is set to | Only for pellet, electric and charcoal with a fan. Optional: the thermostat of the grill, if it is already in Home Assistant |
| Outside temperature | Optional: a sensor or a weather service. Without it, 15 °C is assumed |
| Who to alert | Optional. Phones with the Home Assistant app also get buttons to answer |
| Tolerance | How far the grill can be from the target before you get advice, from 4 to 20 °C. It starts at 8 °C |

You can change probes, alerts and tolerance at any time, even during a cook, with the gear of the integration.

## The card

How to read it, and what each button is for: [The card, part by part](docs/en/card.md).

In a dashboard choose **Add card** and search for **BBQ Pilot**. In YAML:

```yaml
type: custom:bbq-pilot-card
```

| Option | Meaning |
|---|---|
| `title` | Title of the card |
| `entry` | Which grill to show, if you have more than one |
| `diary` | `false` hides the past cooks |
| `master_touch` | `true` draws the vents of the Weber Master-Touch: the lever under the holes and the disc on the lid. [How to read them](docs/en/vents.md#the-vents-of-the-master-touch) |

## Guides

**To begin**

- [Your first cook, step by step](docs/en/first-cook.md)
- [The card, part by part](docs/en/card.md)

**Examples, from start to end**

| Your grill | Examples |
|---|---|
| Kettle, Weber Master-Touch | [Pulled pork on a snake, spare ribs, chicken, tomahawk](docs/en/charcoal-examples.md#kettle-grills-and-the-weber-master-touch) |
| Bullet smoker | [Brisket, short ribs and sausages together](docs/en/charcoal-examples.md#bullet-smoker) |
| Kamado | [Pulled pork overnight, roast beef](docs/en/charcoal-examples.md#kamado) |
| Gas | [Baby back ribs, chicken, picanha with the flame going out](docs/en/other-grill-examples.md#gas) |
| Pellet | [Hot & fast brisket, turkey](docs/en/other-grill-examples.md#pellet) |
| Electric | [Sausages, smoked chicken](docs/en/other-grill-examples.md#electric) |
| Charcoal with a fan | [Pulled pork, leg of lamb](docs/en/other-grill-examples.md#charcoal-with-an-automatic-fan) |
| Offset, wood oven and others | [Beef ribs, pork loin](docs/en/other-grill-examples.md#other-grills) |

**To know more**

- [How to set the vents](docs/en/vents.md)
- [Gas, pellet, electric and other grills](docs/en/other-grills.md)
- [Cuts: temperatures, sizes and rest](docs/en/cuts.md)
- [Entities, alerts and automations](docs/en/automations.md)
- [How the times of the meat are estimated](docs/en/times.md)
- [How the calculations work, and how accurate they are](docs/en/calculations.md)

**If something is wrong, or could be better**

- [Troubleshooting](docs/en/troubleshooting.md)
- [Reporting a problem, sending a cook, suggesting an improvement](docs/en/reports.md)

## Food safety

For every cut the card knows the core temperature given by the USDA, and warns you if you choose a lower one. The
choice is up to the cook. Always check poultry and ground meat with a reliable thermometer, in more than one spot.

## Privacy

All calculations happen inside Home Assistant. The integration sends no data to external services and needs no account.

## Notes

An independent project, not affiliated with Weber, MEATER, Inkbird or any other manufacturer. [MIT](LICENSE) license.
To contribute, see [CONTRIBUTING.md](CONTRIBUTING.md).
