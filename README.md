<img src="custom_components/bbq_pilot/brand/icon@2x.png" alt="" width="96" align="right">

# BBQ Pilot

[English](README.en.md)

Integrazione per Home Assistant per chi cucina sul BBQ: a carbone, a gas, a pellet o elettrico. Dice come tenere
stabile la temperatura, quando togliere la carne e quanto farla riposare. Funziona con qualsiasi termometro già
presente in Home Assistant.

> **Versione beta.** I calcoli sono stati verificati con cotture simulate e con una sola cottura vera, un pulled pork su un Weber
> Master-Touch. Usala insieme al termometro e all'esperienza, non al loro posto. Le tue cotture aiutano a migliorarla:
> [ecco come mandarle](docs/it/segnalazioni.md).

![La scheda su un tablet, durante una cottura simulata](docs/images/it/tablet.png)

*Le immagini di cotture in corso vengono da cotture simulate.*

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

**Limiti conosciuti della beta**

- Orari delle costine e dei tagli sottili: possono essere troppo tardi, anche di ore. Fidati della prova di piegatura.
- Mentre un BBQ a pellet si scalda può comparire «Coperchio aperto» anche se è chiuso.
- Con il gas, una fiamma spenta all'inizio viene scambiata per un coperchio aperto: se la temperatura crolla, controllala subito.
- Con offset e forni a legna arrivano molti avvisi: alza la tolleranza a 20 °C.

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
| ![I tipi di BBQ tra cui scegliere](docs/images/it/tipi.png) | ![Sonde, temperatura esterna, avvisi e tolleranza](docs/images/it/termometri.png) |

| Campo | A che cosa serve |
|---|---|
| Tipo | Come si regola il BBQ: da questo dipendono i consigli. Per cambiarlo si aggiunge di nuovo l'integrazione |
| Sonde | I sensori di temperatura di tutti i tuoi termometri. Il compito di ognuna si sceglie a ogni cottura |
| Temperatura impostata | Solo per pellet, elettrici e carbone con ventola. Facoltativa: il termostato del BBQ, se è già in Home Assistant |
| Temperatura esterna | Facoltativa: un sensore o un servizio meteo. Se manca, si usano 15 °C |
| Chi avvisare | Facoltativo. I telefoni con l'app di Home Assistant ricevono anche i pulsanti per rispondere |
| Tolleranza | Di quanto il BBQ può allontanarsi dall'obiettivo prima di un consiglio, da 4 a 20 °C. All'inizio è 8 °C |

Sonde, avvisi e tolleranza si cambiano quando vuoi, anche durante una cottura, con l'ingranaggio dell'integrazione.

## La scheda

Come si legge e a che cosa serve ogni pulsante: [La scheda, zona per zona](docs/it/scheda.md).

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

**Per cominciare**

- [La prima cottura, passo per passo](docs/it/prima-cottura.md)
- [La scheda, zona per zona](docs/it/scheda.md)

**Esempi, dall'inizio alla fine**

| Il tuo BBQ | Esempi |
|---|---|
| A sfera, Weber Master-Touch | [Pulled pork a snake, spare ribs, pollo, tomahawk](docs/it/esempi-carbone.md#bbq-a-sfera-e-weber-master-touch) |
| Affumicatore verticale | [Brisket, short ribs e salsicce insieme](docs/it/esempi-carbone.md#affumicatore-verticale-smoker) |
| Kamado | [Pulled pork di notte, roast beef](docs/it/esempi-carbone.md#kamado) |
| Gas | [Baby back ribs, pollo, picanha con la fiamma che si spegne](docs/it/esempi-altri-bbq.md#gas) |
| Pellet | [Brisket hot & fast, tacchino](docs/it/esempi-altri-bbq.md#pellet) |
| Elettrico | [Salsicce, pollo affumicato](docs/it/esempi-altri-bbq.md#elettrico) |
| Carbone con ventola | [Pulled pork, cosciotto d'agnello](docs/it/esempi-altri-bbq.md#carbone-con-ventola-automatica) |
| Offset, forno a legna e altri | [Costine di manzo, arista](docs/it/esempi-altri-bbq.md#altri-bbq) |

**Per approfondire**

- [Come regolare le prese d'aria](docs/it/prese.md)
- [Gas, pellet, elettrici e altri BBQ](docs/it/altri-bbq.md)
- [I tagli: temperature, misure e riposo](docs/it/tagli.md)
- [Entità, avvisi e automazioni](docs/it/automazioni.md)
- [Come vengono stimati i tempi della carne](docs/it/tempi.md)
- [Come funzionano i calcoli e quanto sono precisi](docs/it/calcoli.md)

**Se qualcosa non va, o si può fare meglio**

- [Problemi comuni](docs/it/problemi.md)
- [Segnalare un problema, mandare una cottura, proporre una miglioria](docs/it/segnalazioni.md)

## Sicurezza alimentare

Per ogni taglio la scheda conosce la temperatura al cuore indicata dall'USDA, l'agenzia statunitense, e avvisa se
ne scegli una più bassa. La scelta resta a chi cucina. Controlla sempre pollame e carne macinata con un termometro
affidabile, in più punti.

## Privacy

Tutti i calcoli avvengono in Home Assistant. L'integrazione non invia dati a servizi esterni e non richiede account.

## Note

Progetto indipendente, non collegato a Weber, MEATER, Inkbird o ad altri produttori. Licenza [MIT](LICENSE).
Per chi vuole contribuire: [CONTRIBUTING.md](CONTRIBUTING.md).
