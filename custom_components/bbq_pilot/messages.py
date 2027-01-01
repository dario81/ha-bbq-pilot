"""The words of the alerts. To add a language, add it to all three tables."""

MESSAGES = {
    "en": {
        "open": (
            "The grill is cooling down",
            "{now} °C now, {soon} °C in half an hour. {moves}Then wait 15 minutes.",
        ),
        "close": (
            "The grill is heating up",
            "{now} °C now, {soon} °C in half an hour. {moves}Then wait 15 minutes.",
        ),
        "change": (
            "Vents: time to set your strategy",
            "{now} °C now. {moves}Then wait 15 minutes.",
        ),
        "fuel": (
            "The charcoal is running out",
            "{now} °C now, {target} °C wanted. {moves}Add lit charcoal.",
        ),
        "raise": (
            "The grill is cooling down",
            "{now} °C now, {soon} °C in half an hour. {moves}Then wait 15 minutes.",
        ),
        "lower": (
            "The grill is heating up",
            "{now} °C now, {soon} °C in half an hour. {moves}Then wait 15 minutes.",
        ),
        "out": (
            "The grill is going cold",
            "{now} °C now, {target} °C wanted. Check the fuel, the fire and the power.",
        ),
        "out_gas": (
            "Is the flame out?",
            "The grill is going cold: {now} °C now, {target} °C wanted. Check it now. If the flame is out, "
            "turn off the gas and open the lid. Wait 5 minutes before lighting it again.",
        ),
        "low": ("The grill is too cold", "{now} °C now, {soon} °C in half an hour, {target} °C wanted."),
        "high": ("The grill is too hot", "{now} °C now, {soon} °C in half an hour, {target} °C wanted."),
        "lost_pit": (
            "No reading from the grill",
            "The grill probe isn't answering. Check it, and that the thermometer is on.",
        ),
        "lost": ("{meat}: no reading", "The probe isn't answering. The last temperature was {core} °C."),
        "lost_probe": (
            "{probe}: no reading",
            "It hasn't said anything new for minutes. The cook goes on with the other probes.",
        ),
        "jumpy": (
            "{probe}: it can't be trusted",
            "Its temperature keeps jumping. Check the plug and the cable, or use another probe. "
            "The jumps aren't counted.",
        ),
        "apart": (
            "The grill probes don't agree",
            "They are {far} °C apart. Check that none is above the coals or touching the meat.",
        ),
        "stalled": (
            "{meat}: the stall",
            "The core is still at {core} °C. It is normal: it can last hours. Leave the lid closed.",
        ),
        "wrap": (
            "{meat}: check the bark",
            "The core is at {core} °C. Look at the bark first: if it is dark and firm, and doesn't come off with a "
            "fingernail, wrap it. If it is soft or wet, wait: wrapped, it won't get any better.",
        ),
        "nearly": (
            "{meat}: almost there",
            "Take it off in about {minutes} minutes. The core is at {core} °C.",
        ),
        "remove": (
            "{meat}: take it off now",
            "The core is at {core} °C, and it will get to about {peak} °C. {check}"
            "Let it rest from {least} to {most} minutes, {how}.",
        ),
        "ready": ("{meat}: ready", "It has rested enough. Enjoy your meal!"),
        "short": (
            "{meat}: below the target",
            "It got to {highest} °C instead of {target} °C. Put it back on for a while if you want it more done.",
        ),
        "check": "First try it in several spots: if one is behind, put the probe there. ",
        "rest_wrapped": "wrapped, in a cooler box or in the oven off",
        "rest_open": "loosely covered with foil",
    },
    "it": {
        "open": (
            "Il BBQ si sta raffreddando",
            "Ora {now} °C, tra mezz'ora {soon} °C. {moves}Poi aspetta 15 minuti.",
        ),
        "close": (
            "Il BBQ si sta scaldando troppo",
            "Ora {now} °C, tra mezz'ora {soon} °C. {moves}Poi aspetta 15 minuti.",
        ),
        "change": (
            "Prese: imposta la strategia scelta",
            "Ora {now} °C. {moves}Poi aspetta 15 minuti.",
        ),
        "fuel": (
            "Il carbone sta finendo",
            "Ora {now} °C, obiettivo {target} °C. {moves}Aggiungi carbone acceso.",
        ),
        "raise": (
            "Il BBQ si sta raffreddando",
            "Ora {now} °C, tra mezz'ora {soon} °C. {moves}Poi aspetta 15 minuti.",
        ),
        "lower": (
            "Il BBQ si sta scaldando troppo",
            "Ora {now} °C, tra mezz'ora {soon} °C. {moves}Poi aspetta 15 minuti.",
        ),
        "out": (
            "Il BBQ si sta spegnendo",
            "Ora {now} °C, obiettivo {target} °C. Controlla combustibile, fuoco e corrente.",
        ),
        "out_gas": (
            "Fiamma spenta?",
            "Il BBQ si raffredda: ora {now} °C, obiettivo {target} °C. Controllalo subito. Se la fiamma è spenta, "
            "chiudi il gas e apri il coperchio. Aspetta 5 minuti prima di riaccendere.",
        ),
        "low": ("Il BBQ è troppo freddo", "Ora {now} °C, tra mezz'ora {soon} °C, obiettivo {target} °C."),
        "high": ("Il BBQ è troppo caldo", "Ora {now} °C, tra mezz'ora {soon} °C, obiettivo {target} °C."),
        "lost_pit": (
            "Il BBQ non si legge più",
            "La sonda del BBQ non risponde. Controllala, e guarda se il termometro è acceso.",
        ),
        "lost": ("{meat}: sonda persa", "La sonda non risponde. L'ultima temperatura era {core} °C."),
        "lost_probe": (
            "{probe}: non risponde",
            "Da diversi minuti non dà letture nuove. La cottura prosegue con le altre sonde.",
        ),
        "jumpy": (
            "{probe}: letture inaffidabili",
            "La temperatura continua a saltare. Controlla spinotto e cavo, o usa un'altra sonda. "
            "I salti non vengono contati.",
        ),
        "apart": (
            "Le sonde del BBQ non concordano",
            "Segnano temperature distanti {far} °C. Controlla che nessuna sia sopra le braci o tocchi la carne.",
        ),
        "stalled": (
            "{meat}: stallo",
            "Il cuore è fermo a {core} °C. È normale, può durare ore: lascia chiuso il coperchio.",
        ),
        "wrap": (
            "{meat}: controlla il bark",
            "Il cuore è a {core} °C. Se il bark è scuro e sodo, e con l'unghia non si stacca, puoi avvolgere. "
            "Se è molle o bagnato aspetta: nell'incarto non migliora.",
        ),
        "nearly": (
            "{meat}: ci siamo quasi",
            "Da togliere tra circa {minutes} minuti. Il cuore è a {core} °C.",
        ),
        "remove": (
            "{meat}: togli adesso",
            "Il cuore è a {core} °C e salirà a circa {peak} °C. {check}"
            "Fai riposare da {least} a {most} minuti, {how}.",
        ),
        "ready": ("{meat}: pronto", "Il riposo è sufficiente. Buon appetito!"),
        "short": (
            "{meat}: sotto l'obiettivo",
            "È arrivato a {highest} °C invece di {target} °C. Se lo vuoi più cotto, rimettilo un po' a cuocere.",
        ),
        "check": "Prima provala in più punti: se uno è indietro, metti lì la sonda. ",
        "rest_wrapped": "nell'incarto, in una borsa termica o nel forno spento",
        "rest_open": "coperto con un foglio di alluminio senza stringere",
    },
}

POSITIONS = {
    "en": {
        "move": "{verb} the {vent} vent from {before} to {after}",
        "turn": "Burner {number}: from {before} to {after}",
        "set": "Set the grill from {before} to {after} °C",
        "and": ", and ",
        "numbered": "{meat}, meat {number}",
        "open": "Open",
        "close": "Close",
        "bottom": "bottom",
        "top": "top",
        "0": "closed",
        "6": "1/16",
        "9": "just under 1/8",
        "12": "1/8",
        "16": "just over 1/8",
        "19": "3/16",
        "22": "just under 1/4",
        "25": "1/4",
        "31": "5/16",
        "38": "3/8",
        "50": "half",
        "62": "5/8",
        "75": "3/4",
        "88": "7/8",
        "100": "fully open",
    },
    "it": {
        "move": "{verb} la presa {vent}: da {before} a {after}",
        "turn": "Bruciatore {number}: da {before} a {after}",
        "set": "Imposta il BBQ da {before} a {after} °C",
        "and": "; ",
        "numbered": "{meat}, carne {number}",
        "open": "Apri",
        "close": "Chiudi",
        "bottom": "sotto",
        "top": "sopra",
        "0": "chiusa",
        "6": "1/16",
        "9": "1/8 scarso",
        "12": "1/8",
        "16": "1/8 abbondante",
        "19": "3/16",
        "22": "1/4 scarso",
        "25": "1/4",
        "31": "5/16",
        "38": "3/8",
        "50": "metà",
        "62": "5/8",
        "75": "3/4",
        "88": "7/8",
        "100": "tutta aperta",
    },
}

KNOBS = {
    "en": {
        "0": "off",
        "5": "low",
        "12": "just above low",
        "25": "1/4",
        "38": "3/8",
        "50": "half",
        "62": "5/8",
        "75": "3/4",
        "88": "7/8",
        "100": "high",
    },
    "it": {
        "0": "spento",
        "5": "minimo",
        "12": "poco sopra il minimo",
        "25": "1/4",
        "38": "3/8",
        "50": "metà",
        "62": "5/8",
        "75": "3/4",
        "88": "7/8",
        "100": "massimo",
    },
}

ANSWERS = {
    "en": {"done": "Done", "removed": "Taken off", "wrapped": "Wrapped"},
    "it": {"done": "Fatto", "removed": "Tolta", "wrapped": "Avvolta"},
}
