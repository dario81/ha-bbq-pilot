# Gas, pellet, elettrici e altri BBQ

[← BBQ Pilot](../../README.md) · [English](../en/other-grills.md)

> **Sperimentale.** Questi tipi sono stati provati solo su BBQ simulati, mai su uno vero. All'inizio controlla spesso
> la temperatura, e se i consigli non tornano [manda la cottura](segnalazioni.md#mandare-una-cottura).

Undici cotture dall'inizio alla fine: [Esempi: gas, pellet, elettrici e altri BBQ](esempi-altri-bbq.md).

Tempi della carne, riposo, sonde, avvisi e diario funzionano come per il carbone. Cambia solo il consiglio sul calore.

| Tipo | Che cosa consiglia |
|---|---|
| BBQ a gas | Quale manopola girare e fin dove |
| BBQ a pellet, elettrico, carbone con ventola automatica | A quanto impostare il BBQ |
| Altro: offset a legna, forno e tutto il resto | Niente da regolare: previsione e avvisi se è troppo freddo o troppo caldo |

Il tipo si sceglie quando aggiungi il BBQ. Per cambiarlo, aggiungi di nuovo l'integrazione.

## Gas

<img src="../images/it/gas.png" alt="Consiglio di tenere acceso un solo bruciatore" width="320" align="right">

1. Conta solo i bruciatori sotto la griglia, non il fornello laterale o quello posteriore.
2. Prima di avviare la cottura, indica nella scheda come sono girate le manopole.
3. Per le cotture lente metti la carne dalla parte spenta. Sotto i 160 °C BBQ Pilot preferisce tenere accesi pochi
   bruciatori.
4. Gira le manopole come indicato e premi **Fatto, le ho girate**.

Le posizioni vanno dal minimo al massimo: **Metà** è a metà strada tra i due. BBQ Pilot considera uguali tutti i
bruciatori. Se vuoi accenderne uno diverso da quello consigliato, fallo e indicalo nella scheda.

**Fiamma spenta?** Se il BBQ si raffredda da solo arriva un avviso. Controlla subito: se la fiamma è spenta chiudi il
gas, apri il coperchio e aspetta 5 minuti prima di riaccendere.

> BBQ Pilot **non è un dispositivo di sicurezza**. Si accorge della fiamma spenta solo dal calo di temperatura, dopo
> diversi minuti, e può anche non accorgersene. Non rileva il gas. Non lasciare il BBQ acceso senza controllo.

<br clear="right">

## Pellet, elettrici e carbone con ventola

<img src="../images/it/pellet.png" alt="Consiglio di impostare il BBQ a 125 gradi invece di 110" width="320" align="right">

Questi BBQ si regolano da soli, ma la loro sonda è spesso lontana dalla carne. Impostato a 110 °C, un BBQ può averne
94 sulla griglia. Dopo circa mezz'ora di temperatura stabile, BBQ Pilot vede la differenza e dice a quanto impostarlo.
La volta dopo se la ricorda e lo dice subito.

Se il BBQ è già in Home Assistant, nella configurazione scegli il suo termostato in **Temperatura impostata**: BBQ
Pilot legge il valore da solo e non devi confermare nulla. Lo legge soltanto, **non lo cambia mai**. Altrimenti indica
nella scheda la temperatura impostata.

L'avviso **Il BBQ si sta spegnendo** arriva quando la temperatura crolla: pellet finito, fuoco spento o corrente
mancante.

<br clear="right">

*Le immagini vengono da cotture simulate.*

## Altri BBQ

Senza nulla da regolare restano la previsione a 30 minuti e gli avvisi di troppo freddo e troppo caldo. La previsione
segue l'andamento degli ultimi minuti: non può sapere quando aggiungerai legna.
