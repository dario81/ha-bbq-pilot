# Come funzionano i calcoli

[← BBQ Pilot](../../README.md) · [English](../en/calculations.md)

## La temperatura del BBQ

L'aria alimenta il fuoco, il fuoco segue l'aria lentamente e la temperatura segue il fuoco. BBQ Pilot stima a ogni
minuto quattro cose che non si possono misurare direttamente:

- la temperatura senza le oscillazioni della sonda;
- quanto è forte il fuoco;
- quanto scalda il tuo BBQ a prese aperte;
- quello che le prese non spiegano, come il vento o il carbone che si consuma.

Con questi dati calcola l'ora successiva per ogni posizione possibile delle prese e sceglie quella che resta più
vicina all'obiettivo. Muove solo la presa prevista dalla strategia scelta, finché basta, e non consiglia di tornare subito
indietro. Quanto vale ogni posizione è spiegato in [Come regolare le prese d'aria](prese.md). Dopo una mossa aspetta 15 minuti, a meno che la temperatura stia scappando.

**La temperatura esterna** conta perché il fuoco scalda a partire da quella: con lo stesso carbone e le stesse prese,
in inverno il BBQ arriva più in basso.

**Il coperchio aperto** si riconosce da un calo improvviso. Finché dura, quelle letture non cambiano le stime.

## La carne

Il pezzo è diviso in otto strati, dalla superficie al cuore. Il calore entra dall'esterno e una parte serve ad
asciugare la superficie: è ciò che causa lo stallo. All'inizio il calcolo parte dai valori tipici del taglio e della
misura che hai inserito, poi li corregge confrontandosi con le letture della sonda. I tempi di riferimento e le loro fonti
sono in [Come vengono stimati i tempi della carne](tempi.md).

Alla fine calcola anche il riposo: quanto salirà ancora il cuore lontano dal fuoco, e quindi a quale temperatura
togliere la carne. L'anticipo è al massimo di 8 °C, 3 °C per il pollame. È zero per le cotture low & slow e hot & fast, la carne
macinata, le cosce e il pesce, che devono arrivare alla temperatura sul BBQ.

La velocità di salita è la pendenza della retta che passa per le letture degli ultimi 20 minuti. Con i termometri a gradi interi
i minuti sono 40, e sopra i 60 °C all'ora ne bastano 5. «Accelera» e «rallenta» confrontano la velocità con quella dello stesso
tempo prima: la differenza deve essere di almeno 1,5 °C all'ora e di un quarto. Se dici che hai messo la carne o
spostato la sonda, le letture di prima e dei 4 minuti dopo non contano.

Quando la passi in forno, la temperatura intorno alla carne diventa quella del forno. Se dici che un punto è indietro, le letture
di prima vengono riportate in proporzione a quel punto. Nei primi 20-30 minuti gli orari possono sbagliare parecchio: guarda il margine.

## Le sonde

- Un cuore non può cambiare di molti gradi in mezzo minuto, e nemmeno un BBQ chiuso. Una lettura che lo fa viene
  tenuta da parte: conta solo se la confermano le successive, 2 per il BBQ e 3 per la carne.
- Chi continua a saltare viene segnalato, per esempio dopo due salti in un'ora che tornano indietro. Se c'è un'altra
  sonda con lo stesso compito, da quel momento conta solo quella.
- Con più sonde sul BBQ vale la media. Se una si perde, resta in conto la differenza abituale dalle altre: la
  temperatura non fa un gradino finto.
- Salti di pochi gradi non si distinguono dalle normali variazioni e non vengono segnalati.

## Quanto sono precisi

I risultati della tabella vengono **solo da cotture simulate**, con vento, coperchio aperto, carbone che cala e sonde
imprecise. Le cotture vere possono andare peggio.

| Che cosa | Risultato nelle simulazioni |
|---|---|
| Tempo entro 10 °C dall'obiettivo, seguendo i consigli e aprendo due volte il coperchio | circa 90% nella cottura tipica, 77% nella peggiore |
| Mosse delle prese in 8 ore | 4 o 5 nella cottura tipica, 14 al massimo |
| Previsione del BBQ a 30 minuti, senza toccare nulla | errore tipico tra 1,1 e 1,4 °C |
| Ora in cui togliere i tagli low & slow | errore tipico 16% della durata totale a un decimo della cottura, 15% a metà, 3% a tre quarti |
| Ora in cui togliere arrosti e tagli alla griglia | errore tipico 5 o 6% a metà, 3 o 4% a tre quarti |
| Quante volte la fine vera cade nel margine | 80% o più, tranne per gli arrosti a un quarto della cottura: 67% |

I numeri della carne vengono da 120 cotture con misura, umidità, posizione della sonda e coperchio aperto casuali. Se la carne
ha meno acqua del solito, l'errore a metà delle cotture low & slow sale al 22% e la fine cade nel margine il 75% delle volte.

Le quattro strategie danno risultati quasi uguali nelle simulazioni: quale sia la migliore sul tuo BBQ lo dice solo il
diario.

**Una cottura vera.** Finora ce n'è una sola: un pulled pork su un Master-Touch da 57 cm, con lo snake e senza foil, tolto dopo 9 ore e mezza.
Rigiocata con i calcoli di oggi, che in parte sono stati corretti proprio grazie a quella:

| Che cosa | Risultato |
|---|---|
| Previsione del BBQ a 30 minuti, senza toccare nulla | errore tipico 3 °C |
| Ora in cui togliere la carne | in anticipo di 1 h 50 a un quarto della cottura, di 50 minuti a metà, di 10 minuti a tre quarti |
| La fine vera cadeva nel margine | sì, in tutti e tre i momenti |

Limiti noti:

- nelle cotture lunghe gli orari sono poco affidabili finché lo stallo non è passato: guarda il margine;
- l'avviso del carbone può arrivare tardi o quando non serve;
- per i tagli sottili gli orari sono solo indicativi. Per le costine, nelle simulazioni, erano troppo tardi anche di due ore o più;
- senza una sonda sul BBQ, la sua temperatura viene stimata dalla carne e i tempi sono meno precisi.
