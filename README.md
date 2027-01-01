<img src="custom_components/bbq_pilot/brand/icon@2x.png" alt="" width="96" align="right">

# BBQ Pilot

[English](README.en.md)

Integrazione per Home Assistant per chi cucina sul BBQ: a carbone, a gas, a pellet o elettrico. Dice come tenere
stabile la temperatura, quando togliere la carne e quanto farla riposare. Funziona con qualsiasi termometro già
presente in Home Assistant.

> **In prova.** I calcoli sono stati verificati solo con cotture simulate, non ancora su cotture vere. Usala
> insieme al termometro e all'esperienza, non al loro posto.

![La scheda su un tablet, durante una cottura simulata](docs/images/it/tablet.png)

*Le immagini di cotture in corso vengono da una cottura simulata.*

## Che cosa offre

- **Temperatura del BBQ**: suggerisce quella adatta al taglio, prevede dove sarà tra mezz'ora e consiglia di quanto
  muovere le prese, le manopole o la temperatura impostata. Per le prese offre quattro strategie, da cambiare anche
  a cottura avviata. Riconosce il coperchio aperto e avvisa quando il fuoco sembra finire.
- **Carne**: ora in cui toglierla, con un margine, temperatura a cui toglierla, riposo e ora in cui servirla.
- **Quante sonde vuoi**, anche di termometri diversi. A ogni cottura scegli cosa misura ognuna: il BBQ o una carne.
- **Controllo delle sonde**: scarta i salti impossibili e avvisa se una sonda è inaffidabile, non risponde o non
  concorda con le altre.
- **88 tagli pronti**: low & slow, hot & fast, arrosti e griglia. [Elenco completo](docs/it/tagli.md)
- **I tuoi tagli**: salva dalla scheda temperature e misure con il nome che vuoi. [Come si fa](docs/it/tagli.md#i-tuoi-tagli)
- **Avvisi sul telefono**, con i pulsanti per rispondere.
- **Finire in forno**: affumichi nel BBQ e prosegui in forno, con tempi e avvisi, anche
  mentre sul BBQ cuoci altro. [Come si fa](docs/it/prima-cottura.md#finire-in-forno)
- **Diario** delle cotture passate, da riaprire con grafici, cronologia, voto e note.
- **Scheda** per telefono e tablet, in italiano e in inglese, in °C o °F.

BBQ Pilot consiglia soltanto: **non muove le prese d'aria e non comanda il BBQ**.

## Che cosa serve

- Home Assistant 2026.10 o successivo.
- Almeno un sensore di temperatura in Home Assistant. Per avere tutto servono una sonda sulla griglia e una nella carne.
- Un BBQ. A carbone, con una presa sotto e una sopra: Weber Master-Touch, altri BBQ a sfera, affumicatori verticali,
  kamado. In forma sperimentale anche [gas, pellet, elettrici e altri](docs/it/altri-bbq.md).

Con una sola sonda funziona solo la parte che le hai assegnato. Senza la sonda del BBQ, i tempi della carne sono
meno precisi.

## Installazione

**Con HACS**

1. In HACS apri il menu con i tre puntini e scegli **Repository personalizzati**.
2. Incolla `https://github.com/dario81/ha-bbq-pilot`, tipo **Integrazione**.
3. Cerca **BBQ Pilot**, scaricala e riavvia Home Assistant.

**A mano**: copia `custom_components/bbq_pilot` nella cartella `custom_components` di Home Assistant e riavvia.

## Configurazione

1. **Impostazioni → Dispositivi e servizi → Aggiungi integrazione → BBQ Pilot**.
2. Scegli il nome e il tipo di BBQ. Per il gas ti chiede anche quanti bruciatori ha.
3. Scegli le sonde e, se vuoi, la temperatura esterna e chi avvisare.

| Il BBQ | Termometri e avvisi |
|---|---|
| ![Nome e tipo di BBQ](docs/images/it/bbq.png) | ![Sonde, temperatura esterna, avvisi e tolleranza](docs/images/it/termometri.png) |

| Campo | A che cosa serve |
|---|---|
| Sonde | I sensori di temperatura di tutti i tuoi termometri. Il compito di ognuna si sceglie a ogni cottura |
| Temperatura impostata | Solo per pellet, elettrici e carbone con ventola. Facoltativa: il termostato del BBQ, se è già in Home Assistant |
| Temperatura esterna | Facoltativa: un sensore o un servizio meteo. Se manca, si usano 15 °C |
| Chi avvisare | Facoltativo. I telefoni con l'app di Home Assistant ricevono anche i pulsanti per rispondere |
| Tolleranza | Di quanto il BBQ può allontanarsi dall'obiettivo prima di un consiglio, da 4 a 20 °C. All'inizio è 8 °C |

Sonde, avvisi e tolleranza si cambiano quando vuoi, anche durante una cottura, con l'ingranaggio dell'integrazione.

## La scheda

In una plancia scegli **Aggiungi scheda** e cerca **BBQ Pilot**. In YAML:

```yaml
type: custom:bbq-pilot-card
```

| Opzione | Significato |
|---|---|
| `title` | Titolo della scheda |
| `entry` | Quale BBQ mostrare, se ne hai più di uno |
| `diary` | `false` nasconde le cotture passate |
| `master_touch` | `true` disegna le prese del Weber Master-Touch: la leva sotto i fori e il disco del coperchio. [Come si legge](docs/it/prese.md#le-prese-del-master-touch) |

## Guide

- [La prima cottura, passo per passo](docs/it/prima-cottura.md)
- [Come regolare le prese d'aria](docs/it/prese.md)
- [Gas, pellet, elettrici e altri BBQ](docs/it/altri-bbq.md)
- [I tagli: temperature, misure e riposo](docs/it/tagli.md)
- [Entità, avvisi e automazioni](docs/it/automazioni.md)
- [Come vengono stimati i tempi della carne](docs/it/tempi.md)
- [Come funzionano i calcoli e quanto sono precisi](docs/it/calcoli.md)
- [Se qualcosa non va](docs/it/problemi.md)

## Sicurezza alimentare

Per ogni taglio la scheda conosce la temperatura al cuore indicata dall'USDA, l'agenzia statunitense, e avvisa se
ne scegli una più bassa. La scelta resta a chi cucina. Controlla sempre pollame e carne macinata con un termometro
affidabile, in più punti.

## Privacy

Tutti i calcoli avvengono in Home Assistant. L'integrazione non invia dati a servizi esterni e non richiede account.

## Note

Progetto indipendente, non collegato a Weber, MEATER, Inkbird o ad altri produttori. Licenza [MIT](LICENSE).
Per chi vuole contribuire: [CONTRIBUTING.md](CONTRIBUTING.md).
