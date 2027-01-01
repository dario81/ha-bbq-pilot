# Entità, avvisi e automazioni

[← BBQ Pilot](../../README.md) · [English](../en/automations.md)

I nomi qui sotto sono quelli di un BBQ chiamato «BBQ» con Home Assistant in italiano. I tuoi possono essere diversi:
li trovi nella pagina dell'integrazione.

## Il BBQ

| Entità | Che cosa contiene |
|---|---|
| `switch.bbq_cottura_in_corso` | Inizia e termina la cottura |
| `sensor.bbq_temperatura` | Temperatura letta dalla sonda del BBQ |
| `sensor.bbq_previsione_tra_30_minuti` | Dove sarà tra mezz'ora se non tocchi nulla |
| `sensor.bbq_consiglio` | `hold`, `open`, `close`, `wait`, `lid`, `heating`, `fuel`, `hot`, `change`; sugli altri BBQ anche `raise`, `lower`, `out`, `low`, `high`. Attributi: posizioni consigliate `bottom` e `top` (0–100), temperatura prevista se lo segui `if_followed`, minuti prima di uscire dalla fascia `leaves_range_in` |
| `number.bbq_obiettivo_del_bbq` | Temperatura da mantenere |
| `select.bbq_presa_sotto`, `select.bbq_presa_sopra` | Posizione attuale delle prese |
| `select.bbq_bruciatore_1` e seguenti | Gas: quanto è girata ogni manopola |
| `number.bbq_temperatura_impostata_sul_bbq` | Pellet e simili: temperatura impostata, se non viene letta da Home Assistant |
| `select.bbq_strategia_delle_prese` | Strategia: `bottom`, `bottom_open`, `weber`, `both` |
| `select.bbq_carbone` | Come è messo il carbone: `pile`, `snake` |
| `button.bbq_fatto_come_consigliato` | Segna prese, manopole o temperatura come consigliato |
| `button.bbq_nuova_cottura_sul_bbq` | Inizia un'altra cottura mentre la carne di questa prosegue in forno. Disponibile solo quando sul BBQ non resta niente |
| `event.bbq_avviso` | L'ultimo avviso |

C'è poi una selezione per ogni sonda, che ne stabilisce il compito. Durante la cottura il suo attributo `problem`
vale `lost_probe` o `jumpy` se la sonda ha un problema.

## Ogni carne

I posti per la carne sono tanti quante le sonde: **Carne 1**, **Carne 2** e così via.

| Entità | Che cosa contiene |
|---|---|
| `select.carne_1_taglio`, `select.carne_1_cottura` | Taglio e grado di cottura |
| `number.carne_1_obiettivo_al_cuore`, `number.carne_1_spessore` | Temperatura e misura |
| `sensor.carne_1_cuore` | Temperatura al cuore |
| `sensor.carne_1_velocita_di_salita` | Di quanti gradi sale il cuore in un'ora, in °C/h o °F/h. L'attributo `trend` vale `faster`, `steady` o `slower`. Non c'è valore dopo averla tolta e finché le letture sono poche |
| `sensor.carne_1_fase` | `waiting`, `estimating`, `cooking`, `stalled`, `nearly`, `remove`, `resting`, `ready`. Tra gli attributi: `remove_at_temperature`, `earliest`, `latest`, `expected_peak`, `rest_minutes` |
| `sensor.carne_1_da_togliere_alle`, `sensor.carne_1_tempo_rimasto` | Quando toglierla, e tra quanti minuti |
| `sensor.carne_1_in_tavola_alle` | Quando avrà riposato abbastanza |
| `switch.carne_1_avvolta`, `switch.carne_1_tolta_dal_bbq` | Da accendere quando la avvolgi o la togli |
| `button.carne_1_carne_messa_adesso` | Da premere quando metti la carne: le letture di prima non contano |
| `switch.carne_1_in_forno`, `number.carne_1_forno` | Da accendere quando la passi in forno, e a quanti gradi è. Se è avvolta accendi anche `switch.carne_1_avvolta` |
| `button.carne_1_un_punto_e_indietro` | Da premere quando sposti la sonda in un punto meno cotto. Se l'avevi tolta, torna in cottura |
| `button.carne_1_sonda_spostata` | Da premere quando sposti la sonda nella stessa carne |
| `button.carne_1_finita` | Termina la carne che prosegue in forno dalla cottura di prima e libera il suo posto. Disponibile solo per quella |

Mentre una carne prosegue in forno, `switch.bbq_cottura_in_corso` riguarda solo la cottura sul BBQ. Le entità della carne in forno continuano a
funzionare anche quando è spento.

## Gli avvisi

Se hai scelto chi avvisare non serve altro: arrivano da soli, con i pulsanti **Fatto**, **Avvolta** e **Tolta**
quando servono. Se cuoci due volte lo stesso taglio, il titolo dice anche quale carne è. Lo stesso avviso non si ripete prima di 10 minuti.

| Tipo | Quando |
|---|---|
| `open`, `close` | Le prese vanno aperte o chiuse |
| `change` | Le prese vanno messe come vuole la strategia scelta |
| `fuel` | Il carbone sembra finire |
| `raise`, `lower` | Il gas, o la temperatura impostata, va alzato o abbassato |
| `out` | Il BBQ si raffredda da solo: fiamma spenta, o pellet finito |
| `low`, `high` | Troppo freddo o troppo caldo, e BBQ Pilot non ha altro da consigliare |
| `lid` | Il coperchio è aperto |
| `lost_pit`, `lost` | La sonda del BBQ, o di una carne, non risponde da 5 minuti o è ferma da 10-20. Nello stallo la carne può restare ferma fino a 50 minuti |
| `lost_probe` | Una sonda non risponde da 5 minuti o è ferma da 10-20, ma ce n'è un'altra con lo stesso compito |
| `jumpy` | La temperatura di una sonda continua a saltare |
| `apart` | Le sonde del BBQ distano più di 25 °C da 10 minuti |
| `stalled` | La carne è in stallo |
| `wrap` | La carne ha raggiunto 68 °C e si può avvolgere |
| `nearly` | Mancano circa 5 minuti |
| `remove` | È ora di toglierla |
| `ready` | Ha riposato abbastanza |
| `short` | Tolta, ma rimasta sotto l'obiettivo |

Gli avvisi di una carne hanno gli attributi `meat` e `cut`, quelli sulle prese `bottom` e `top`, a gas `burner_1` e seguenti, a pellet `setpoint`,
`lost_probe` e `jumpy` hanno `probe` e `job`, `apart` ha `degrees`.

## Annunciare in casa che la carne è da togliere

```yaml
alias: BBQ, carne da togliere
triggers:
  - trigger: state
    entity_id: event.bbq_avviso
    not_from: unavailable
conditions:
  - condition: state
    entity_id: event.bbq_avviso
    attribute: event_type
    state: remove
actions:
  - action: tts.speak
    target:
      entity_id: tts.google_translate_it_it
    data:
      media_player_entity_id: media_player.cucina
      message: La carne è pronta da togliere dal BBQ.
```

Cambia la voce e l'altoparlante con i tuoi.

## Avvisare mezz'ora prima di togliere la carne

```yaml
alias: BBQ, manca mezz'ora
triggers:
  - trigger: numeric_state
    entity_id: sensor.carne_1_tempo_rimasto
    below: 30
actions:
  - action: notify.mobile_app_telefono
    data:
      message: >-
        Carne 1 da togliere verso le
        {{ states('sensor.carne_1_da_togliere_alle') | as_datetime | as_local | as_timestamp | timestamp_custom('%H:%M') }}.
```

La previsione può spostarsi avanti e indietro, quindi l'avviso può ripetersi.

## Azioni

| Azione | Che cosa fa |
|---|---|
| `bbq_pilot.get_diary` | Restituisce le cotture passate in `cooks`. Con `cook`, l'identificativo di una cottura, restituisce in `log` tutte le sue letture e mosse |
| `bbq_pilot.resume_cook` | Riprende l'ultima cottura, se l'hai terminata per errore. Con un'altra cottura sul BBQ riprende solo la carne che era in forno |

Entrambe chiedono `config_entry_id`: da **Strumenti per sviluppatori → Azioni** si sceglie il BBQ da un elenco. Il
diario conserva 200 cotture; per le ultime 40 ci sono anche tutte le letture.
