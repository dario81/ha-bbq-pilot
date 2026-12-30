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
asciugare la superficie: è ciò che causa lo stallo. All'inizio il calcolo parte dai valori tipici della misura che
hai inserito, poi li corregge confrontandosi con le letture della sonda.

Alla fine calcola anche il riposo: quanto salirà ancora il cuore lontano dal fuoco, e quindi a quale temperatura
togliere la carne. L'anticipo è al massimo di 8 °C, 3 °C per il pollame. È zero per le cotture low & slow e hot & fast, la carne
macinata, le cosce e il pesce, che devono arrivare alla temperatura sul BBQ.

## Le sonde

- Un cuore non può cambiare di molti gradi in mezzo minuto, e nemmeno un BBQ chiuso. Una lettura che lo fa viene
  tenuta da parte: conta solo se la confermano le successive, 2 per il BBQ e 3 per la carne.
- Chi continua a saltare viene segnalato, per esempio dopo due salti in un'ora che tornano indietro. Se c'è un'altra
  sonda con lo stesso compito, da quel momento conta solo quella.
- Con più sonde sul BBQ vale la media. Se una si perde, resta in conto la differenza abituale dalle altre: la
  temperatura non fa un gradino finto.
- Salti di pochi gradi non si distinguono dalle normali variazioni e non vengono segnalati.

## Quanto sono precisi

Questi risultati vengono **solo da cotture simulate**, con vento, coperchio aperto, carbone che cala e sonde
imprecise. Le cotture vere possono andare peggio.

| Che cosa | Risultato nelle simulazioni |
|---|---|
| Tempo entro 10 °C dall'obiettivo, seguendo i consigli e aprendo due volte il coperchio | circa 90% nella cottura tipica, 77% nella peggiore |
| Mosse delle prese in 8 ore | 4 o 5 nella cottura tipica, 14 al massimo |
| Previsione del BBQ a 30 minuti, senza toccare nulla | errore tipico tra 1,1 e 1,4 °C |
| Ora in cui togliere la carne, da metà cottura | errore dal 2 al 12% della durata totale |

Le quattro strategie danno risultati quasi uguali nelle simulazioni: quale sia la migliore sul tuo BBQ lo dice solo il
diario.

Limiti noti:

- con le costine gli orari sono poco affidabili fino a circa due terzi della cottura;
- l'avviso del carbone può arrivare tardi o quando non serve;
- per i tagli sottili gli orari sono solo indicativi;
- senza una sonda sul BBQ, la sua temperatura viene stimata dalla carne e i tempi sono meno precisi.
