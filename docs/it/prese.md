# Come regolare le prese d'aria

[← BBQ Pilot](../../README.md) · [English](../en/vents.md)

L'aria entra da sotto, alimenta il carbone ed esce da sopra. Deve passare da entrambe le prese, quindi comanda la più
chiusa: con quella sopra a un quarto, per esempio, aprire quella sotto oltre la metà non cambia quasi nulla.

## Le strategie

Si scelgono nella scheda, sotto le due prese.

| Strategia | Presa che si regola | L'altra presa | Quando sceglierla |
|---|---|---|---|
| **Presa sotto, con sopra a 1/4** (scelta iniziale) | Sotto, di pochissimo | Sopra ferma a 1/4 | Low & slow, se hai la mano per i piccoli ritocchi |
| **Presa sotto, con sopra aperta** | Sotto, di pochissimo | Sopra tutta aperta | Se vuoi che il fumo esca liberamente. È la più usata da chi scrive nei forum |
| **Weber: presa sopra, con sotto aperta** | Sopra, tra 1/4 e 1/8 nel low & slow | Sotto tutta aperta | Se la leva sotto è dura o imprecisa. La consiglia [Weber](https://amer.weber.com/en-us/blogs/burning-questions/how-to-control-the-temperature-of-your-charcoal-grill) |
| **Tutte e due** | Quella che serve di più | Dove la metti tu | Se non vuoi vincoli |

La presa ferma si muove solo quando l'altra non basta, per esempio per arrivare a 200 °C. In quel caso la scheda avvisa.

### Cambiare strategia durante la cottura

<img src="../images/it/strategia.png" alt="Passaggio alla strategia Weber a cottura avviata" width="320" align="right">

Scegli la nuova strategia nella scheda. BBQ Pilot calcola dove mettere **entrambe** le prese per restare vicino
all'obiettivo e te lo dice con **Imposta le prese**. Muovile una subito dopo l'altra e premi **Fatto, le ho mosse**.
Nelle cotture simulate il passaggio sposta la temperatura di pochi gradi.

Se il BBQ si sta ancora scaldando, il consiglio arriva quando si avvicina all'obiettivo: prima serve tutta l'aria.

A fine cottura il diario mostra, per ogni strategia usata almeno 10 minuti, durata, tempo nella fascia e mosse. Per un
confronto onesto usa la stessa strategia per tutta la cottura e ripeti la prova: vento e carbone contano molto.

Nelle automazioni si usa `select.bbq_strategia_delle_prese`, con i valori `bottom`, `bottom_open`, `weber` e `both`.

<br clear="right">

### Se la posizione segnata era sbagliata

Tocca la presa, scegli **Era già così** e poi la posizione vera. BBQ Pilot la corregge senza contarla come un movimento:
altrimenti si aspetterebbe un cambio di temperatura che non arriva.

### Carbone a snake

Nello snake i bricchetti sono in fila e bruciano poco alla volta, per molte ore. Scegli **Snake, in fila** alla voce
**Carbone**: i piccoli cali lenti non vengono presi per carbone che finisce. Se il BBQ si raffredda, prima ti viene
consigliato di aprire le prese; l'avviso del carbone arriva solo se sono già quasi tutte aperte e non basta.

### Che cosa dicono le guide

Le guide Weber non sono tutte uguali: per il
[Master-Touch Plus](https://anz.weber.com/blogs/grill-skills/master-touch-plus-low-and-slow-cooking) si porta la leva
sotto sulla posizione per affumicare e poi si regola quella sopra; con il
[metodo snake](https://anz.weber.com/blogs/grill-skills/57cm-kettle-charcoal-barbecue-setup-low-and-slow-cooking-snake-method)
si chiude a metà quella sopra. Chi regola da sotto parla di aperture minime:
[3–4,5 mm](https://tvwbb.com/threads/22.58598) sui BBQ One-Touch per circa 120 °C.

## Quanto vale ogni posizione

Temperature a cui un BBQ a sfera da 57 cm si stabilizza secondo BBQ Pilot, prima di aver imparato com'è il tuo. Fuori
ci sono 15 °C e il carbone acceso è sufficiente.

| Sotto | Sopra | Temperatura |
|---|---|---|
| Tutta aperta | Tutta aperta | 245 °C |
| Tutta aperta | Metà | 190 °C |
| Tutta aperta | 1/4 | 140 °C |
| Tutta aperta | 1/8 | 105 °C |
| 1/8 | Tutta aperta | 115 °C |
| 1/4 | 1/4 | 130 °C |
| 1/8 | 1/4 | 110 °C |
| 1/16 | 1/4 | 85 °C |

I valori con la presa sotto aperta seguono la tabella Weber; gli altri sono una stima. Carbone, vento e guarnizioni
cambiano molto da un BBQ all'altro: BBQ Pilot corregge questi numeri durante la cottura e li ricorda per la successiva.

## La presa sotto, un filo alla volta

Sotto un quarto ogni ritocco conta: con quella sopra a 1/4, passare da 1/16 a 1/8 vale più di 20 °C. Per questo ci sono
anche le posizioni intermedie:

1/16 · 1/8 scarso · 1/8 · 1/8 abbondante · 3/16 · 1/4 scarso · 1/4

La frazione indica quanto sono aperte le feritoie, non dove si trova la leva. Conviene segnare sulla scodella, con un
pennarello per alte temperature o del nastro da togliere prima di accendere, i punti della leva che corrispondono a
chiusa, 1/8, 1/4 e tutta aperta. Se le tue frazioni non sono esatte non importa: conta usare sempre le stesse.

## Le prese del Master-Touch

Con l'opzione **Disegna le prese del Weber Master-Touch** la scheda mostra le prese come le vedi sul BBQ. In arancione
c'è dove portarle.

<img src="../images/it/master-touch.png" alt="La leva sotto i fori tondi e il disco del coperchio" width="400">

**Sotto** conta i fori tondi da sinistra e guarda dove la leva entra nella fessura:

| Feritoie | Leva |
|---|---|
| Chiusa | 1° foro, e fino a metà strada verso il 2° |
| 1/8 | Poco prima del 2° foro |
| 1/4 | 2° foro |
| Metà | Tra il 2° e il 3° |
| 3/4 | 3° foro |
| Tutta aperta | 4° foro |

**Sopra** guarda quanto è largo lo spicchio libero rispetto al foro. I fori sono tondi, quindi uno spicchio stretto
lascia passare meno aria di quanto sembri:

| Apertura | Larghezza dello spicchio |
|---|---|
| 1/8 | Poco meno di un quarto del foro |
| 1/4 | Poco più di un terzo |
| Metà | Il 60% |
| 3/4 | L'80% |

Le misure vengono dalle foto di un solo Master-Touch da 57 cm; le posizioni intermedie sono calcolate. Prima di fidarti,
controlla sul tuo a BBQ freddo: leva sul 1° foro, feritoie chiuse; leva sul 4°, tutte aperte. Se non torna, lascia
spenta l'opzione.

## Qualche regola

- **Chiudi in anticipo.** Comincia prima di arrivare all'obiettivo: far scendere un BBQ troppo caldo richiede molto
  più tempo che farlo salire.
- **Una mossa piccola, poi aspetta 15 minuti.** L'effetto non è immediato.
- **Non chiudere del tutto la presa sopra** durante la cottura. BBQ Pilot non scende sotto 1/8, tranne quando la
  temperatura sta scappando.
- **Tieni libere le feritoie sotto.** La cenere le tappa e la temperatura cala senza motivo apparente.
- **Coperchio chiuso.** Ogni apertura fa entrare aria e ravviva il fuoco.
