# Se qualcosa non va

[← BBQ Pilot](../../README.md) · [English](../en/troubleshooting.md)

| Problema | Che cosa controllare |
|---|---|
| La sonda non compare tra quelle da scegliere | Deve essere un sensore di temperatura di Home Assistant. Apri il sensore e verifica che sia in °C o °F |
| La sonda non risponde | BBQ Pilot considera valida una lettura per 5 minuti. Controlla batteria e distanza del termometro |
| La temperatura resta ferma | Alcuni termometri, quando si scollegano, lasciano in Home Assistant l'ultimo valore. Durante la cottura BBQ Pilot avvisa se tutte le sonde del termometro restano immobili per 10 minuti, o per 20 se segna solo gradi interi. Se il termometro ha una sola sonda e la temperatura è davvero stabile, l'avviso può essere sbagliato: riprende da solo alla prima variazione. Tra 55 e 85 °C la carne può fermarsi davvero: lì aspetta di più, fino a 50 minuti |
| «Letture inaffidabili» su una sonda | La temperatura salta di parecchi gradi e torna indietro: di solito è lo spinotto sporco o umido, il cavo piegato o acqua nella punta. Asciuga e pulisci lo spinotto; se continua, usa un'altra sonda |
| «Le sonde del BBQ non concordano» | Segnano oltre 25 °C di differenza da 10 minuti. Controlla che nessuna sia sopra le braci, tocchi la carne o sia fuori dal BBQ |
| Si interrompe a coperchio chiuso | Il metallo scherma il segnale dei termometri senza fili: avvicina il ricevitore |
| Il termometro non si aggiorna | Chiudi l'app del produttore: di solito il termometro accetta un solo collegamento |
| Nessun consiglio sulle prese | Serve una sonda con il compito **BBQ** e la cottura avviata. I primi consigli arrivano dopo alcuni minuti |
| I consigli sembrano sbagliati | Controlla che le posizioni delle prese nella scheda siano quelle vere. Se una era sbagliata, correggila con [**Era già così**](prese.md#se-la-posizione-segnata-era-sbagliata) |
| Troppi consigli o avvisi | Alza la tolleranza con l'ingranaggio dell'integrazione: [in un esempio](esempi-carbone.md#brisket-intero) da 8 a 12 °C le mosse scendono da 16 a 4 |
| «Coperchio aperto», ma è chiuso | La temperatura sta scendendo in fretta. Con il gas controlla subito la fiamma; mentre un BBQ a pellet si scalda può capitare, e passa da solo |
| Gli orari della carne non compaiono | Il cuore deve salire di circa 8 °C. Controlla anche che la sonda sia assegnata a quella carne |
| Gli orari cambiano molto | All'inizio è normale. Controlla la misura del pezzo e che la punta sia al centro |
| «Non arriva alla temperatura» | Con il BBQ a questa temperatura il cuore non raggiunge l'obiettivo: alza quello del BBQ |
| La scheda non compare | Riavvia Home Assistant dopo l'installazione, poi ricarica la pagina |
| Home Assistant si è riavviato durante la cottura | La cottura riprende da sola, con le letture precedenti |

## Quando una sonda ha un problema

Durante la cottura il problema compare in rosso sotto il nome della sonda, nella scheda.

<img src="../images/it/sonde.png" alt="Una sonda con letture che saltano e una che non risponde" width="408">

*Esempio: i due avvisi sono stati accesi apposta per la foto.*

## Segnalare un problema

La tabella non basta? [Segnalare un problema o una miglioria](segnalazioni.md) spiega che cosa raccogliere, come scaricare la
diagnostica, che cosa contiene e che cosa non pubblicare.
