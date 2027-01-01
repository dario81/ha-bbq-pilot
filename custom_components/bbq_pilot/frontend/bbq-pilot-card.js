/* Card of the BBQ Pilot integration: the grill, its vents and the meat. */
const TEXT = {
  it: {
    name: "BBQ Pilot", description: "Prese d'aria, tempi della carne e sonde del barbecue",
    start: "Avvia la cottura", end: "Termina", sure: "Tocca ancora per terminare", since: "In cottura da {t}",
    grill: "BBQ", target: "obiettivo", aim: "Obiettivo del BBQ", inHalf: "Tra 30 minuti", outside: "Fuori", noProbe: "Nessuna sonda sul BBQ: senza non posso dare consigli sulle prese.",
    hold: "Va bene così", holdText: "La temperatura resta nella fascia. Non toccare le prese.",
    open: "Apri le prese", close: "Chiudi le prese", openOne: ["Apri appena la presa sotto", "Apri la presa sotto", "Apri appena la presa sopra", "Apri la presa sopra"], closeOne: ["Chiudi appena la presa sotto", "Chiudi la presa sotto", "Chiudi appena la presa sopra", "Chiudi la presa sopra"], moveText: "Senza interventi: {soon}° tra mezz'ora. Così: {then}°.",
    wait: "Aspetta", waitText: "Il BBQ sta ancora reagendo. Ci vogliono circa 15 minuti.",
    lid: "Coperchio aperto", lidText: "Non conto queste letture. Chiudilo appena puoi.",
    heating: "Si sta scaldando", heatingText: "Lascia le prese come sono: {soon}° tra mezz'ora.",
    change: "Imposta le prese", changeText: "Servono così per la strategia scelta: {then}° tra mezz'ora.", strategy: "Strategia", unfit: "Con una sola presa non resta a {n}°: se serve muovo anche l'altra.",
    fuel: "Aggiungi carbone", fuelText: "Con questo carbone non arriva all'obiettivo.",
    hot: "Troppo caldo", hotText: "Le prese non bastano: tieni chiuso il coperchio e aspetta.",
    doneGas: "Fatto, le ho girate", doneSet: "Fatto, l'ho impostata", raise: "Alza", lower: "Abbassa", raiseGas: "Alza il gas", lowerGas: "Abbassa il gas", raiseSet: "Alza la temperatura impostata", lowerSet: "Abbassa la temperatura impostata", burner: "Bruciatore {n}", setpoint: "Impostata sul BBQ", waitOther: "Il BBQ sta ancora reagendo: dagli qualche minuto.", holdOther: "La temperatura resta nella fascia. Non toccare nulla.", heatingOther: "Lascialo fare: {soon}° tra mezz'ora.", hotOther: "Non si può abbassare di più: aspetta.",
    out: "Si sta raffreddando", outText: "Controlla combustibile, fuoco e corrente.", outGas: "Fiamma spenta?", outGasText: "Controlla subito. Se è spenta, chiudi il gas, apri il coperchio e aspetta 5 minuti prima di riaccendere.", low: "Troppo freddo", lowText: "Tra mezz'ora sarà a {soon}°.", high: "Troppo caldo", highText: "Tra mezz'ora sarà a {soon}°.", noProbeOther: "Nessuna sonda sul BBQ: senza non posso seguire la temperatura.",
    reading: "Leggo le sonde…", readingText: "Il primo consiglio arriva dopo qualche minuto.",
    ready: "Pronto a partire", readyText: "Scegli obiettivo, carni e sonde, poi avvia la cottura.",
    leaves: "Esce dalla fascia tra {n} minuti.", done: "Fatto, le ho mosse",
    bottom: "Presa sotto", top: "Presa sopra", leverAt: ["al {n}° pallino", "tra il {n}° e il {m}° pallino", "appena oltre la metà tra {n}° e {m}°", "poco prima del {m}° pallino", "appena prima del {m}° pallino", "appena dopo il {n}° pallino", "poco dopo il {n}° pallino"], sliver: "spicchio largo il {n}%", allFree: "fori tutti liberi", allShut: "fori coperti", masterTouch: "Disegna le prese del Weber Master-Touch", from: "da {a}", to: "a {b}", where: "Dov'è adesso?",
    meats: "Carni", add: "Aggiungi una carne", none: "Nessuna carne scelta.", choose: "Scegli il taglio", remove: "Togli dall'elenco",
    takeOff: "Da togliere alle", between: "tra le {a} e le {b}", at: "a {n}° al cuore", serve: "In tavola dalle {t}", peak: "salirà a {n}°",
    never: "A questa temperatura del BBQ non arriva all'obiettivo.", estimating: "Per i tempi serve ancora un po': la carne deve prima scaldarsi.",
    noMeatProbe: "Nessuna sonda in questa carne: assegnane una qui sotto.", waiting: "Aspetto la prima lettura.",
    wrap: "L'ho avvolta", unwrap: "Tolto l'incarto", took: "L'ho tolta", back: "Rimessa sul BBQ", rests: "Riposo: da {a} a {b} minuti, {how}",
    wrapped: "nell'incarto, al caldo", covered: "coperta con alluminio", highest: "massimo {n}°", edit: "Modifica", close_: "Chiudi",
    advised: "BBQ consigliato: {n}°", set: "Imposta {n}°",
    doneness: "Cottura", core: "Al cuore", size: "Spessore", safe: "Sotto i {n}° consigliati dalle agenzie alimentari.", indicative: "Taglio sottile: guarda la temperatura, i tempi sono indicativi.",
    guessed: "Senza sonda sul BBQ i tempi sono meno precisi.", probes: "Sonde", off: "Non usata", pit: "BBQ", meat: "Carne {n}", noReading: "nessuna lettura", lost_probe: "Nessuna lettura nuova da minuti", jumpy: "Letture che saltano: controlla spinotto e cavo",
    diary: "Cotture passate", inRange: "nella fascia", average: "media", moves: "mosse", resume: "Riprendi l'ultima",
    keepAs: "Salva come mio taglio", keepText: "{core}° al cuore, {size} mm, BBQ a {grill}°", nameOf: "Nome del taglio", keep: "Salva", update: "Aggiorna «{n}»", mine: "I miei tagli", taken: "C'è già un taglio con questo nome.", bad_name: "Scegli un altro nome.", cold_grill: "L'obiettivo del BBQ deve essere più alto di quello al cuore.", only_admin: "Solo un amministratore può cambiare un taglio già salvato: salvalo con un altro nome.", too_many_cuts: "I tagli personali sono già troppi: prima eliminane qualcuno.", kept: "Salvato",
    low_and_slow: "Low & slow", hot_and_fast: "Hot & fast", roast: "Arrosti", grill_: "Griglia",
    beef: "manzo", veal: "vitello", pork: "maiale", lamb: "agnello", poultry: "pollame", game: "selvaggina", fish: "pesce", other: "altro",
    loading: "Carico…", missing: "Aggiungi prima l'integrazione BBQ Pilot.", failed: "Comando non riuscito: {e}",
    title: "Titolo", entry: "BBQ", showDiary: "Mostra le cotture passate", now: "ora", chartGrill: "Temperatura del BBQ, passata e prevista", chartMeat: "Temperatura al cuore, passata e prevista",
    waitingP: "In attesa", estimatingP: "Sto stimando", cooking: "In cottura", stalled: "In stallo", nearly: "Ci siamo quasi", removeP: "Toglila adesso", resting: "A riposo", readyP: "Pronta",
    toOven: "Passata in forno", ovenAsk: "Com'è adesso, nel forno?", oven: "Forno", ovenWrapped: "Avvolta o coperta", ovenOpen: "Scoperta", inOven: "in forno a {n}°", toGrill: "Sul BBQ, dal forno", sureGrill: "Tocca ancora: sul BBQ", backOven: "Rimessa in forno", ovenAt: "in forno a {n}°{at}", grillAt: "dal forno al BBQ{at}", neverOven: "Con il forno a questa temperatura non arriva all'obiettivo.",
    behind: "Un punto è indietro", sureBehind: "Sonda in quel punto? Tocca ancora", behindAt: "un punto era indietro, sonda spostata lì", tryIt: "Provala in più punti. Se uno è indietro, metti lì la sonda e premi il pulsante qui sotto.",
    idle: "Niente sul BBQ", idleText: "La carne è in forno: puoi spegnere il BBQ. Se vuoi cuocere altro, inizia una nuova cottura: la carne in forno prosegue con i suoi tempi e i suoi avvisi.",
    next: "Nuova cottura sul BBQ", sureNext: "Tocca ancora: nuova cottura", before: "Dalla cottura di prima", over: "Termina questa carne", sureOver: "Tocca ancora per terminarla", sureAll: "Termino anche il forno?", full: "I posti per la carne sono tutti occupati. Per liberarne uno, termina una carne della cottura di prima.", taken_: "Sul BBQ c'è un'altra cottura. Se ci rimetti anche questa carne, lasciala segnata in forno e imposta il forno ai gradi del BBQ: i tempi restano validi.",
    faster: "accelera", steady: "costante", slower: "rallenta", perHour: "/ora", chartPace: "Velocità di salita della carne, in gradi all'ora",
    stallText: "È normale, può durare ore. Tieni chiuso il coperchio.", minutes: "min", expected: "previsto", less: "Meno", more: "Più",
    movedNow: "L'ho mossa adesso", already: "Era già così", alreadyText: "Correggo la posizione: non conta come un movimento.", charcoal: "Carbone",
    placed: "Carne messa adesso", surePlaced: "Tocca ancora: messa adesso", moved: "Ho spostato la sonda", sureMoved: "Tocca ancora: spostata", placedAt: "messa sul BBQ{at}", movedAt: "sonda spostata",
    sureTook: "Tocca ancora: l'ho tolta", sureBack: "Tocca ancora: rimessa", sureWrap: "Tocca ancora: avvolta", sureUnwrap: "Tocca ancora: tolto", erase: "Elimina questa cottura", sureErase: "Tocca ancora per eliminarla",
    backTo: "Indietro", ended: "Durata", noLog: "Le letture di questa cottura non ci sono più: restano questi numeri.", events: "Cos'è successo", lidOpened: "Coperchio aperto", aimTo: "Obiettivo del BBQ a {n}°", setTo: "{which}: {to}", wasAt: "{which}: era già {to}", wrapAt: "avvolta{at}", unwrapAt: "tolto l'incarto{at}", removeAt: "tolta dal BBQ{at}", backAt: "rimessa sul BBQ{at}", atCore: " a {n}° al cuore", movedSign: "prese mosse", lidSign: "coperchio aperto", onGrill: "{t} in cottura, massimo {n}°",
    how: "Com'è venuta?", star: "{n} stelle su 5", note: "Note", noteHint: "Peso, legna, cosa rifare o cambiare", save: "Salva le note", chartGrillDone: "Temperatura del BBQ", chartMeatDone: "Temperatura al cuore",
  },
  en: {
    name: "BBQ Pilot", description: "Vents, meat times and probes of the barbecue",
    start: "Start the cook", end: "End", sure: "Tap again to end", since: "Cooking for {t}",
    grill: "Grill", target: "target", aim: "Grill target", inHalf: "In 30 minutes", outside: "Outside", noProbe: "No probe on the grill: without it there is no advice on the vents.",
    hold: "All good", holdText: "The temperature stays in range. Leave the vents alone.",
    open: "Open the vents", close: "Close the vents", openOne: ["Open the bottom vent a touch", "Open the bottom vent", "Open the top vent a touch", "Open the top vent"], closeOne: ["Close the bottom vent a touch", "Close the bottom vent", "Close the top vent a touch", "Close the top vent"], moveText: "If nothing changes: {soon}° in half an hour. This way: {then}°.",
    wait: "Wait", waitText: "The grill is still reacting. It takes about 15 minutes.",
    lid: "Lid open", lidText: "These readings don't count. Close it as soon as you can.",
    heating: "Heating up", heatingText: "Leave the vents as they are: {soon}° in half an hour.",
    change: "Set the vents", changeText: "The strategy you chose needs them this way: {then}° in half an hour.", strategy: "Strategy", unfit: "One vent isn't enough to stay at {n}°: if needed, the other one moves too.",
    fuel: "Add charcoal", fuelText: "With this charcoal it doesn't get to the target.",
    hot: "Too hot", hotText: "The vents aren't enough: keep the lid closed and wait.",
    doneGas: "Done, I turned them", doneSet: "Done, I set it", raise: "Turn it up", lower: "Turn it down", raiseGas: "Turn the gas up", lowerGas: "Turn the gas down", raiseSet: "Set the grill higher", lowerSet: "Set the grill lower", burner: "Burner {n}", setpoint: "Grill set to", waitOther: "The grill is still reacting: give it a few minutes.", holdOther: "The temperature stays in range. Don't touch anything.", heatingOther: "Leave it alone: {soon}° in half an hour.", hotOther: "It can't go any lower: wait.",
    out: "Going cold", outText: "Check the fuel, the fire and the power.", outGas: "Is the flame out?", outGasText: "Check it now. If it is out, turn off the gas, open the lid and wait 5 minutes before lighting it again.", low: "Too cold", lowText: "It will be at {soon}° in half an hour.", high: "Too hot", highText: "It will be at {soon}° in half an hour.", noProbeOther: "No probe on the grill: without it the temperature can't be followed.",
    reading: "Reading the probes…", readingText: "The first advice comes after a few minutes.",
    ready: "Ready to start", readyText: "Choose target, meats and probes, then start the cook.",
    leaves: "Out of range in {n} minutes.", done: "Done, I moved them",
    bottom: "Bottom vent", top: "Top vent", leverAt: ["at hole {n}", "between holes {n} and {m}", "just past halfway from hole {n} to {m}", "a little before hole {m}", "just before hole {m}", "just after hole {n}", "a little after hole {n}"], sliver: "sliver {n}% wide", allFree: "holes fully clear", allShut: "holes covered", masterTouch: "Draw the vents of the Weber Master-Touch", from: "from {a}", to: "to {b}", where: "Where is it now?",
    meats: "Meats", add: "Add some meat", none: "No meat chosen.", choose: "Choose the cut", remove: "Take off the list",
    takeOff: "Take off at", between: "between {a} and {b}", at: "at {n}° in the core", serve: "Serve from {t}", peak: "will get to {n}°",
    never: "At this grill temperature it doesn't get to the target.", estimating: "Times need a bit longer: the meat has to warm up first.",
    noMeatProbe: "No probe in this meat: assign one below.", waiting: "Waiting for the first reading.",
    wrap: "I wrapped it", unwrap: "I unwrapped it", took: "I took it off", back: "Back on the grill", rests: "Rest: {a} to {b} minutes, {how}",
    wrapped: "wrapped, somewhere warm", covered: "covered with foil", highest: "highest {n}°", edit: "Edit", close_: "Close",
    advised: "Suggested grill temperature: {n}°", set: "Set {n}°",
    doneness: "Doneness", core: "Core", size: "Thickness", safe: "Below the {n}° that food agencies advise.", indicative: "Thin cut: watch the temperature, times are indicative.",
    guessed: "Without a probe on the grill, times are less precise.", probes: "Probes", off: "Not used", pit: "Grill", meat: "Meat {n}", noReading: "no reading", lost_probe: "Nothing new for minutes", jumpy: "Readings that jump: check plug and cable",
    diary: "Past cooks", inRange: "in range", average: "average", moves: "moves", resume: "Resume the last one",
    keepAs: "Save as my own cut", keepText: "{core}° in the core, {size} mm, grill at {grill}°", nameOf: "Name of the cut", keep: "Save", update: "Update “{n}”", mine: "My cuts", taken: "There is already a cut with this name.", bad_name: "Choose another name.", cold_grill: "The grill target has to be higher than the one of the core.", only_admin: "Only an administrator can change a cut that is already there: save it with another name.", too_many_cuts: "There are already too many cuts of your own: delete some first.", kept: "Saved",
    low_and_slow: "Low & slow", hot_and_fast: "Hot & fast", roast: "Roasts", grill_: "Grill",
    beef: "beef", veal: "veal", pork: "pork", lamb: "lamb", poultry: "poultry", game: "game", fish: "fish", other: "other",
    loading: "Loading…", missing: "Add the BBQ Pilot integration first.", failed: "It didn't work: {e}",
    title: "Title", entry: "Grill", showDiary: "Show past cooks", now: "now", chartGrill: "Grill temperature, past and expected", chartMeat: "Core temperature, past and expected",
    waitingP: "Waiting", estimatingP: "Estimating", cooking: "Cooking", stalled: "Stall", nearly: "Almost there", removeP: "Take it off now", resting: "Resting", readyP: "Ready",
    toOven: "Moved to the oven", ovenAsk: "How is it now, in the oven?", oven: "Oven", ovenWrapped: "Wrapped or covered", ovenOpen: "Uncovered", inOven: "in the oven at {n}°", toGrill: "Back on the grill", sureGrill: "Tap again: on the grill", backOven: "Back in the oven", ovenAt: "in the oven at {n}°{at}", grillAt: "from the oven to the grill{at}", neverOven: "With the oven at this temperature it doesn't get to the target.",
    behind: "Another spot is behind", sureBehind: "Is the probe there? Tap again", behindAt: "another spot was behind, probe moved there", tryIt: "Try it in several spots. If one is behind, put the probe there and press the button below.",
    idle: "Nothing on the grill", idleText: "The meat is in the oven: you can put the grill out. To cook something else, start a new cook: the meat in the oven goes on with its own times and alerts.",
    next: "New cook on the grill", sureNext: "Tap again: new cook", before: "From the cook before", over: "End this meat", sureOver: "Tap again to end it", sureAll: "End the oven too?", full: "All the places for the meat are taken. To free one, end a piece of meat from the cook before.", taken_: "Another cook is on the grill. If you put this meat back there too, leave it in the oven here and set the oven as hot as the grill: the times stay good.",
    faster: "speeding up", steady: "steady", slower: "slowing down", perHour: "/h", chartPace: "How fast the meat went up, in degrees an hour",
    stallText: "It is normal, it can last hours. Keep the lid closed.", minutes: "min", expected: "expected", less: "Less", more: "More",
    movedNow: "I moved it now", already: "It already was here", alreadyText: "This corrects the position: it doesn't count as a move.", charcoal: "Charcoal",
    placed: "Meat goes on now", surePlaced: "Tap again: on now", moved: "I moved the probe", sureMoved: "Tap again: moved", placedAt: "put on the grill{at}", movedAt: "probe moved",
    sureTook: "Tap again: I took it off", sureBack: "Tap again: it's back", sureWrap: "Tap again: I wrapped it", sureUnwrap: "Tap again: unwrapped", erase: "Delete this cook", sureErase: "Tap again to delete it",
    backTo: "Back", ended: "Length", noLog: "The readings of this cook are gone: only these numbers are left.", events: "What happened", lidOpened: "Lid opened", aimTo: "Grill target set to {n}°", setTo: "{which}: {to}", wasAt: "{which}: already was at {to}", wrapAt: "wrapped{at}", unwrapAt: "unwrapped{at}", removeAt: "taken off{at}", backAt: "back on the grill{at}", atCore: " at {n}° in the core", movedSign: "vents moved", lidSign: "lid opened", onGrill: "{t} cooking, highest {n}°",
    how: "How did it turn out?", star: "{n} stars out of 5", note: "Notes", noteHint: "Weight, wood, what to repeat or change", save: "Save the notes", chartGrillDone: "Grill temperature", chartMeatDone: "Core temperature",
  },
};
const DOMAIN = "bbq_pilot";
const PHASE = { waiting: "waitingP", estimating: "estimatingP", cooking: "cooking", stalled: "stalled", nearly: "nearly", remove: "removeP", resting: "resting", ready: "readyP" };
const STYLES = { low_and_slow: "low_and_slow", hot_and_fast: "hot_and_fast", roast: "roast", grill: "grill_" };
const TONE = { hold: "good", open: "act", close: "act", change: "act", raise: "act", lower: "act", low: "act", high: "act", out: "alarm", fuel: "alarm", hot: "act", nearly: "act", remove: "alarm", ready: "good" };

export const language = (hass) => ((hass?.locale?.language || hass?.language || "en").startsWith("it") ? "it" : "en");
export const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, name) => values[name]);
const escape = (text) => String(text).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

/** 95 minutes: "1 h 35". */
export const lasts = (seconds) => {
  const minutes = Math.max(0, Math.round(seconds / 60)), hours = Math.floor(minutes / 60);
  return hours ? `${hours} h${minutes % 60 ? ` ${minutes % 60}` : ""}` : `${minutes} min`;
};

/** The range of an axis, with round steps, that holds all the values. */
export const axis = (values, count = 3) => {
  const low = Math.min(...values), high = Math.max(...values), raw = Math.max(high - low, 10) / count;
  const step = [5, 10, 20, 25, 50, 100, 200].find((n) => n >= raw) ?? 200;
  const from = Math.floor(low / step) * step, to = Math.max(from + step, Math.ceil(high / step) * step);
  return { from, to, steps: Array.from({ length: Math.round((to - from) / step) + 1 }, (_, i) => from + i * step) };
};

/** The names of the probes without the words they all have, when what is left still tells them apart. */
export const short = (names) => {
  const words = names.map((name) => name.split(/\s+/)), common = (word) => words.every((list) => list.includes(word));
  const cut = words.map((list) => list.map((word) => (common(word) ? "" : word)).join(" ").trim().replace(/\s{2,}/g, " · "));
  return names.length > 1 && new Set(cut).size === names.length && cut.every((name) => /\p{L}{2}/u.test(name)) ? cut : names;
};

/** Without the changes that lasted less than a minute: the way to the right one. */
export const settled = (changes) => changes.filter(([time], i) => !i || i === changes.length - 1 || changes[i + 1][0] - time >= 60);

/** Round times of the day for an axis, not more than the space allows. */
export const hours = (from, to, most = 5) => {
  const step = [900, 1800, 3600, 7200, 10800, 14400, 21600, 43200].find((n) => (to - from) / n <= most) ?? 86400;
  const shift = new Date(from * 1000).getTimezoneOffset() * 60;
  const result = [];
  for (let t = Math.ceil((from - shift) / step) * step + shift; t <= to; t += step) result.push(t);
  return result;
};

const STYLE = `
:host{display:block;--line:#e0641c;--core:#c2314f;--good:#2e8b57;--act:#b26a00;--alarm:#c62828;container-type:inline-size}
:host([dark]){--line:#f08a45;--core:#ee6f88;--good:#5fc78d;--act:#f0ac3c;--alarm:#ff7a70}
*{box-sizing:border-box}
ha-card{overflow:hidden;color:var(--primary-text-color);font-size:15px;line-height:21px}
.in{padding:16px;display:grid;gap:20px}

.left,.col{display:contents}.last{order:1}.full{order:2}.err.full{order:0}
section{min-width:0;display:grid;gap:12px;align-content:start}
h2{font-size:20px;line-height:26px;font-weight:600;margin:0}h3{font-size:16px;line-height:22px;font-weight:600;margin:0}
.head,.line{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.head>:first-child,.grow{flex:1 1 0;min-width:0}
.soft{color:var(--secondary-text-color)}.small{font-size:13px;line-height:18px}
button,select{font:inherit;color:inherit;border:0;border-radius:12px;min-height:44px;background:rgba(127,127,127,.16);-webkit-tap-highlight-color:transparent}
button{cursor:pointer;padding:0 16px;font-weight:500}button.main{background:var(--primary-color);color:var(--text-primary-color,#fff)}button.plain{background:none;color:var(--primary-color);padding:0 8px}
button.sure{background:var(--alarm);color:var(--card-background-color,#fff)}
button:focus-visible,select:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}button[disabled]{opacity:.4;cursor:default}
textarea{font:inherit;color:inherit;border:0;border-radius:12px;min-height:96px;padding:12px;width:100%;resize:vertical;background:rgba(127,127,127,.16)}input{font:inherit;color:inherit;border:0;border-radius:12px;min-height:44px;padding:0 12px;width:100%;min-width:0;background:rgba(127,127,127,.16)}.keep{display:flex;gap:8px}
select{padding:0 12px;width:100%;max-width:100%;text-overflow:ellipsis}select option,select optgroup{color:var(--primary-text-color);background:var(--card-background-color,#fff)}
.big{display:flex;align-items:flex-end;gap:18px;flex-wrap:wrap}.huge{font-size:60px;line-height:56px;font-weight:600;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.fact b{display:block;font-size:20px;line-height:26px;font-weight:600;font-variant-numeric:tabular-nums}.fact{font-size:13px;line-height:17px;color:var(--secondary-text-color)}.fact b{color:var(--primary-text-color)}
.step{display:inline-flex;align-items:center;gap:4px;border-radius:12px;background:rgba(127,127,127,.16)}.step button{background:none;width:44px;padding:0;font-size:22px}.step b{min-width:58px;text-align:center;font-weight:600;font-variant-numeric:tabular-nums}
.say{border-radius:16px;padding:14px 16px;display:grid;gap:10px;background:rgba(127,127,127,.12)}.say strong{font-size:20px;line-height:26px;font-weight:600}
.good strong,.tag.good{color:var(--good)}.act strong,.tag.act{color:var(--act)}.alarm strong,.tag.alarm{color:var(--alarm)}
.vents{display:grid;grid-template-columns:1fr 1fr;gap:12px}.vent{display:flex;align-items:center;gap:12px;text-align:left;padding:10px 12px;min-height:76px;line-height:19px;font-weight:400;border-radius:16px;background:rgba(127,127,127,.1)}
.vent svg{width:52px;height:52px;flex:none}.vent b{display:block;font-weight:600}.vent.move{box-shadow:inset 0 0 0 2px var(--act)}.vent.pick{box-shadow:inset 0 0 0 2px var(--primary-color)}
.vents.real .vent{flex-direction:column;align-items:stretch;gap:6px}.vents.real svg{width:100%;height:auto;max-height:118px}.vents.real .place{display:block}
.plate{fill:currentColor;opacity:.1}.cut{fill:currentColor;opacity:.32}.digit{fill:var(--card-background-color,#fff);font-size:12px;font-weight:600;text-anchor:middle}.metal{fill:none;stroke:currentColor;stroke-width:5;stroke-linecap:round;stroke-linejoin:round}.metal.goal{stroke:var(--act)}svg .way{fill:none;stroke:var(--act);stroke-width:3;stroke-linecap:round;stroke-linejoin:round}.grip{fill:currentColor;opacity:.6}.grip.goal{fill:none;opacity:1;stroke:var(--act);stroke-width:2}.wedge{fill:var(--line)}.wedge.all{opacity:.25}
.knob .track,.knob .turned{fill:none;stroke-width:5;stroke-linecap:round}.knob .track{stroke:currentColor;opacity:.16}.knob .turned{stroke:var(--line)}.knob .mark{stroke:currentColor;stroke-width:3;stroke-linecap:round}.knob .goal{fill:var(--act)}
.disc{fill:none;stroke:currentColor;stroke-width:2}.hole{fill:currentColor;opacity:.16}.air{fill:var(--line)}.wanted{fill:none;stroke:var(--act);stroke-width:1.5}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chips button{padding:0 14px}.chips button[aria-pressed=true]{background:var(--primary-color);color:var(--text-primary-color,#fff)}
.plot{position:relative;height:180px}.plot.low{height:130px}.plot svg{display:block;width:100%;height:100%;overflow:visible}.plot text{fill:var(--secondary-text-color);font-size:12px}
.rule{stroke:var(--divider-color);stroke-width:1}.zone{fill:var(--good);opacity:.13}.aim{stroke:var(--good);stroke-width:1.5}.now{stroke:var(--secondary-text-color);stroke-width:1;stroke-dasharray:2 3}
.past,.next{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}.next{stroke-dasharray:1 5}.pit{stroke:var(--line)}.core{stroke:var(--core)}.dot.pit{fill:var(--line);stroke:var(--card-background-color,#fff);stroke-width:2}.dot.core{fill:var(--core);stroke:var(--card-background-color,#fff);stroke-width:2}
.moved{fill:var(--secondary-text-color)}
.tip{position:absolute;top:0;pointer-events:none;padding:4px 10px;border-radius:8px;font-size:13px;white-space:nowrap;background:var(--primary-background-color,#fff);border:1px solid var(--divider-color);transform:translateX(-50%)}
.meat{border-radius:18px;padding:16px;background:rgba(127,127,127,.08);display:grid;gap:12px}.tag{font-weight:600}
.when{font-size:34px;line-height:38px;font-weight:600;font-variant-numeric:tabular-nums}.pair{display:flex;gap:8px 24px;align-items:flex-start;flex-wrap:wrap}.pair .deg span{font-size:18px;line-height:1;font-weight:400}.pair .deg{font-size:34px;line-height:38px;font-weight:600;font-variant-numeric:tabular-nums}
.form{display:grid;gap:14px;border-top:1px solid var(--divider-color);padding-top:14px}.form label,.field{display:grid;gap:6px}.field>span,.form label>span{font-size:13px;color:var(--secondary-text-color)}
.probe{display:grid;grid-template-columns:1fr auto minmax(120px,40%);align-items:center;gap:12px}.probe .v{font-weight:600;font-variant-numeric:tabular-nums}.probe .n{overflow-wrap:anywhere;line-height:19px}.probe .bad{display:block;font-size:13px;line-height:17px;color:var(--alarm)}
.page{padding:10px 0;border-top:1px solid var(--divider-color)}button.page{display:block;width:100%;text-align:left;background:none;border-radius:0;padding:10px 0;font-weight:400}.stars{color:var(--act);letter-spacing:.1em}.rate button{background:none;padding:0;width:44px;font-size:26px;color:var(--act)}.rate{display:flex}
.log{margin:0;padding:0;list-style:none}.log li{display:flex;gap:12px;padding:6px 0;border-top:1px solid var(--divider-color)}.log time{font-variant-numeric:tabular-nums;color:var(--secondary-text-color)}.opened{fill:var(--act)}.event{stroke:var(--secondary-text-color);stroke-width:1}.signs{display:flex;gap:16px;flex-wrap:wrap}.signs svg{width:10px;height:10px;margin-right:6px}.err{color:var(--alarm)}
details summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:600;font-size:16px}
@container (min-width:760px){.in{padding:24px;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:32px}.left,.col{display:grid;gap:28px;align-content:start;min-width:0}.head.all,.err.full{grid-column:1/-1}.huge{font-size:76px;line-height:68px}.plot{height:220px}}
@container (min-width:1100px){.in{padding:18px 24px;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px 24px}.left{display:contents}.col{gap:20px}.huge{font-size:64px;line-height:60px}.plot{height:200px}.meat{padding:14px 16px;gap:10px}
.busy .diary,.pick .say,.pick .way,.many .plot,.edit .meat:not(.on),.on>:not(.head,.form){display:none}.pages{max-height:250px;overflow-y:auto}}
@media (prefers-reduced-motion:no-preference){button{transition:background .15s}}
`;

// Lets the functions above be tested without a browser
const Base = globalThis.HTMLElement ?? class {};

/** A vent seen from above: the open part of each hole is coloured, the advised one outlined. */
export const vent = (now, wanted) => {
  const slice = (centre, part) => {
    const half = (part * 48 * Math.PI) / 180, at = (angle, r) => `${(26 + r * Math.sin(angle)).toFixed(1)} ${(26 - r * Math.cos(angle)).toFixed(1)}`;
    const a = (centre * Math.PI) / 180 - half / 2, b = a + half;
    return `M${at(a, 7)}L${at(a, 21)}A21 21 0 0 1 ${at(b, 21)}L${at(b, 7)}A7 7 0 0 0 ${at(a, 7)}Z`;
  };
  const holes = [0, 90, 180, 270], draw = (name, part) => (part > 0 ? holes.map((c) => `<path class="${name}" d="${slice(c, part)}"/>`).join("") : "");
  return `<svg viewBox="0 0 52 52" aria-hidden="true"><circle class="disc" cx="26" cy="26" r="24"/>${draw("hole", 1)}${draw("air", now)}${wanted === undefined || wanted === now ? "" : draw("wanted", wanted) || '<circle class="wanted" cx="26" cy="26" r="21"/>'}</svg>`;
};

// Weber Master-Touch, measured on a real one: the lever shuts the slots halfway
// between the first and the second hole, and each hole is worth half of them.
const lever = (value) => (value <= 0 ? 1 : value >= 1 ? 4 : 1.5 + 2 * value);

/** Where the lever goes, told by the round holes above its slot. */
export const leverAt = (t, value) => {
  const at = lever(value), n = Math.floor(at + 0.001), rest = at - n;
  const which = rest < 0.02 ? 0 : rest < 0.17 ? 5 : rest < 0.4 ? 6 : rest < 0.55 ? 1 : rest < 0.7 ? 2 : rest < 0.86 ? 3 : 4;
  return fill(t.leverAt[which], { n, m: n + 1 });
};

/** Distance between the centres of two circles of radius 1 that share this part of their area. */
export const apart = (part) => {
  let near = 0, far = 2;
  for (let i = 0; i < 30; i++) {
    const d = (near + far) / 2, shared = (2 * Math.acos(d / 2) - (d / 2) * Math.sqrt(4 - d * d)) / Math.PI;
    if (shared > part) near = d; else far = d;
  }
  return near;
};

/** How much of the width of the top holes is clear. A thin sliver lets through less air than it seems. */
export const sliver = (t, value) => (value >= 1 ? t.allFree : value <= 0 ? t.allShut : fill(t.sliver, { n: Math.round((1 - apart(value) / 2) * 20) * 5 }));

/** Bottom vent of the Master-Touch: the plate with the holes and the lever in its slot. */
export const leverVent = (now, wanted) => {
  const x = (value) => 24 + (lever(value) - 1) * 37, hole = (n) => 24 + (n - 1) * 37;
  const stick = (value, name) => `<path class="metal ${name}" d="M${x(value).toFixed(1)} 51V64l-6 5v20a6 6 0 0 0 12 0V69l-6 -5"/>`;
  const wedge = (value, name) => { const to = 42.5 + 74 * value; return `<path class="wedge ${name}" d="M42.5 45L${to} ${45 - 7 * value}V45Z"/>`; };
  // Too close to tell the two levers apart: an arrow says which way
  const gap = wanted === undefined ? 0 : x(wanted) - x(now), way = Math.sign(gap), tip = x(now) + way * 28;
  const side = gap && Math.abs(gap) < 14 ? `<path class="way" d="M${(tip - way * 11).toFixed(1)} 81H${tip.toFixed(1)}m${-way * 5} -5l${way * 5} 5l${-way * 5} 5"/>` : "";
  return `<svg viewBox="0 0 160 100" aria-hidden="true"><rect class="plate" x="2" y="4" width="156" height="66" rx="8"/>${[1, 2, 3, 4].map((n) => `<circle class="cut" cx="${hole(n)}" cy="20" r="10"/><text class="digit" x="${hole(n)}" y="24.5">${n}</text>`).join("")}${wedge(1, "all")}${now > 0 ? wedge(now, "") : ""}<rect class="cut" x="12" y="48" width="136" height="7" rx="3.5"/>${wanted === undefined || wanted === now ? "" : stick(wanted, "goal")}${stick(now, "")}${side}</svg>`;
};

/** Top vent of the Master-Touch: the disc turns clockwise to shut its four round holes. */
export const discVent = (now, wanted) => {
  const R = 27, r = 8.6, cx = 68, cy = 45, rad = Math.PI / 180;
  // Shut, the disc goes a little further than needed
  const turn = (value) => (value <= 0 ? 40 : value >= 1 ? 0 : (2 * Math.asin((apart(value) * r) / (2 * R))) / rad);
  const at = (angle) => [cx + R * Math.cos(angle * rad), cy + R * Math.sin(angle * rad)], n = (v) => v.toFixed(1), a = turn(now);
  const air = (angle) => {
    if (now <= 0) return "";
    const [px, py] = at(angle), [qx, qy] = at(angle + a), d = Math.hypot(qx - px, qy - py);
    if (d < 0.01) return `<circle class="air" cx="${n(px)}" cy="${n(py)}" r="${r}"/>`;
    const h = Math.sqrt(r * r - (d * d) / 4), mx = (px + qx) / 2, my = (py + qy) / 2, ux = (-(qy - py) / d) * h, uy = ((qx - px) / d) * h;
    return `<path class="air" d="M${n(mx + ux)} ${n(my + uy)}A${r} ${r} 0 0 1 ${n(mx - ux)} ${n(my - uy)}A${r} ${r} 0 0 1 ${n(mx + ux)} ${n(my + uy)}Z"/>`;
  };
  const grip = (value, name) => `<rect class="grip ${name}" x="${cx + 44}" y="${cy - 13}" width="24" height="26" rx="5" transform="rotate(${n(turn(value))} ${cx} ${cy})"/>`;
  const holes = [-45, 45, 135, 225];
  return `<svg viewBox="0 0 160 100" aria-hidden="true"><circle class="plate" cx="${cx}" cy="${cy}" r="43"/><circle class="disc" cx="${cx}" cy="${cy}" r="43"/><circle class="cut" cx="${cx}" cy="${cy}" r="5"/>${holes.map((c) => { const [x, y] = at(c + a); return `<circle class="hole" cx="${n(x)}" cy="${n(y)}" r="${r}"/>`; }).join("")}${holes.map(air).join("")}${grip(now, "")}${wanted === undefined || wanted === now ? "" : grip(wanted, "goal")}</svg>`;
};

/** A knob seen from the front: how far it is turned, and where it has to go. */
export const knob = (now, wanted) => {
  const at = (part, r) => { const a = ((part * 270 - 135) * Math.PI) / 180; return `${(26 + r * Math.sin(a)).toFixed(1)} ${(26 - r * Math.cos(a)).toFixed(1)}`; };
  const arc = (name, part) => `<path class="${name}" d="M${at(0, 20)}A20 20 0 ${part * 270 > 180 ? 1 : 0} 1 ${at(part, 20)}"/>`;
  return `<svg viewBox="0 0 52 52" aria-hidden="true" class="knob">${arc("track", 1)}${now > 0 ? arc("turned", now) : ""}<circle class="disc" cx="26" cy="26" r="13"/>${now > 0 ? `<path class="mark" d="M${at(now, 5)}L${at(now, 12)}"/>` : ""}${wanted === undefined || wanted === now ? "" : `<circle class="goal" cx="${at(wanted, 20).split(" ")[0]}" cy="${at(wanted, 20).split(" ")[1]}" r="4.5"/>`}</svg>`;
};

/** What to do with the vents, in a few words: which one, and whether it is only a touch. */
export const order = (t, action, now, to) => {
  const moved = [0, 1].filter((i) => Math.abs(now[i] - to[i]) > 0.001);
  if (moved.length !== 1 || !t[`${action}One`]) return t[action];
  return t[`${action}One`][moved[0] * 2 + (Math.abs(now[moved[0]] - to[moved[0]]) > 0.07 ? 1 : 0)];
};

export class BbqPilotCard extends Base {
  static getStubConfig() {
    return {};
  }

  static getConfigForm() {
    const t = TEXT[globalThis.document?.documentElement?.lang?.startsWith("it") ? "it" : "en"];
    return {
      schema: [
        { name: "title", selector: { text: {} } },
        { name: "entry", selector: { config_entry: { integration: DOMAIN } } },
        { name: "diary", default: true, selector: { boolean: {} } },
        { name: "master_touch", default: false, selector: { boolean: {} } },
      ],
      computeLabel: (field) => ({ diary: t.showDiary, master_touch: t.masterTouch }[field.name] ?? t[field.name]),
    };
  }

  setConfig(config) {
    if (config.entry !== this._config?.entry) this._leave();
    this._config = config;
    if (!this.shadowRoot) {
      const root = this.attachShadow({ mode: "open" });
      root.innerHTML = `<style>${STYLE}</style><ha-card><div class="in"></div></ha-card>`;
      root.addEventListener("click", (event) => this._click(event));
      root.addEventListener("input", (event) => (event.target.dataset?.name ? (this._name = event.target.value) : event.target.dataset?.note && (this._note = event.target.value)));
      root.addEventListener("keydown", (event) => event.key === "Enter" && event.target.dataset?.name && this._keep(event.target.dataset.name, this._name?.trim()));
      root.addEventListener("change", (event) => this._change(event));
      root.addEventListener("focusout", () => setTimeout(() => this._late && this._draw()));
      root.addEventListener("pointermove", (event) => this._point(event));
      root.addEventListener("pointerdown", (event) => this._point(event));
      root.addEventListener("pointerleave", () => this._point(null));
    }
    this._join();
    this._draw();
  }

  set hass(hass) {
    const first = !this._hass, changed = first || hass.connection !== this._hass.connection;
    // The names of cuts and positions arrive after the page
    const look = first || ["themes", "locale", "formatEntityState"].some((key) => hass[key] !== this._hass[key]);
    this._hass = hass;
    if (changed) this._leave();
    this._join();
    if (look) this._draw();
  }

  getCardSize() {
    return 14;
  }

  getGridOptions() {
    return { columns: "full", min_columns: 6 };
  }

  connectedCallback() {
    this._join();
    this._seen = new ResizeObserver(([entry]) => {
      const width = Math.round(entry.contentRect.width);
      if (width && width !== this._width) {
        this._width = width;
        this._draw();
      }
    });
    this._seen.observe(this);
    // The time goes on also between a reading and the next one
    this._clock = setInterval(() => this._draw(), 30_000);
  }

  disconnectedCallback() {
    this._leave();
    this._seen?.disconnect();
    clearInterval(this._clock);
  }

  async _join() {
    if (!this.isConnected || !this._hass || !this._config || this._joined) return;
    const token = (this._joined = {});
    try {
      const stop = await this._hass.connection.subscribeMessage(
        (data) => {
          if (this._joined !== token) return;
          this._data = data;
          this._problem = undefined;
          this._draw();
        },
        { type: `${DOMAIN}/subscribe`, ...(this._config.entry ? { entry_id: this._config.entry } : {}) },
      );
      if (this._joined === token) this._stop = stop;
      else stop();
    } catch {
      if (this._joined !== token) return;
      // Home Assistant may still be starting
      this._problem = "missing";
      this._draw();
      setTimeout(() => this._joined === token && ((this._joined = undefined), this._join()), 15_000);
    }
  }

  _leave() {
    this._stop?.();
    this._stop = this._joined = undefined;
  }

  get _t() {
    return TEXT[language(this._hass)];
  }

  _time(seconds) {
    const { locale, config } = this._hass, format = locale?.time_format;
    return new Date(seconds * 1000).toLocaleTimeString(language(this._hass), {
      hour: "2-digit", minute: "2-digit", ...(format === "12" ? { hour12: true } : format === "24" ? { hourCycle: "h23" } : {}),
      ...(locale?.time_zone === "server" && config?.time_zone ? { timeZone: config.time_zone } : {}),
    });
  }

  /** The name of an option, as Home Assistant translates it. */
  _option(key, value) {
    const state = this._hass.states[this._data.entities[key]];
    return state ? this._hass.formatEntityState(state, value) : value;
  }

  _position(which, value) {
    // Same rounding as in Python: halves go to the even number
    const scaled = value * 100, low = Math.floor(scaled), name = scaled - low === 0.5 ? low + (low % 2) : Math.round(scaled);
    return [String(name), this._option(which.startsWith("burner_") ? which : `${which}_vent`, String(name))];
  }

  /** How many degrees: always Celsius inside, as the user wants outside. */
  _deg(value, digits = 0) {
    if (value === null || value === undefined) return "–";
    const shown = this._fahrenheit ? value * 1.8 + 32 : value;
    return shown.toLocaleString(language(this._hass), { minimumFractionDigits: digits, maximumFractionDigits: digits });
  }

  /** Degrees an hour, with the sign. */
  _pace(value) {
    const shown = this._fahrenheit ? value * 1.8 : value, digits = Math.abs(shown) < 9.95 ? 1 : 0;
    return `${shown.toLocaleString(language(this._hass), { minimumFractionDigits: digits, maximumFractionDigits: digits, signDisplay: "exceptZero" })}°${this._t.perHour}`;
  }

  get _fahrenheit() {
    return this._hass.config?.unit_system?.temperature === "°F";
  }

  // Drawing

  _draw() {
    const box = this.shadowRoot?.querySelector(".in");
    if (!box || !this._hass) return;
    // A list that is open would close
    if (this.shadowRoot.activeElement?.matches("select,input,textarea")) {
      this._late = true;
      return;
    }
    this._late = false;
    this.toggleAttribute("dark", Boolean(this._hass.themes?.darkMode));
    const t = this._t, d = this._data;
    if (!d) {
      box.innerHTML = `<p class="soft">${this._problem ? t[this._problem] : t.loading}</p>`;
      return;
    }
    const focus = this.shadowRoot.activeElement?.dataset?.do, open = this.shadowRoot.querySelector("details")?.open;
    this._plots = [];
    const page = this._opened && d.diary.find((cook) => cook.id === this._opened);
    if (page) {
      box.innerHTML = this._past(t, d, page);
      if (focus) this.shadowRoot.querySelector(`[data-do="${CSS.escape(focus)}"]`)?.focus();
      return;
    }
    const grill = this._grill(t, d), chart = this._chart(t, d);
    box.innerHTML = `${this._head(t, d)}<div class="left"><div class="col"><section class="${this._vent ? "pick" : ""}">${grill}</section></div><div class="col${d.running ? " busy" : ""}">${chart ? `<section>${chart}</section>` : ""}<section class="last">${this._probes(t, d)}</section>${this._diary(t, d, open)}</div></div><div class="col"><section class="${d.meats.length > 1 ? "many" : ""}${d.meats.some((m) => m.place === this._editing) ? " edit" : ""}">${this._meats(t, d)}</section></div>`;
    if (focus) this.shadowRoot.querySelector(`[data-do="${CSS.escape(focus)}"]`)?.focus();
  }

  _head(t, d) {
    const now = Date.now() / 1000, sure = d.meats.some((m) => !m.since && m.in_oven && !m.removed) ? t.sureAll : t.sure;
    return `<div class="head all"><div><h2>${escape(this._config.title || d.name)}</h2>${d.running ? `<div class="soft">${fill(t.since, { t: lasts(now - d.begun) })}</div>` : ""}</div>${
      d.running ? this._twice("end", t.end, sure) : `<button data-do="start" class="main">${t.start}</button>`
    }</div>${this._error ? `<p class="err full" role="alert">${escape(this._error)}</p>` : ""}`;
  }

  _advice(t, d) {
    const a = d.advice, moves = a && a.vents.some((value, i) => value !== d.vents[i]), kind = d.control ?? "vents";
    let key = "ready", more = "";
    if (d.running) {
      if (a) {
        key = a.action;
        if (moves && a.leaves_in) more = ` ${fill(t.leaves, { n: a.leaves_in })}`;
      } else key = "reading";
    }
    const hasProbe = d.probes.some((p) => p.job === "pit");
    if (d.idle) return `<div class="say"><div><strong>${t.idle}</strong><div>${t.idleText}</div></div>${this._twice("next", t.next, t.sureNext, "main")}</div>`;
    if (d.running && !hasProbe) return `<div class="say">${kind === "vents" ? t.noProbe : t.noProbeOther}</div>`;
    const own = { burners: "Gas", thermostat: "Set" }[kind] ?? "", other = kind === "vents" ? "" : "Other";
    const text = fill(["open", "close", "raise", "lower"].includes(key) ? t.moveText : (own ? t[`${key}${own}Text`] : undefined) ?? (other ? t[`${key}Other`] : undefined) ?? t[`${key}Text`], { soon: this._deg(a?.soon), then: this._deg(a?.then) });
    return `<div class="say ${TONE[key] ?? ""}" aria-live="polite"><div><strong>${a ? (kind === "vents" ? order(t, key, d.vents, a.vents) : t[`${key}${own}`] ?? t[key]) : t[key]}</strong><div>${text}${more}</div></div>${moves && d.entities.followed ? `<button class="main" data-do="followed">${t[`done${own}`]}</button>` : ""}</div>`;
  }

  _grill(t, d) {
    const a = d.advice, kind = d.control ?? "vents", names = d.controls ?? ["bottom", "top"], label = (which) => (which.startsWith("burner_") ? fill(t.burner, { n: which.split("_")[1] }) : t[which]);
    if (kind === "thermostat") return this._set(t, d);
    const real = kind === "vents" && this._config.master_touch === true, draw = kind === "burners" ? () => knob : real ? (which) => (which === "top" ? discVent : leverVent) : () => vent;
    const vents = names.map((which, i) => {
      const [, name] = this._position(which, d.vents[i]), to = a && a.vents[i] !== d.vents[i] ? this._position(which, a.vents[i])[1] : null;
      return `<button class="vent${to ? " move" : ""}${this._vent === which ? " pick" : ""}" data-do="vent:${which}" aria-expanded="${this._vent === which}">${draw(which)(d.vents[i], a?.vents[i])}<span><span class="small soft">${label(which)}</span><b>${
        to ? `${escape(name)} → ${escape(to)}` : escape(name)
      }</b>${real ? `<span class="small soft place">${(which === "top" ? sliver : leverAt)(t, to ? a.vents[i] : d.vents[i])}</span>` : ""}</span></button>`;
    }).join("");
    const which = this._vent, i = names.indexOf(which);
    const pick = which ? `<div class="field"><span>${label(which)}: ${t.where}</span><div class="chips">${d.positions[i].map((value) => {
      const [key, name] = this._position(which, value);
      return `<button data-do="move:${which}:${key}" aria-pressed="${value === d.vents[i]}">${escape(name)}</button>`;
    }).join("")}</div><div class="chips">${[["now", t.movedNow], ["was", t.already]].map(([key, text]) => `<button data-do="when:${key}" aria-pressed="${Boolean(this._was) === (key === "was")}">${text}</button>`).join("")}</div>${this._was ? `<span>${t.alreadyText}</span>` : ""}</div>` : "";
    return `${this._facts(t, d)}
      ${this._advice(t, d)}${vents ? `<div class="vents${real ? " real" : ""}">${vents}</div>` : ""}${pick}${d.strategies.length ? `<label class="field way"><span>${t.strategy}</span><select data-pick="strategy:all">${d.strategies.map((key) => `<option value="${key}"${key === d.strategy ? " selected" : ""}>${escape(this._option("strategy", key))}</option>`).join("")}</select>${a && !a.fits ? `<span>${fill(t.unfit, { n: this._deg(d.target) })}</span>` : ""}</label>` : ""}${d.layouts?.length ? `<label class="field way"><span>${t.charcoal}</span><select data-pick="charcoal:all">${d.layouts.map((key) => `<option value="${key}"${key === d.charcoal ? " selected" : ""}>${escape(this._option("charcoal", key))}</option>`).join("")}</select></label>` : ""}`;
  }

  /** A grill with a thermostat: what it is set to, and what it should be. */
  _set(t, d) {
    const a = d.advice, to = a && a.vents[0] !== d.vents[0] ? ` → ${this._deg(a.vents[0])}°` : "";
    return `${this._facts(t, d)}${this._advice(t, d)}<div class="line"><span class="grow">${t.setpoint}</span>${d.entities.setpoint ? this._stepper("setpoint", d.vents[0], 5) : `<b>${this._deg(d.vents[0])}°</b>`}${to ? `<b>${to}</b>` : ""}</div>`;
  }

  _facts(t, d) {
    const a = d.advice, fact = (label, value) => `<div class="fact">${label}<b>${value}</b></div>`;
    return `<div class="big"><div class="huge">${this._deg(d.temperature)}°</div>${a ? fact(t.inHalf, `${this._deg(a.soon)}°`) : ""}${d.running && d.outside !== undefined ? fact(t.outside, `${this._deg(d.outside)}°`) : ""}</div>
      <div class="line"><span class="grow">${t.aim}</span>${this._stepper("target", d.target, 5)}</div>`;
  }

  _chart(t, d) {
    return d.air?.length > 1 ? this._plot({ label: t.chartGrill, past: d.air, next: d.advice?.curve ?? [], aim: d.target, band: d.band, kind: "pit", moves: d.moves }) : "";
  }

  _stepper(what, value, step, unit = "°") {
    const t = this._t;
    return `<span class="step"><button data-do="step:${what}:${-step}" aria-label="${t.less}">−</button><b>${unit === "°" ? this._deg(value) : value}${unit}</b><button data-do="step:${what}:${step}" aria-label="${t.more}">+</button></span>`;
  }

  _meats(t, d) {
    const free = d.places.find((place) => !d.meats.some((m) => m.place === place));
    // With everything in the oven, more meat is for a new cook
    const adding = this._adding && free && !d.idle, before = d.meats.filter((m) => m.since);
    return `<div class="head"><h3>${t.meats}</h3>${free && !adding && !d.idle ? `<button data-do="add">${t.add}</button>` : ""}</div>${
      adding ? `<div class="meat"><label class="field"><span>${t.choose}</span>${this._cuts(d, free, null)}</label></div>` : ""
    }${d.meats.filter((m) => !m.since).map((m) => this._meat(t, d, m)).join("")}${d.meats.length > before.length || adding ? "" : `<p class="soft">${free ? t.none : t.full}</p>`}${
      before.length ? `<h3>${t.before}</h3>${before.map((m) => this._meat(t, d, m)).join("")}` : ""
    }`;
  }

  _cuts(d, place, chosen) {
    const t = this._t, groups = {};
    for (const [key, [style, animal]] of Object.entries(d.cuts)) (groups[key === "custom" ? "other" : `${t[STYLES[style]]}: ${t[animal]}`] ??= []).push(key);
    if (chosen && !d.cuts[chosen] && !d.own_cuts?.includes(chosen)) (groups[t.mine] ??= []).push(chosen);
    const mine = [...(d.own_cuts ?? []), ...(groups[t.mine] ?? [])];
    delete groups[t.mine];
    const option = (key) => `<option value="${escape(key)}"${key === chosen ? " selected" : ""}>${escape(this._option(`${place}_cut`, key))}</option>`;
    return `<select data-pick="cut:${place}">${chosen ? "" : `<option value="" selected disabled>${t.choose}…</option>`}${mine.length ? `<optgroup label="${t.mine}">${mine.map(option).join("")}</optgroup>` : ""}${Object.entries(groups).map(([name, keys]) => (name === "other" ? keys.map(option).join("") : `<optgroup label="${escape(name)}">${keys.map(option).join("")}</optgroup>`)).join("")}</select>`;
  }

  _meat(t, d, m) {
    const number = m.place.split("_")[1], probed = d.probes.some((p) => p.job === m.place), editing = this._editing === m.place;
    // It is from the cook before: the grill may be off, or used for something else
    const going = d.running || m.since, taken = m.since && d.running, back = (what, text, sure) => (taken ? `<button data-do="taken:${m.place}" aria-expanded="${this._taken === m.place}">${text}</button>` : this._twice(what, text, sure));
    const now = Date.now() / 1000, notes = [];
    let big = "";
    const deg = `<div><div class="small soft">${t.core}</div><div class="deg">${this._deg(m.core)}°<span class="soft"> / ${this._deg(m.target)}°</span></div>${m.pace === undefined ? "" : `<div class="small soft">${this._pace(m.pace)}${m.trend ? `, ${t[m.trend]}` : ""}</div>`}</div>`;
    if (m.removed) {
      const how = m.wrap_rest ? t.wrapped : t.covered;
      big = `<div><div class="small soft">${fill(t.serve, { t: "" }).trim()}</div><div class="when">${this._time(m.serve_at)}</div></div>`;
      notes.push(fill(t.rests, { a: m.rest[0], b: m.rest[1], how }), `${fill(t.highest, { n: this._deg(m.highest) })}${m.peak ? `, ${t.expected} ${this._deg(m.peak)}°` : ""}`);
    } else if (m.remove_at) {
      const left = m.remove_at - now;
      big = `<div><div class="small soft">${t.takeOff}</div><div class="when">${this._time(m.remove_at)}</div></div>`;
      const range = m.earliest && m.latest && m.latest - m.earliest > 240 ? fill(t.between, { a: this._time(m.earliest), b: this._time(m.latest) }) : "";
      notes.push([left < 60 ? "" : lasts(left), range].filter(Boolean).join(", "), `${fill(t.at, { n: this._deg(m.remove_temperature) })}${m.peak - m.remove_temperature > 1 ? `, ${fill(t.peak, { n: this._deg(m.peak) })}` : ""}. ${fill(t.serve, { t: this._time(m.serve_at) })}`);
      if (m.phase === "stalled") notes.push(t.stallText);
      if (!m.in_oven && !d.probes.some((p) => p.job === "pit")) notes.push(t.guessed);
    } else if (going) notes.push(!probed ? t.noMeatProbe : m.phase === "waiting" ? t.waiting : m.remove_temperature ? (m.in_oven ? t.neverOven : t.never) : t.estimating);
    else if (!probed) notes.push(t.noMeatProbe);
    if (m.thin) notes.push(t.indicative);
    const done = going && !m.thin && (m.removed || m.phase === "remove");
    if (done) notes.push(t.tryIt);
    const tone = TONE[m.phase] ?? "";
    return `<article class="meat${editing ? " on" : ""}"><div class="head"><div><h3>${escape(this._option(`${m.place}_cut`, m.cut))}</h3><div class="small"><span class="soft">${fill(t.meat, { n: number })}${going && !m.removed ? `, ${m.in_oven ? fill(t.inOven, { n: this._deg(m.oven) }) : fill(t.advised, { n: this._deg(m.grill) })}` : ""}</span>${m.phase ? ` <span class="tag ${tone}">${t[PHASE[m.phase]]}</span>` : ""}</div></div><button class="plain" data-do="edit:${m.place}" aria-expanded="${editing}">${editing ? t.close_ : t.edit}</button></div>
      ${m.removed || going ? "" : `<div class="line small"><span class="grow">${fill(t.advised, { n: this._deg(m.grill) })}</span>${m.grill === d.target ? "" : `<button data-do="heat:${m.grill}">${fill(t.set, { n: this._deg(m.grill) })}</button>`}</div>`}
      <div class="pair">${big}${deg}</div>${notes.length ? `<div class="small">${notes.map((n) => `<div>${n}</div>`).join("")}</div>` : ""}
      ${m.history?.length > 1 ? this._plot({ label: t.chartMeat, past: m.history, next: m.curve ?? [], aim: m.target, kind: "core", low: true }) : ""}
      ${going && m.history?.length ? `<div class="line">${m.removed ? (m.in_oven ? this._twice(`mark:${m.place}:removed:off`, t.backOven, t.sureBack) : back(`mark:${m.place}:removed:off`, t.back, t.sureBack)) : `${this._twice(`mark:${m.place}:removed:on`, t.took, t.sureTook, m.phase === "remove" ? "main" : "")}${m.wrap_rest || m.wrapped ? this._twice(`mark:${m.place}:wrapped:${m.wrapped ? "off" : "on"}`, m.wrapped ? t.unwrap : t.wrap, m.wrapped ? t.sureUnwrap : t.sureWrap) : ""}${done ? "" : this._twice(`told:${m.place}:moved`, t.moved, t.sureMoved)}`}${done && (m.in_oven || !taken) ? this._twice(`told:${m.place}:behind`, t.behind, t.sureBehind) : ""}${m.in_oven ? (m.removed ? "" : back(`mark:${m.place}:in_oven:off`, t.toGrill, t.sureGrill)) : `<button data-do="ovens:${m.place}" aria-expanded="${this._oven === m.place}">${t.toOven}</button>`}</div>` : ""}
      ${taken && this._taken === m.place ? `<div class="small" role="status">${t.taken_}</div>` : ""}${this._inOven(t, d, m)}
      ${going && !m.removed && !m.placed && !m.in_oven && !(m.core > 40) ? `<div class="line">${this._twice(`told:${m.place}:placed`, t.placed, t.surePlaced)}</div>` : ""}
      ${m.since ? `<div class="line">${this._twice(`over:${m.place}`, t.over, t.sureOver, m.phase === "ready" ? "main" : "")}</div>` : ""}${editing ? this._form(t, d, m) : ""}</article>`;
  }

  /** A button that has to be tapped twice: a wrong tap would change the cook. */
  _twice(what, text, again, look = "") {
    const sure = this._sure === what;
    return `<button class="${sure ? "sure" : look}" data-do="${what}">${sure ? again : text}</button>`;
  }

  /** How hot the oven is, and before that how the meat goes in. */
  _inOven(t, d, m) {
    const asked = this._oven === m.place && !m.in_oven;
    if (!(d.running || m.since) || (m.removed && !asked) || !(m.in_oven || asked)) return "";
    const heat = `<div class="line"><span class="grow">${t.oven}</span>${this._stepper(`${m.place}_oven`, m.oven, 5)}</div>`;
    return asked ? `<div class="field">${heat}<span>${t.ovenAsk}</span><div class="chips"><button data-do="oven:${m.place}:wrapped">${t.ovenWrapped}</button><button data-do="oven:${m.place}:open">${t.ovenOpen}</button></div></div>` : heat;
  }

  _form(t, d, m) {
    return `<div class="form"><label><span>${t.choose}</span>${this._cuts(d, m.place, m.cut)}</label>
      <div class="field"><span>${t.doneness}</span><div class="chips">${Object.entries(m.doneness).map(([key, value]) => `<button data-do="done:${m.place}:${key}" aria-pressed="${value === m.target}">${escape(this._option(`${m.place}_doneness`, key))} ${this._deg(value)}°</button>`).join("")}</div>${m.target < m.safe ? `<span>${fill(t.safe, { n: this._deg(m.safe) })}</span>` : ""}</div>
      <div class="line"><span class="grow">${t.core}</span>${this._stepper(`${m.place}_meat_target`, m.target, 1)}</div>
      <div class="line"><span class="grow">${t.size}</span>${this._stepper(`${m.place}_size`, m.size, 5, " mm")}</div>
      ${this._keepForm(t, d, m)}${m.since ? "" : `<button data-do="drop:${m.place}">${t.remove}</button>`}</div>`;
  }

  /** Keep the cut with these numbers, to choose it again. */
  _keepForm(t, d, m) {
    const own = d.own_cuts?.includes(m.cut), said = this._kept === m.place ? ` <b role="status">${t.kept}</b>` : "";
    return `<div class="field"><span>${t.keepAs}: ${fill(t.keepText, { core: this._deg(m.target), size: m.size, grill: this._deg(d.target) })}${said}</span>${own && this._hass?.user?.is_admin !== false ? `<button data-do="keep:${m.place}:same">${fill(t.update, { n: escape(m.cut) })}</button>` : ""}<div class="keep"><input data-name="${m.place}" maxlength="60" placeholder="${t.nameOf}" aria-label="${t.nameOf}" value="${escape(this._name ?? "")}"><button data-do="keep:${m.place}">${t.keep}</button></div>${this._refused?.[0] === m.place ? `<p class="err" role="alert">${escape(this._refused[1])}</p>` : ""}</div>`;
  }

  _probes(t, d) {
    const jobs = ["off", "pit", ...d.places];
    const name = (job) => {
      if (job === "off" || job === "pit") return t[job];
      const meat = d.meats.find((m) => m.place === job), label = fill(t.meat, { n: job.split("_")[1] });
      return meat ? `${label}: ${this._option(`${job}_cut`, meat.cut)}` : label;
    };
    const names = short(d.probes.map((p) => p.name));
    return `<h3>${t.probes}</h3>${d.probes.map((p, i) => `<div class="probe"><span class="n">${escape(names[i])}${p.problem ? `<small class="bad">${t[p.problem]}</small>` : ""}</span><span class="v">${p.value === null ? `<span class="soft" role="img" aria-label="${t.noReading}" title="${t.noReading}">–°</span>` : `${this._deg(p.value)}°`}</span><select aria-label="${escape(p.name)}" data-pick="probe:${escape(p.probe)}">${jobs.map((job) => `<option value="${job}"${job === p.job ? " selected" : ""}>${escape(name(job))}</option>`).join("")}</select></div>`).join("")}`;
  }

  _diary(t, d, open) {
    if (this._config.diary === false || !d.diary.length) return "";
    return `<details class="full diary"${open ? " open" : ""}><summary>${t.diary}</summary>${d.running && !d.diary[0].oven ? "" : `<button data-do="resume">${t.resume}</button>`}<div class="pages">${d.diary.map((page) =>
      `<button class="page" data-do="open:${page.id}"><b>${this._what(t, page)}</b>${page.stars ? ` ${this._stars(t, page.stars)}` : ""}<div class="small soft">${this._sum(t, page)}</div></button>`).join("")}</div></details>`;
  }

  _what(t, page) {
    return page.meats.map((m) => `${escape(this._option("meat_1_cut", m.cut))} ${this._deg(m.highest)}°`).join(", ") || t.grill;
  }

  _stars(t, count) {
    return `<span class="stars" role="img" aria-label="${fill(t.star, { n: count })}">${"★".repeat(count)}</span>`;
  }

  /** A cook in a few words. */
  _sum(t, page) {
    const day = new Date(page.begun).toLocaleDateString(language(this._hass), { day: "numeric", month: "long", year: "numeric" });
    const facts = [lasts((new Date(page.ended) - new Date(page.begun)) / 1000), page.average === null ? "" : `${t.average} ${this._deg(page.average)}° (${t.target} ${this._deg(page.target)}°)`, page.in_range === null ? "" : `${page.in_range}% ${t.inRange}`, `${page.moves} ${t.moves}`];
    const ways = (page.strategies ?? []).map((way) => `${escape(this._option("strategy", way.strategy))}: ${lasts(way.minutes * 60)}${way.in_range === null ? "" : `, ${way.in_range}% ${t.inRange}`}, ${way.moves} ${t.moves}`);
    return `${day}: ${facts.filter(Boolean).join(", ")}${ways.map((way) => `<br>${way}`).join("")}`;
  }

  /** A cook of the diary, drawn as when it was going on. */
  _past(t, d, page) {
    const story = this._story, fact = (label, value) => `<div class="fact">${label}<b>${value}</b></div>`;
    const facts = `<div class="big">${fact(t.ended, lasts((new Date(page.ended) - new Date(page.begun)) / 1000))}${page.average === null ? "" : fact(`${t.grill}, ${t.average}`, `${this._deg(page.average)}°`)}${page.in_range === null ? "" : fact(t.inRange, `${page.in_range}%`)}${page.outside === undefined ? "" : fact(t.outside, `${this._deg(page.outside)}°`)}</div>`;
    let left = "", list = "", right = "";
    if (story === "loading") left = `<p class="soft">${t.loading}</p>`;
    else if (!story?.air) left = `<p class="soft">${story === "gone" ? t.noLog : escape(story ?? "")}</p>`;
    else {
      const lids = story.marks.filter(([, kind]) => kind === "lid").map(([time]) => time), moves = settled(story.vents).slice(1).filter(([, , was]) => !was).map(([time]) => time);
      const sign = (path, text) => `<span><svg viewBox="0 0 8 8" aria-hidden="true">${path}</svg>${text}</span>`;
      if (story.air.length > 1) left = `<div>${this._plot({ label: t.chartGrillDone, past: story.air, next: [], aim: story.aims.at(-1)[1], aims: story.aims, band: story.band, kind: "pit", moves, lids })}<div class="signs small soft">${moves.length ? sign('<path class="moved" d="M4 1l4 6h-8z"/>', t.movedSign) : ""}${lids.length ? sign('<rect class="opened" x="1" y="1" width="6" height="6"/>', t.lidSign) : ""}</div></div>`;
      list = `<h3>${t.events}</h3><ol class="log">${this._events(t, d, story).map(([time, text]) => `<li><time>${this._time(time)}</time><span>${text}</span></li>`).join("")}</ol>`;
      right = story.meats.map((m) => `<article class="meat"><div><h3>${escape(this._option("meat_1_cut", m.cut))}</h3><div class="small soft">${fill(t.onGrill, { t: lasts((m.removed ?? m.history.at(-1)[0]) - m.history[0][0]), n: this._deg(m.highest) })}, ${t.target} ${this._deg(m.target)}°, ${m.size} mm</div></div>${
        m.history.length > 1 ? this._plot({ label: t.chartMeatDone, past: m.history, next: [], aim: m.target, kind: "core", low: true, lines: [m.wrapped, m.removed, ...story.marks.filter(([, kind, place]) => kind === "oven" && place === m.place).map(([time]) => time)].filter(Boolean) }) : ""}${m.paces?.length > 1 ? `<div class="small soft">${t.chartPace}</div>${this._plot({ label: t.chartPace, past: m.paces, next: [], aims: [], kind: "core", low: true, pace: true, lines: [m.wrapped].filter(Boolean) })}` : ""}</article>`).join("");
    }
    const stars = page.stars ?? 0, said = this._noted === page.id ? ` <b role="status">${t.kept}</b>` : "";
    return `<div class="head all"><div><h2>${this._what(t, page)}</h2><div class="soft">${this._sum(t, page)}</div></div><button data-do="shut">${t.backTo}</button></div>${this._error ? `<p class="err full" role="alert">${escape(this._error)}</p>` : ""}
      <div class="left"><div class="col"><section>${facts}${left}</section></div>${list ? `<div class="col"><section class="last">${list}</section></div>` : ""}</div>
      <div class="col"><section>${right}<div class="field"><span>${t.how}</span><div class="rate">${[1, 2, 3, 4, 5].map((n) => `<button data-do="star:${n}" aria-label="${fill(t.star, { n })}" aria-pressed="${n === stars}">${n <= stars ? "★" : "☆"}</button>`).join("")}</div></div>
      <label class="field"><span>${t.note}${said}</span><textarea data-note="1" maxlength="1000" placeholder="${t.noteHint}">${escape(this._note ?? page.note ?? "")}</textarea></label><button data-do="note">${t.save}</button>${this._twice("erase", t.erase, t.sureErase)}</section></div>`;
  }

  /** What was done, in order, in words. */
  _events(t, d, story) {
    const names = d.controls ?? ["bottom", "top"], result = [], said = { lid: "lidOpened", wrap: "wrapAt", unwrap: "unwrapAt", remove: "removeAt", back: "backAt", placed: "placedAt", moved: "movedAt", behind: "behindAt", oven: "ovenAt", grill: "grillAt" };
    settled(story.aims).slice(1).forEach(([time, value]) => result.push([time, fill(t.aimTo, { n: this._deg(value) })]));
    let before = story.vents[0][1];
    for (const [time, now, was] of settled(story.vents).slice(1)) {
      names.forEach((which, i) => {
        if (now[i] === before[i]) return;
        const label = which === "setpoint" ? t.setpoint : which.startsWith("burner_") ? fill(t.burner, { n: which.split("_")[1] }) : t[which];
        const name = (value) => (which === "setpoint" ? `${this._deg(value)}°` : escape(this._position(which, value)[1]));
        result.push([time, fill(was ? t.wasAt : t.setTo, { which: label, to: was ? name(now[i]) : `${name(before[i])} → ${name(now[i])}` })]);
      });
      before = now;
    }
    for (const [time, kind, place, degrees] of story.marks) {
      const meat = story.meats.find((m) => m.place === place), core = meat?.history.filter((p) => p[0] <= time).at(-1);
      const text = fill(t[said[kind]], { n: this._deg(degrees), at: core ? fill(t.atCore, { n: this._deg(core[1]) }) : "" });
      result.push([time, meat ? `${escape(this._option("meat_1_cut", meat.cut))}: ${text}` : text]);
    }
    return result.sort((a, b) => a[0] - b[0]);
  }

  _plot({ label, past, next, aim, band, kind, low, moves = [], aims, lids = [], lines = [], pace }) {
    // Degrees an hour have no 32 to add
    const shown = (v) => (this._fahrenheit ? v * 1.8 + (pace ? 0 : 32) : v);
    const width = Math.max(240, Math.round(this._plotWidth(low))), height = low ? 130 : this._width >= 1100 ? 200 : this._width >= 760 ? 220 : 180;
    const left = 34, right = 10, top = 10, bottom = 22, last = past.at(-1), all = [...past, ...next];
    const from = past[0][0], to = Math.max(all.at(-1)[0], from + 600);
    const y = axis([...all.map((p) => p[1]), ...(aims ?? [[0, aim]]).flatMap(([, v]) => [v - (band ?? 0), v + (band ?? 0)]), ...(pace ? [0] : [])].map(shown));
    const X = (time) => left + ((time - from) / (to - from)) * (width - left - right), raw = (v) => top + ((y.to - v) / (y.to - y.from)) * (height - top - bottom), Y = (v) => raw(shown(v));
    const path = (line) => line.map(([time, v], i) => `${i ? "L" : "M"}${X(time).toFixed(1)} ${Y(v).toFixed(1)}`).join("");
    const id = this._plots.push({ all, X, Y, last: last[0], width, pace }) - 1;
    // The target may have been changed on the way
    const steps = settled(aims ?? [[from, aim]]).filter(([time], i, all) => i === all.length - 1 || all[i + 1][0] > from);
    const spans = steps.map(([time, v], i) => [i ? +X(time).toFixed(1) : left, i < steps.length - 1 ? +X(Math.min(to, steps[i + 1][0])).toFixed(1) : width - right, v]);
    const marks = hours(from, to, width < 420 ? 4 : 7).filter((time) => X(time) > left + 14 && X(time) < width - 24);
    return `<div class="plot${low ? " low" : ""}" data-plot="${id}"><svg viewBox="0 0 ${width} ${height}" role="img" aria-label="${label}">
      ${band ? spans.map(([a, b, v]) => `<rect class="zone" x="${a}" width="${(b - a).toFixed(1)}" y="${Y(v + band).toFixed(1)}" height="${(Y(v - band) - Y(v + band)).toFixed(1)}"/>`).join("") : ""}
      ${y.steps.map((v) => `<line class="rule" x1="${left}" x2="${width - right}" y1="${raw(v)}" y2="${raw(v)}"/><text x="${left - 6}" y="${raw(v) + 4}" text-anchor="end">${v}°</text>`).join("")}
      ${marks.map((time) => `<text x="${X(time).toFixed(1)}" y="${height - 5}" text-anchor="middle">${this._time(time)}</text>`).join("")}
      ${spans.map(([a, b, v]) => `<line class="aim" x1="${a}" x2="${b}" y1="${Y(v)}" y2="${Y(v)}"/>`).join("")}
      ${lines.map((time) => `<line class="event" x1="${X(time).toFixed(1)}" x2="${X(time).toFixed(1)}" y1="${top}" y2="${height - bottom}"/>`).join("")}
      ${next.length ? `<line class="now" x1="${X(last[0])}" x2="${X(last[0])}" y1="${top}" y2="${height - bottom}"/>` : ""}
      ${moves.filter((time) => time >= from).map((time) => `<path class="moved" d="M${X(time).toFixed(1)} ${height - bottom - 6}l4 6h-8z"/>`).join("")}${lids.map((time) => `<rect class="opened" x="${(X(time) - 3).toFixed(1)}" y="${top}" width="6" height="6"/>`).join("")}
      <path class="past ${kind}" d="${path(past)}"/>${next.length ? `<path class="next ${kind}" d="${path([last, ...next.filter((p) => p[0] > last[0])])}"/>` : ""}
      <circle class="dot ${kind}" cx="${X(last[0])}" cy="${Y(last[1])}" r="5"/></svg></div>`;
  }

  /** As the columns of the style: the chart of a meat is inside its box. */
  _plotWidth(inside) {
    const width = this._width || this.clientWidth || 360;
    return (width >= 1100 ? (width - 96) / 3 : width >= 760 ? (width - 80) / 2 : width - 32) - (inside ? 32 : 0);
  }

  // Acting

  _point(event) {
    const box = event?.composedPath?.().find((el) => el?.dataset?.plot !== undefined);
    this.shadowRoot.querySelectorAll(".tip").forEach((el) => el.remove());
    if (!box) return;
    const plot = this._plots[+box.dataset.plot], rect = box.getBoundingClientRect(), x = ((event.clientX - rect.left) / rect.width) * plot.width;
    const [time, value] = plot.all.reduce((best, p) => (Math.abs(plot.X(p[0]) - x) < Math.abs(plot.X(best[0]) - x) ? p : best));
    const tip = document.createElement("div");
    tip.className = "tip";
    tip.textContent = `${this._time(time)}: ${plot.pace ? this._pace(value) : `${this._deg(value)}°`}${time > plot.last ? ` ${this._t.expected}` : ""}`;
    box.append(tip);
    const half = tip.offsetWidth / 2;
    tip.style.left = `${Math.min(rect.width - half, Math.max(half, (plot.X(time) / plot.width) * rect.width))}px`;
  }

  async _call(domain, service, key, data = {}) {
    this._error = undefined;
    try {
      await this._hass.callService(domain, service, { entity_id: this._data.entities[key], ...data });
    } catch (error) {
      this._error = fill(this._t.failed, { e: error?.message ?? error });
      this._draw();
    }
  }

  _click(event) {
    const button = event.composedPath().find((el) => el?.dataset?.do);
    if (!button) return;
    const [what, ...rest] = button.dataset.do.split(":"), d = this._data;
    if (["end", "mark", "told", "erase", "next", "over"].includes(what)) {
      const again = this._sure === button.dataset.do;
      this._sure = again ? undefined : button.dataset.do;
      clearTimeout(this._unsure);
      if (!again) {
        this._unsure = setTimeout(() => ((this._sure = undefined), this._draw()), 5000);
        this._draw();
        return;
      }
    } else this._sure = undefined;
    this._refused = undefined;
    if (what === "start") this._call("switch", "turn_on", "cook");
    else if (what === "end") this._call("switch", "turn_off", "cook");
    else if (what === "next") this._call("button", "press", "next_cook");
    else if (what === "over") this._call("button", "press", `${rest[0]}_finished`);
    else if (what === "taken") this._taken = this._taken === rest[0] ? undefined : rest[0];
    else if (what === "followed") this._call("button", "press", "followed");
    else if (what === "vent") {
      this._vent = this._vent === rest[0] ? undefined : rest[0];
      this._was = false;
    } else if (what === "when") this._was = rest[0] === "was";
    else if (what === "move") {
      if (this._was) {
        const i = (d.controls ?? ["bottom", "top"]).indexOf(rest[0]);
        this._ws("correct", { control: rest[0], value: d.positions[i].find((value) => this._position(rest[0], value)[0] === rest[1]) });
      } else this._call("select", "select_option", rest[0].startsWith("burner_") ? rest[0] : `${rest[0]}_vent`, { option: rest[1] });
      this._was = false;
      this._vent = undefined;
    } else if (what === "step") this._step(rest[0], +rest[1]);
    else if (what === "heat") this._send("target", (d.target = +rest[0]));
    else if (what === "add") this._adding = true;
    else if (what === "edit") this._editing = this._editing === rest[0] ? undefined : rest[0];
    else if (what === "done") this._call("select", "select_option", `${rest[0]}_doneness`, { option: rest[1] });
    else if (what === "keep") {
      this._keep(rest[0], rest[1] ? d.meats.find((m) => m.place === rest[0]).cut : this._name?.trim());
      return;
    } else if (what === "drop") {
      this._editing = undefined;
      this._call("select", "select_option", `${rest[0]}_cut`, { option: "none" });
    } else if (what === "mark") this._call("switch", `turn_${rest[2]}`, `${rest[0]}_${rest[1]}`);
    else if (what === "told") this._call("button", "press", `${rest[0]}_${rest[1]}`);
    else if (what === "ovens") this._oven = this._oven === rest[0] ? undefined : rest[0];
    else if (what === "oven") {
      const key = `${rest[0]}_oven`;
      clearTimeout(this._later?.[key]);
      this._oven = undefined;
      this._ws("oven", { place: rest[0], degrees: d.meats.find((m) => m.place === rest[0]).oven, wrapped: rest[1] === "wrapped" });
    } else if (what === "resume") this._resume(d);
    else if (what === "open") this._look(rest[0]);
    else if (what === "shut") this._opened = this._story = this._note = undefined;
    else if (what === "star") this._write(d, +rest[0]);
    else if (what === "note") this._write(d);
    else if (what === "erase") {
      this._ws("erase", { cook: this._opened });
      this._opened = this._story = this._note = undefined;
    }
    this._draw();
  }

  /** A command of the integration. Says whether it worked. */
  async _ws(what, data) {
    this._error = undefined;
    try {
      return (await this._hass.callWS({ type: `${DOMAIN}/${what}`, ...data, ...(this._config.entry ? { entry_id: this._config.entry } : {}) })) ?? true;
    } catch (error) {
      this._error = fill(this._t.failed, { e: error?.message ?? error });
      this._draw();
      return false;
    }
  }

  /** Open a cook of the diary. */
  async _look(cook) {
    this._opened = cook;
    this._story = "loading";
    this._note = undefined;
    let story;
    try {
      story = await this._hass.callWS({ type: `${DOMAIN}/cook`, cook, ...(this._config.entry ? { entry_id: this._config.entry } : {}) });
    } catch (error) {
      story = error?.code === "not_found" ? "gone" : fill(this._t.failed, { e: error?.message ?? error });
    }
    if (this._opened !== cook) return;
    this._story = story;
    this._draw();
  }

  /** Keep the notes and the stars. The same star again takes them away. */
  async _write(d, star) {
    const page = d.diary.find((cook) => cook.id === this._opened), now = page.stars ?? 0;
    const note = this._note ?? page.note ?? "", stars = star === undefined ? now : star === now ? 0 : star;
    if (!(await this._ws("note", { cook: page.id, note, stars }))) return;
    this._noted = page.id;
    setTimeout(() => ((this._noted = undefined), this._draw()), 4000);
    this._draw();
  }

  async _keep(place, name) {
    if (!name) return this.shadowRoot.querySelector(`[data-name="${place}"]`)?.focus();
    this.shadowRoot.activeElement?.blur();
    this._refused = this._kept = undefined;
    try {
      await this._hass.callWS({ type: `${DOMAIN}/keep_cut`, place, name, ...(this._config.entry ? { entry_id: this._config.entry } : {}) });
      this._name = undefined;
      this._kept = place;
      setTimeout(() => ((this._kept = undefined), this._draw()), 4000);
    } catch (error) {
      this._refused = [place, this._t[error?.code] ?? fill(this._t.failed, { e: error?.message ?? error })];
    }
    this._draw();
  }

  /** Quick taps are added up, and sent once. */
  _step(what, step) {
    const d = this._data, meat = d.meats.find((m) => what.startsWith(`${m.place}_`));
    const field = !meat ? "target" : what.endsWith("_size") ? "size" : what.endsWith("_oven") ? "oven" : "target", owner = meat ?? d;
    const set = what === "setpoint";
    const [least, most] = set ? [60, 320] : !meat ? [70, 300] : field === "size" ? [8, 200] : field === "oven" ? [60, 300] : [35, 105];
    if (set) {
      d.vents = [Math.min(most, Math.max(least, Math.round(d.vents[0] / Math.abs(step)) * Math.abs(step) + step))];
      this._send(what, d.vents[0]);
      return;
    }
    owner[field] = Math.min(most, Math.max(least, Math.round(owner[field] / Math.abs(step)) * Math.abs(step) + step));
    this._send(what, owner[field], field === "size");
  }

  /** Set a number, a moment later. */
  _send(key, value, size = false) {
    this._later ??= {};
    clearTimeout(this._later[key]);
    // The number helpers speak the unit of the user
    const sent = size || !this._fahrenheit ? value : value * 1.8 + 32;
    this._later[key] = setTimeout(() => this._call("number", "set_value", key, { value: sent }), 700);
  }

  async _resume(d) {
    const entry = this._config.entry ?? this._hass.entities?.[d.entities.cook]?.config_entry_id ?? (await this._hass.callWS({ type: "config/entity_registry/get", entity_id: d.entities.cook }).catch(() => ({}))).config_entry_id;
    try {
      await this._hass.callService(DOMAIN, "resume_cook", { config_entry_id: entry });
    } catch (error) {
      this._error = fill(this._t.failed, { e: error?.message ?? error });
      this._draw();
    }
  }

  _change(event) {
    const select = event.composedPath()[0], [what, name] = [select.dataset.pick?.split(":")[0], select.dataset.pick?.slice(select.dataset.pick.indexOf(":") + 1)];
    if (what === "cut") {
      this._call("select", "select_option", `${name}_cut`, { option: select.value });
      if (this._adding) this._editing = name;
      this._adding = false;
    } else if (what === "strategy") this._call("select", "select_option", "strategy", { option: select.value });
    else if (what === "charcoal") this._call("select", "select_option", "charcoal", { option: select.value });
    else if (what === "probe") this._call("select", "select_option", `${name}_job`, { option: select.value });
    select.blur();
  }
}

if (globalThis.customElements && !customElements.get("bbq-pilot-card")) {
  customElements.define("bbq-pilot-card", BbqPilotCard);
  const lang = navigator.language?.startsWith("it") ? "it" : "en";
  (window.customCards ??= []).push({
    type: "bbq-pilot-card", name: TEXT[lang].name, description: TEXT[lang].description, preview: true,
    documentationURL: "https://github.com/dario81/ha-bbq-pilot",
  });
}
