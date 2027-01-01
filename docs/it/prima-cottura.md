# La prima cottura, passo per passo

[← BBQ Pilot](../../README.md) · [English](../en/first-cook.md)

Questa guida vale per tutti i BBQ. Per vedere una cottura intera sul tuo tipo, leggi gli esempi [a carbone](esempi-carbone.md) o
[per gas, pellet, elettrici e altri](esempi-altri-bbq.md). Che cosa indica ogni parte della scheda è in
[La scheda, zona per zona](scheda.md).

## Qualche giorno prima

Prova il collegamento delle sonde: accendi il termometro, mettilo dove starà durante la cottura, chiudi il
coperchio e aspetta 10 minuti. Le temperature devono continuare ad aggiornarsi in Home Assistant. Molti termometri
Bluetooth accettano un solo collegamento alla volta: tieni chiusa l'app del produttore.

## Prima di accendere

<img src="../images/it/carne.png" alt="Scelta del taglio, della cottura e dello spessore" width="320" align="right">

1. Metti una sonda sulla griglia, vicino alla carne ma senza toccarla e non sopra le braci.
2. Nella scheda, alla voce **Sonde**, scegli cosa misura ognuna. Puoi metterne più di una sul BBQ: vale la media. Più
   sonde nella stessa carne: decide la più fredda.
3. Premi **Aggiungi una carne**, poi scegli taglio e cottura. La temperatura al cuore si può ritoccare,
   e i valori si possono [salvare come tuo taglio](tagli.md#i-tuoi-tagli).
4. Misura lo spessore. Per un pezzo piatto è lo spessore nel punto più alto; per uno rotondo è il diametro moltiplicato
   per 0,65. Un cilindro di 13 cm, per esempio, vale circa 85 mm.
5. Sotto il nome del taglio trovi la temperatura consigliata per il BBQ: premi **Imposta** per usarla come obiettivo.

<br clear="right">

## Avvio

1. Accendi il carbone e sistema le prese.
2. Indica nella scheda la posizione vera delle due prese: i consigli partono da lì. Se non sai da dove cominciare, leggi
   [come regolare le prese d'aria](prese.md). Scegli anche la strategia: potrai cambiarla durante la cottura.
   In **Carbone** indica se è tutto insieme o a [snake](prese.md#carbone-a-snake).
3. Premi **Avvia la cottura**, poi metti la carne con la sonda al centro della parte più spessa, lontano dall'osso e dal grasso.
   Se la sonda era già accesa e assegnata, premi due volte **Carne messa adesso**: le letture di prima non contano.

Se il BBQ è ancora freddo, i consigli arrivano dopo una decina di minuti di letture.

## Durante la cottura

<img src="../images/it/telefono-bbq.png" alt="Consiglio di chiudere un po' la presa sopra" width="320" align="right">

La linea tratteggiata è la previsione, la fascia verde è la tolleranza. Quando la temperatura sta per uscirne arriva
un consiglio. Muovi la presa indicata e premi **Fatto, le ho mosse**. Se le metti in un'altra posizione, scegli quella: conta
solo che la scheda sappia come stanno davvero.

| Consiglio | Che cosa fare |
|---|---|
| Va bene così | Niente |
| Apri le prese, Chiudi le prese | Portale alle posizioni indicate |
| Imposta le prese | Porta entrambe dove indicato: servono così per la strategia scelta |
| Aspetta | Hai appena mosso le prese o chiuso il coperchio: servono circa 15 minuti per vedere l'effetto |
| Coperchio aperto | Chiudilo: i consigli riprendono da soli |
| Si sta scaldando | Niente, sta già salendo |
| Aggiungi carbone | L'aria non basta più: aggiungi carbone acceso |
| Troppo caldo, aspetta | Le prese non bastano: lascia chiuso il coperchio e aspetta che scenda |

<br clear="right">

Gli orari della carne compaiono quando il cuore è salito di circa 8 °C. All'inizio il margine è largo, poi si
restringe.

**La velocità.** Sotto la temperatura al cuore leggi di quanti gradi sale in un'ora, per esempio «+7,1°/ora, accelera».
Vicino a zero la carne è in stallo; quando il numero risale lo stallo sta finendo. Compare dopo circa un quarto d'ora di
letture, mezz'ora con i termometri che segnano solo gradi interi.

**Lo stallo.** Tra 55 e 85 °C il cuore dei pezzi grandi può fermarsi per ore, perché la superficie si asciuga e si
raffredda. È normale. Dai 68 °C, per i tagli adatti, arriva l'avviso di controllare il bark, la crosta:
se è scuro e sodo, e con l'unghia non si stacca, puoi avvolgere la carne. Se è molle o bagnato aspetta. Quando avvolgi premi
**L'ho avvolta**, così i tempi vengono ricalcolati. **L'ho avvolta** e **L'ho tolta** vogliono due tocchi: il secondo conferma.

**Se sposti la sonda** nella stessa carne premi due volte **Ho spostato la sonda**. Le letture di prima restano valide per il
punto in cui era, e il salto non viene preso per un guasto.

## Togliere e far riposare

| È ora di togliere | Il riposo |
|---|---|
| <img src="../images/it/telefono-togli.png" alt="Avviso di togliere la carne" width="320"> | <img src="../images/it/telefono-riposo.png" alt="Riposo della carne, tema scuro" width="320"> |

Per arrosti e bistecche l'avviso arriva prima della temperatura scelta, perché il cuore continua a salire durante il
riposo. Premi **L'ho tolta** e lascia la sonda dentro: vedrai la temperatura più alta raggiunta e l'ora in cui
servire. Se rimane sotto l'obiettivo, puoi premere **Rimessa sul BBQ**.

**Provala in più punti.** La sonda conosce solo il punto in cui è infilata. Se ne trovi uno meno cotto, sposta lì la sonda e
premi due volte **Un punto è indietro**: la carne torna in cottura e dopo circa 5 minuti hai i nuovi orari.

## Finire in forno

<img src="../images/it/forno.png" alt="Passaggio in forno: gradi e carne avvolta o scoperta" width="320" align="right">

Puoi affumicare nel BBQ e finire in forno, di solito con la carne avvolta. Lascia la sonda dentro, poi:

1. Premi **Passata in forno** e imposta i gradi del forno.
2. Scegli **Avvolta o coperta**, oppure **Scoperta**.

Da quel momento orari e avvisi usano i gradi del forno. Se li cambi, aggiornali nella scheda. Se sul BBQ non resta altra
carne, consigli e avvisi sul fuoco si fermano e puoi spegnerlo. **Sul BBQ, dal forno** serve se la rimetti sul fuoco. Non premere
**Termina** finché la carne è in forno, a meno che tu non abbia già iniziato un'altra cottura: chiuderebbe anche i suoi orari e i suoi
avvisi.

Il calcolo si fida dei gradi che scrivi: molti forni sbagliano di 10 °C o più.

### Cuocere altro sul BBQ nel frattempo

Quando sul BBQ non resta niente, premi due volte **Nuova cottura sul BBQ**. Parte una cottura nuova, con il suo orario, i suoi
grafici e i suoi consigli: scegli obiettivo, carni e sonde come al solito. La carne in forno passa sotto **Dalla cottura di prima** e
prosegue per conto suo, con la sua sonda, i suoi orari e i suoi avvisi.

| 1. Niente sul BBQ | 2. La cottura nuova | 3. Le due carni insieme |
|---|---|---|
| <img src="../images/it/niente-sul-bbq.png" alt="Niente sul BBQ, con il pulsante Nuova cottura" width="240"> | <img src="../images/it/nuova-cottura.png" alt="La nuova cottura, con obiettivo 180 gradi" width="240"> | <img src="../images/it/due-cotture.png" alt="Il pollo sul BBQ e il pulled pork in forno" width="240"> |

*Esempio, da una cottura simulata:* alle 12:40 il pulled pork, a 68°, passa avvolto in forno a 130°. Alle 12:50 inizia una nuova cottura con
obiettivo 180° e strategia Weber, e le prese si aprono. Alle 13:36 entra un pollo. Il pulled pork è pronto alle 14:53, il pollo alle 15:05.

- **Termina** chiude solo la cottura sul BBQ. La carne di prima si chiude con **Termina questa carne**, due tocchi.
- Nel diario trovi due cotture. Quella della carne finita in forno comprende anche la parte sul BBQ. Se in forno c'erano più
  carni della stessa cottura, restano insieme in una sola voce, scritta quando termini l'ultima.
- La carne in forno tiene occupato il suo posto. Se i posti sono finiti, termina una carne per liberarne uno.
- Se la rimetti sul BBQ mentre c'è un'altra cottura, lasciala segnata in forno e imposta il forno ai gradi del BBQ. Se invece il BBQ
  è libero, usa **Sul BBQ, dal forno**: riprende la sua cottura di prima.
- **Riprendi l'ultima** funziona anche per la carne in forno terminata per sbaglio, se il suo posto è ancora libero.

## Alla fine

Premi due volte **Termina**: la seconda è la conferma. La cottura finisce nel diario con durata, temperatura media,
tempo passato nella fascia e numero di mosse. Se l'hai terminata per sbaglio, usa **Riprendi l'ultima**.

Tocca una cottura del diario per riaprirla. Trovi i grafici del BBQ e di ogni carne, anche con la velocità di salita, con obiettivo e fascia di allora, e
l'elenco di quello che è successo: prese mosse, coperchio aperto, carne avvolta e tolta. Puoi darle un voto, scrivere
le note ed eliminarla. I grafici ci sono per le ultime 40 cotture.

<img src="../images/it/diario.png" alt="Il diario delle cotture" width="560">

<img src="../images/it/passata.png" alt="Grafici di una cottura passata: BBQ, carne finita in forno e velocità di salita" width="320">

Dopo una cottura di almeno un'ora BBQ Pilot ricorda quanto scalda il tuo BBQ e parte da lì la volta dopo.

Qualcosa non ha funzionato, o i consigli erano sbagliati? [Manda la cottura](segnalazioni.md#mandare-una-cottura) prima di terminarne
un'altra.
