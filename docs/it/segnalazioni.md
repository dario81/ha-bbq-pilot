# Segnalare un problema o una miglioria

[← BBQ Pilot](../../README.md) · [English](../en/reports.md)

Le segnalazioni si fanno [su GitHub](https://github.com/dario81/ha-bbq-pilot/issues/new/choose), in italiano o in inglese. Serve un
account gratuito. Una buona segnalazione permette di **rigiocare la tua cottura** con i calcoli veri, trovare dove hanno sbagliato e
controllare che la correzione funzioni.

| Che cosa è successo | Modulo | Diagnostica |
|---|---|---|
| Errore, scheda vuota, avvisi che non arrivano, sonda non letta | **Qualcosa non funziona** | Sì, se riesci a scaricarla |
| Consigli o orari sbagliati, oppure una cottura riuscita | **Una cottura da analizzare** | **Indispensabile** |
| Un'idea, un taglio, un tipo di BBQ, un testo poco chiaro | **Una miglioria** | No |

Prima guarda [Se qualcosa non va](problemi.md) e [cerca tra le segnalazioni](https://github.com/dario81/ha-bbq-pilot/issues?q=is%3Aissue):
se c'è già la tua, aggiungi un commento con il tuo caso.

## In breve

1. [Scarica la diagnostica](#scaricare-la-diagnostica), **prima di terminare un'altra cottura**.
2. Fai uno screenshot della scheda, se il problema si vede.
3. Apri il modulo giusto e racconta che cosa è successo, con il **tempo dall'inizio della cottura**.
4. Guarda il file e le immagini, poi invia.

## Scaricare la diagnostica

<img src="../images/it/diagnostica.png" alt="Il menu del BBQ con la voce Scarica la diagnostica" width="240" align="right">

1. Apri **Impostazioni → Dispositivi e servizi → BBQ Pilot**.
2. Accanto al nome del tuo BBQ tocca i tre puntini. Non quelli in alto a destra nella pagina, né quelli di una carne.
3. Scegli **Scarica la diagnostica**. Viene salvato un file `.json`.
4. Trascinalo nel modulo. Se GitHub non lo accetta, comprimilo in `.zip`.

Il file contiene tutte le letture della **cottura in corso**, di quella che prosegue in forno e dell'**ultima terminata**. Se ne
termini un'altra, la precedente non c'è più: scaricalo subito, anche se la segnalazione la scrivi dopo.

Se il problema capita durante la cottura puoi scaricarlo subito, senza interromperla, e di nuovo alla fine.

<br clear="right">

### Che cosa c'è dentro

| C'è | Non c'è |
|---|---|
| Tipo di BBQ, tolleranza, quanto scalda | Nome del BBQ |
| Temperature di ogni lettura, con i secondi dall'inizio | Date e orari |
| Prese, manopole, obiettivi, strategia, carne avvolta, tolta o in forno | Nomi delle sonde: diventano `probe_1`, `probe_2` |
| Tagli scelti e misure | Nomi dei tuoi tagli: diventano `own_cut_1` |
| Temperatura esterna e voti delle ultime 5 cotture | Le tue note |

Home Assistant aggiunge di suo, in ogni file di diagnostica, la sua versione, il tipo di installazione, il **fuso orario** e l'**elenco
delle integrazioni personalizzate** che hai installato, con le versioni. È un file di testo: aprilo e, se qualcosa non vuoi pubblicarlo,
cancella quella parte sotto `custom_components`. Non toccare ciò che sta sotto `data`.

### Che cosa non pubblicare

- Ciò che restituisce l'azione `bbq_pilot.get_diary`: lì nomi e date ci sono.
- Il registro completo di Home Assistant, i backup, la cartella `.storage`.
- Screenshot con il tuo nome, indirizzi, posizione o altre schede della casa. Ritagliali.
- Password, chiavi e indirizzi web del tuo Home Assistant.

Le segnalazioni sono pubbliche, e una copia può restare anche dopo averle cancellate.

## Segnalare un malfunzionamento

Racconta i passi in modo che un'altra persona possa rifarli. Aggiungi:

- **versioni** di BBQ Pilot e di Home Assistant. La prima è in cima alla pagina dell'integrazione;
- **termometro** e con quale integrazione arriva in Home Assistant;
- se è la scheda a non funzionare: telefono, tablet o computer, browser o app, tema chiaro o scuro;
- gli **errori**: in **Impostazioni → Sistema → Registri** cerca `bbq_pilot` e copia solo quelle voci.

**Un esempio utile**

> **Che cosa ho fatto:** 1. Avviata una cottura con due carni. 2. Dopo 2 ore ho tolto la Carne 2 e premuto «L'ho tolta».
> 3. Ho assegnato la sua sonda alla Carne 1.
>
> **Che cosa mi aspettavo:** che la Carne 1 usasse la più fredda delle due sonde.
>
> **Che cosa è successo:** per 10 minuti è rimasta sulla prima sonda, a 71°, mentre la seconda segnava 64°. Poi si è corretta da sola.
>
> BBQ Pilot 0.9.1, Home Assistant 2026.12.4, sonde Bluetooth. Diagnostica e screenshot allegati.

**Uno che non aiuta**

> Le sonde non funzionano, ho provato di tutto.

## Mandare una cottura

Vale per consigli sbagliati, orari sbagliati e anche per le cotture **riuscite**: servono a capire che cosa non va toccato. Per gas,
pellet, elettrici, ventola, kamado e affumicatori ogni cottura vera è preziosa, perché finora sono stati solo simulati.

La diagnostica dice che cosa hanno letto le sonde e che cosa hai segnato. Tu aggiungi **quello che non può sapere**:

- peso e spessore **misurato** della carne;
- combustibile, quantità e disposizione, per esempio «snake 2+1, 12 bricchetti accesi»;
- le prese mosse e segnate più tardi, il carbone o la legna aggiunti, il coperchio aperto a lungo;
- vento, pioggia, sole diretto sul BBQ;
- le letture di un altro termometro, se le hai;
- com'era la carne: tenera, dura, asciutta, cruda in un punto.

Scrivi i momenti con il **tempo dall'inizio**, perché il file non ha orari. La scheda lo mostra sotto il titolo: *In cottura da 3 h 10*.
A cottura finita, sottrai l'ora di inizio che trovi nel diario.

**Un esempio utile**

> Master-Touch 57 cm, pulled pork 3,5 kg, spesso 9 cm. Snake 2+1, 12 bricchetti accesi, vaschetta d'acqua. 6° fuori, vento leggero.
>
> - 1:45 coperchio aperto 5 minuti per la legna
> - 2:10 mi dice di aprire, ma io vedo la temperatura stabile. Ho aperto lo stesso ed è salita a 125°
> - 2:50 mi accorgo che la leva era più aperta di come l'avevo segnata, e correggo
> - 10:10 tolta a 95°, morbida quasi ovunque
>
> Secondo me il consiglio a 2:10 era sbagliato. Gli orari invece sono stati buoni dalla quinta ora in poi.

## Proporre una miglioria

Parti dalla **situazione**, non dalla soluzione: spesso la stessa esigenza si risolve in un modo più semplice. Una sola idea per
segnalazione.

**Un esempio utile**

> **La situazione:** cucino con tre o quattro carni insieme. Quando arriva «Ci siamo quasi» devo aprire la scheda per capire quale mettere
> a riposare per prima.
>
> **La proposta:** un elenco in ordine di orario, sopra le carni: «12:40 salsicce, 13:10 pollo, 15:30 costine».
>
> **Come faccio adesso:** lo scrivo su un foglio.

**Per un taglio nuovo** indica: nome, animale, temperatura al cuore, temperatura del BBQ, spessore tipico, riposo e da dove vengono i
numeri. Intanto puoi [salvarlo come tuo taglio](tagli.md#i-tuoi-tagli).

**Per un nuovo tipo di BBQ** indica: come si regola, le posizioni possibili e le temperature che raggiunge in ognuna. Due o tre misure
fatte aspettando mezz'ora per posizione valgono più di una scheda tecnica.

## Che cosa succede dopo

1. La cottura viene rigiocata con [uno strumento](../../CONTRIBUTING.md#reading-a-report) che calcola di quanto hanno sbagliato previsioni
   e orari. Lo strumento usa solo numeri e parole che conosce.
2. Se manca qualcosa trovi una domanda sotto la segnalazione: attiva le notifiche di GitHub.
3. Quando la correzione è pronta, la segnalazione viene chiusa indicando la versione che la contiene.

Le segnalazioni possono essere analizzate con l'aiuto di un'intelligenza artificiale. Un testo scritto da altri non viene mai eseguito come un
comando, e ogni modifica passa dalle prove automatiche.

Hai trovato un **problema di sicurezza**? Non descriverlo in una segnalazione pubblica. Scrivi solo che ne hai trovato uno, senza dettagli, e
verrai contattato lì per concordare come mandarli.
