# I tagli: temperature, misure e riposo

[← BBQ Pilot](../../README.md) · [English](../en/cuts.md)

Sono i valori di partenza, tutti modificabili dalla scheda. La prima cottura indicata è quella proposta.

- **Al cuore**: temperatura a cui servire la carne, in °C.
- **BBQ**: temperatura consueta del BBQ per quel taglio. La scheda la propone quando scegli il taglio.
- **Misura**: spessore di un pezzo piatto, oppure diametro × 0,65 di uno rotondo. Cambiala con quella del tuo pezzo.
- **Riposo**: minimo e massimo consigliati.
- **USDA**: temperatura al cuore indicata dall'agenzia statunitense. Sotto questo valore la scheda avvisa.
- **\***: taglio sottile, cuoce troppo in fretta per orari affidabili. Guarda la temperatura.

Per un taglio che non c'è usa **Altro (libero)** e imposta temperatura e misura, oppure salvane uno tuo.

## I tuoi tagli

<img src="../images/it/taglio.png" alt="Salvataggio di un taglio personale dalla scheda" width="320" align="right">

Dalla scheda, anche a cottura avviata:

1. Aggiungi una carne partendo dal taglio più simile.
2. Con **Modifica** cambia temperatura al cuore e misura. In alto regola l'obiettivo del BBQ.
3. Scrivi un nome e premi **Salva**. Forma, riposo e tipo di cottura sono quelli del taglio di partenza.

Lo trovi in cima all'elenco, tra **I miei tagli**, su tutti i BBQ configurati. Se lo riusi e cambi i valori, il pulsante
**Aggiorna** li salva con lo stesso nome. Chiunque usi la scheda può aggiungere un taglio, fino a 100 in tutto; cambiare
quelli già salvati spetta agli amministratori di Home Assistant.

<br clear="right">

Per cambiare tutto il resto, o per crearne uno da zero, vai in **Impostazioni → Dispositivi e servizi → BBQ Pilot**:
**Aggiungi un tuo taglio** ne crea uno, il menu accanto a ognuno permette di modificarlo o eliminarlo. Qui le
temperature sono sempre in °C.

Eliminare un taglio non rovina niente: la cottura in corso continua e il diario conserva quelle passate.

BBQ Pilot confronta i tuoi tagli con le temperature dell'USDA in base alla carne: 74 °C per il pollame, 71 °C per la
selvaggina e la carne macinata, 63 °C per il resto.

## Low & slow o hot & fast

I tagli **hot & fast** sono gli stessi del low & slow, cotti a circa 150 °C invece che a 110–120 °C. Servono meno ore e lo
stallo è più breve, ma il margine di errore è minore. La carne passa meno tempo alle temperature che la rendono
tenera: per questo l'obiettivo al cuore è spesso un paio di gradi più alto. Prima di toglierla prova con uno stecchino: deve
entrare senza resistenza.

Con la presa sopra a 1/4 il BBQ a carbone può non arrivare a 150 °C: se serve la scheda consiglia di aprirla di più.

I valori riassumono le indicazioni di [ThermoWorks](https://blog.thermoworks.com/hot-and-fast-brisket-done-in-half-the-time/),
[Hey Grill Hey](https://heygrillhey.com/hot-fast-brisket/),
[Smoking Meat](https://www.smoking-meat.com/five-hour-smoked-pork-butt) e
[Smoked BBQ Source](https://smokedbbqsource.com/hot-and-fast-smoked-baby-back-ribs), non sempre uguali tra loro. Per
short ribs e spalla d'agnello sono una nostra stima, a partire dal low & slow.

<!-- tables -->

## Low & slow

| Taglio | Al cuore | BBQ | Misura | Riposo | USDA |
|---|---|---|---|---|---|
| Brisket intero (punta di petto) | tenera 95° | 115° | 75 mm | 60–240 min | 63° |
| Brisket flat (parte magra) | tenera 94° | 115° | 55 mm | 45–180 min | 63° |
| Brisket point (parte grassa) | tenera 96° | 115° | 70 mm | 45–180 min | 63° |
| Burnt ends di brisket | tenera 96° | 125° | 40 mm | 10–30 min | 63° |
| Beef ribs giganti (dino ribs) | tenera 95° | 125° | 65 mm | 30–120 min | 63° |
| Costine di manzo (back ribs) | tenera 94° | 120° | 35 mm | 15–45 min | 63° |
| Short ribs (biancostato) | tenera 95° | 125° | 50 mm | 20–60 min | 63° |
| Pulled beef (cappello del prete, reale) | tenera 95°, da affettare 88° | 120° | 65 mm | 30–120 min | 63° |
| Guancia di manzo | tenera 97° | 125° | 50 mm | 20–90 min | 63° |
| Pastrami | tenera 95° | 115° | 60 mm | 45–180 min | 63° |
| Pulled pork (spalla, coppa) | tenera 95°, da affettare 88° | 115° | 85 mm | 45–240 min | 63° |
| Spare ribs (costine di pancia) | tenera 93° | 115° | 32 mm | 10–30 min | 63° |
| Baby back ribs (costine di lonza) | tenera 92° | 120° | 28 mm | 10–30 min | 63° |
| Pancia di maiale intera | tenera 93°, da affettare 85° | 120° | 48 mm | 20–60 min | 63° |
| Burnt ends di pancia | tenera 95° | 125° | 38 mm | 10–30 min | 63° |
| Guanciale fresco (guancia di maiale) | tenera 94° | 120° | 35 mm | 10–45 min | 63° |
| Stinco di maiale | tenera 93° | 130° | 60 mm | 20–60 min | 63° |
| Porchetta | da affettare 80°, tenera 90° | 140° | 80 mm | 20–60 min | 63° |
| Spalla d'agnello (pulled lamb) | tenera 93°, da affettare 85° | 120° | 65 mm | 30–90 min | 63° |
| Stinco d'agnello | tenera 93° | 125° | 45 mm | 15–60 min | 63° |
| Tacchino affumicato | cotta 74° | 135° | 80 mm | 20–45 min | 74° |
| Petto di tacchino affumicato | cotta 74° | 130° | 60 mm | 15–30 min | 74° |
| Pollo affumicato | cotta 74° | 135° | 55 mm | 10–20 min | 74° |
| Salsiccia affumicata | cotta 71° | 115° | 28 mm | 5–10 min | 71° |
| Polpettone affumicato | cotta 71° | 125° | 60 mm | 10–20 min | 71° |

## Hot & fast

| Taglio | Al cuore | BBQ | Misura | Riposo | USDA |
|---|---|---|---|---|---|
| Brisket intero, hot & fast | tenera 97° | 150° | 75 mm | 60–240 min | 63° |
| Brisket flat, hot & fast | tenera 96° | 145° | 55 mm | 45–180 min | 63° |
| Beef ribs giganti, hot & fast | tenera 97° | 150° | 65 mm | 30–120 min | 63° |
| Short ribs (biancostato), hot & fast | tenera 96° | 150° | 50 mm | 20–60 min | 63° |
| Pulled beef (cappello del prete, reale), hot & fast | tenera 97°, da affettare 90° | 150° | 65 mm | 30–120 min | 63° |
| Pulled pork (spalla, coppa), hot & fast | tenera 96°, da affettare 90° | 150° | 85 mm | 45–240 min | 63° |
| Spare ribs (costine di pancia), hot & fast | tenera 94° | 150° | 32 mm | 10–30 min | 63° |
| Baby back ribs (costine di lonza), hot & fast | tenera 93° | 150° | 28 mm | 10–30 min | 63° |
| Burnt ends di pancia, hot & fast | tenera 96° | 150° | 38 mm | 10–30 min | 63° |
| Spalla d'agnello (pulled lamb), hot & fast | tenera 94°, da affettare 87° | 150° | 65 mm | 30–90 min | 63° |

## Arrosti

| Taglio | Al cuore | BBQ | Misura | Riposo | USDA |
|---|---|---|---|---|---|
| Roast beef | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 130° | 65 mm | 15–30 min | 63° |
| Costata intera con osso (prime rib) | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 125° | 85 mm | 20–45 min | 63° |
| Filetto di manzo intero | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 130° | 50 mm | 10–20 min | 63° |
| Picanha intera (codone) | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 130° | 52 mm | 10–20 min | 63° |
| Tri-tip (spinacino) | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 125° | 50 mm | 10–20 min | 63° |
| Tomahawk (reverse searing) | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 120° | 55 mm | 10–15 min | 63° |
| Arrosto di vitello | media 60°, media al sangue 55°, ben cotta 70° | 140° | 60 mm | 15–25 min | 63° |
| Lonza (arista) di maiale | media 63°, media ben cotta 66°, ben cotta 71° | 140° | 58 mm | 10–20 min | 63° |
| Filetto di maiale | media 63°, media ben cotta 66°, ben cotta 71° | 150° | 38 mm | 5–10 min | 63° |
| Coppa di maiale arrosto | media 63°, media ben cotta 66°, ben cotta 71° | 140° | 60 mm | 10–20 min | 63° |
| Cosciotto d'agnello | media al sangue 55°, media 60°, ben cotta 71° | 140° | 70 mm | 15–30 min | 63° |
| Carré d'agnello | media al sangue 55°, media 60°, ben cotta 71° | 160° | 40 mm | 8–15 min | 63° |
| Pollo intero | cotta 74° | 180° | 55 mm | 10–20 min | 74° |
| Pollo alla birra (beer can) | cotta 74° | 180° | 58 mm | 10–20 min | 74° |
| Tacchino intero | cotta 74° | 165° | 80 mm | 20–40 min | 74° |
| Anatra intera | tenera 80°, cotta 74° | 160° | 58 mm | 15–25 min | 74° |
| Faraona | cotta 74° | 170° | 48 mm | 10–15 min | 74° |
| Coniglio | tenera 80°, cotta 74° | 160° | 38 mm | 5–10 min | 71° |
| Arrosto di cervo o capriolo | media al sangue 54°, media 60°, ben cotta 71° | 130° | 55 mm | 10–20 min | 71° |
| Arrosto di cinghiale | cotta 71° | 140° | 60 mm | 10–20 min | 71° |

## Griglia

| Taglio | Al cuore | BBQ | Misura | Riposo | USDA |
|---|---|---|---|---|---|
| Costata, ribeye | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 35 mm | 5–10 min | 63° |
| Controfiletto, entrecôte | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 32 mm | 5–10 min | 63° |
| Filetto di manzo a fette | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 40 mm | 5–10 min | 63° |
| T-bone, porterhouse | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 38 mm | 5–10 min | 63° |
| Bistecca alla fiorentina | al sangue 50°, media al sangue 54° | 220° | 52 mm | 8–12 min | 63° |
| Flank steak (bavetta)\* | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 230° | 22 mm | 5–10 min | 63° |
| Skirt steak (diaframma)\* | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 230° | 16 mm | 3–5 min | 63° |
| Flat iron (cappello del prete a bistecca)\* | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 26 mm | 5–8 min | 63° |
| Lombatello (hanger steak) | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 32 mm | 5–8 min | 63° |
| Hamburger\* | cotta 71° | 220° | 24 mm | 2–4 min | 71° |
| Spiedini di manzo\* | media al sangue 54°, al sangue 50°, media 60°, media ben cotta 65°, ben cotta 71° | 220° | 22 mm | 2–4 min | 63° |
| Nodino di vitello | media 60°, media al sangue 55°, ben cotta 70° | 210° | 32 mm | 5–10 min | 63° |
| Braciola di maiale | media 63°, media ben cotta 66°, ben cotta 71° | 200° | 30 mm | 5–8 min | 63° |
| Capocollo a fette | media 63°, media ben cotta 66°, ben cotta 71° | 200° | 28 mm | 5–8 min | 63° |
| Secreto iberico\* | media 63°, media ben cotta 66°, ben cotta 71° | 220° | 18 mm | 3–5 min | 63° |
| Pancetta fresca a fette\* | cotta 71° | 200° | 14 mm | 2–3 min | 63° |
| Salsiccia\* | cotta 71° | 180° | 24 mm | 2–5 min | 71° |
| Costolette d'agnello\* | media al sangue 55°, media 60°, ben cotta 71° | 220° | 24 mm | 3–5 min | 63° |
| Arrosticini\* | media al sangue 55°, media 60°, ben cotta 71° | 220° | 14 mm | 1–3 min | 63° |
| Petto di pollo | cotta 74° | 190° | 32 mm | 5–8 min | 74° |
| Sovracosce di pollo | tenera 80°, cotta 74° | 190° | 28 mm | 3–6 min | 74° |
| Fusi di pollo | tenera 80°, cotta 74° | 190° | 28 mm | 3–6 min | 74° |
| Alette di pollo\* | tenera 80°, cotta 74° | 200° | 20 mm | 2–4 min | 74° |
| Pollo alla diavola (aperto) | cotta 74° | 190° | 40 mm | 8–15 min | 74° |
| Spiedini di pollo\* | cotta 74° | 200° | 20 mm | 2–4 min | 74° |
| Fesa di tacchino a fette\* | cotta 74° | 200° | 14 mm | 2–3 min | 74° |
| Petto d'anatra | media al sangue 56°, media 62°, cotta 74° | 190° | 28 mm | 5–8 min | 74° |
| Quaglia\* | cotta 74° | 200° | 24 mm | 3–5 min | 74° |
| Bistecca di cervo | media al sangue 54°, media 60°, ben cotta 71° | 220° | 30 mm | 5–8 min | 71° |
| Salmone | media 52°, cotta 63° | 170° | 28 mm | 2–5 min | 63° |
| Tonno | al sangue 45°, media 52°, cotta 63° | 230° | 28 mm | 2–4 min | 63° |
| Pesce spada\* | media 52°, cotta 63° | 210° | 25 mm | 2–4 min | 63° |
| Pesce intero | media 52°, cotta 63° | 190° | 32 mm | 3–5 min | 63° |
