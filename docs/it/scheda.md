# La scheda, zona per zona

[← BBQ Pilot](../../README.md) · [English](../en/card.md)

Sul telefono le zone sono una sotto l'altra, in quest'ordine. Su tablet e computer il BBQ sta a sinistra e le carni a destra.

<img src="../images/it/tablet.png" alt="La scheda su un tablet: BBQ a sinistra, carni a destra" width="720">

## Il BBQ

<img src="../images/it/esempio-sfera-pulled.png" alt="La parte del BBQ: temperatura, obiettivo, consiglio, prese, strategia, carbone e grafico" width="320" align="right">

Dall'alto in basso:

1. **Titolo e durata.** *In cottura da 3 h 31* conta da quando hai premuto **Avvia la cottura**. **Termina** vuole due tocchi.
2. **Temperatura adesso**, grande. Con più sonde sul BBQ è la loro media. Accanto: dove sarà **tra 30 minuti** se non tocchi nulla, e la
   temperatura **fuori**.
3. **Obiettivo del BBQ**, da cambiare con − e +. Vale vicino alla carne, non sul display del BBQ.
4. **Il consiglio.** In arancione se c'è qualcosa da fare, in rosso se è urgente. *Senza interventi* dice dove arriverà lasciandolo
   così; *Così* dove arriverà seguendo il consiglio.
5. **Il pulsante blu**, da premere *dopo* aver fatto quello che è scritto. Segna in un colpo solo tutte le posizioni consigliate.
6. **Prese, manopole o temperatura impostata.** Il bordo arancione indica quale muovere, la freccia da dove a dove. Tocca una presa per
   segnare una posizione diversa.
7. **Strategia** e **Carbone**, solo per i BBQ con le prese.
8. **Il grafico.** Linea continua: quello che è successo. Tratteggiata: la previsione. Verde: obiettivo e tolleranza. I triangolini in
   basso sono le volte in cui hai mosso le prese.

<br clear="right">

Che cosa cambia con il tipo di BBQ:

| Prese d'aria | Manopole del gas | Temperatura impostata | Niente da regolare |
|---|---|---|---|
| <img src="../images/it/esempio-smoker-brisket.png" alt="Smoker con le due prese" width="200"> | <img src="../images/it/esempio-gas-ribs.png" alt="Gas con tre manopole" width="200"> | <img src="../images/it/esempio-pellet-brisket.png" alt="Pellet con la temperatura da impostare" width="200"> | <img src="../images/it/esempio-offset.png" alt="Offset, solo previsione" width="200"> |

## Ogni carne

<img src="../images/it/esempio-pellet-tacchino.png" alt="Il riquadro di una carne" width="320" align="right">

1. **Taglio**, temperatura consigliata per il BBQ e **stato**. **Modifica** apre taglio, cottura, temperatura al cuore e spessore.
2. **Da togliere alle**: l'ora più probabile.
3. **Al cuore**: temperatura adesso / obiettivo, e di quanto sale in un'ora.
4. **Il margine**, per esempio *tra le 12:13 e le 14:12*. Conta più dell'ora singola, soprattutto all'inizio.
5. **A quanti gradi toglierla**, fin dove salirà riposando e da che ora è pronta in tavola.
6. **Il grafico**, con la previsione tratteggiata.
7. **I pulsanti**: compaiono solo quelli che servono in quel momento.

<br clear="right">

| Stato | Significato |
|---|---|
| In attesa | Nessuna lettura dalla sonda |
| Sto stimando | La carne deve scaldarsi di circa 8 °C prima di dare un orario |
| In cottura | Tutto procede |
| In stallo | La temperatura è ferma. È normale, può durare ore |
| Ci siamo quasi | Mancano circa 5 minuti |
| Toglila adesso | È ora |
| A riposo | L'hai tolta. La sonda segue la temperatura massima |
| Pronta | Ha riposato abbastanza |

## I pulsanti della carne

Quelli che cambiano i calcoli vogliono **due tocchi**: dopo il primo cambia la scritta, per esempio *Tocca ancora: avvolta*. Se non
confermi, non succede niente.

| Pulsante | Quando premerlo |
|---|---|
| **Carne messa adesso** | Quando metti la carne, se la sonda era già accesa |
| **L'ho avvolta** / **Tolto l'incarto** | Appena chiuso o aperto il foil o la carta |
| **L'ho tolta** / **Rimessa sul BBQ** | Quando la togli, o se ce la rimetti |
| **Ho spostato la sonda** | La sonda è in un altro punto della stessa carne |
| **Un punto è indietro** | Hai trovato un punto meno cotto e ci hai messo la sonda |
| **Passata in forno** / **Sul BBQ, dal forno** | Quando [finisci in forno](prima-cottura.md#finire-in-forno), o la riporti sul BBQ |
| **Termina questa carne** | Solo per una carne in forno dalla cottura di prima |

Se te ne sei dimenticato premilo appena ti viene in mente: meglio tardi che mai.

## Le sonde

<img src="../images/it/sonde.png" alt="Le sonde con il loro compito e due avvisi" width="408">

Un elenco con tutti i tuoi termometri. Per ogni sonda scegli **BBQ**, **Carne 1**, **Carne 2**… oppure **Non usata**. Puoi cambiare anche a
cottura avviata. Gli avvisi in rosso sono spiegati in [Se qualcosa non va](problemi.md#quando-una-sonda-ha-un-problema).

Gli abbinamenti più comuni:

| Hai | Come assegnarle |
|---|---|
| Una sonda | Alla carne se vuoi gli orari, al BBQ se vuoi i consigli sulla temperatura |
| Due sonde | Una al BBQ, una alla carne |
| Tre sonde | BBQ, Carne 1 e Carne 2; oppure BBQ e due nella stessa carne: conta la più fredda |
| Un termometro per il BBQ e uno per la carne | Come sopra: possono essere di marche diverse |

## Cotture passate

<img src="../images/it/diario.png" alt="Il diario delle cotture" width="560">

Tocca una cottura per riaprire grafici, cronologia, voto e note. Le note sono il posto giusto per peso, legna e cosa cambiare la prossima volta.
**Riprendi l'ultima** serve se l'hai terminata per sbaglio. L'opzione `diary: false` nasconde questa parte.

## Due schede, una per la cucina

Puoi mettere la scheda in più plance: mostrano tutte la stessa cottura. Per esempio, sul tablet in cucina senza il diario:

```yaml
type: custom:bbq-pilot-card
title: In cottura
diary: false
```

Con più BBQ, usa una scheda per ognuno e scegli quale mostrare nell'editor, alla voce **BBQ**.
