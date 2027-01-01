# For developers

Reports and corrections are welcome, in Italian or English. Real cooks are especially useful: attach the
diagnostics file, which has the last one without names, dates and notes. Don't publish what the `bbq_pilot.get_diary`
action returns: it has the names of your probes and when you cooked.

The actions of the GitHub checks are pinned to a commit, and the test tools to a version: update them on purpose.

## Files

| File | What it does |
|---|---|
| `engine/cuts.py` | The cuts of meat, without Home Assistant |
| `engine/meat.py` | How the meat heats up, and when it is ready, without Home Assistant |
| `engine/pit.py` | The temperature of the grill and the advice, without Home Assistant |
| `engine/session.py` | A cook from start to end, without Home Assistant |
| `pilot.py` | Connects a cook to Home Assistant, and keeps the diary |
| `config_flow.py` | Setup and options |
| `messages.py`, `notifications.py` | The alerts |
| `services.py` | The actions |
| `card.py`, `frontend/` | The card. No build step and no external libraries |

## Tests

Python 3.14 on Linux, and Node.js for the card:

```sh
sh tests/install.sh
ruff check . && ruff format --check .
pytest
node --test tests/card.test.mjs
```

`tests/kitchen.py` simulates grills and meat. All the cooks in the tests are invented.

## Texts and pictures

The interface texts are in `strings.json`, `translations/`, `messages.py` and, for the card, at the top of its file.
Each guide exists in Italian (`docs/it`) and English (`docs/en`): change them together. After changing a cut, run
`python docs/tables.py`. The pictures of cooks in progress come from a simulated cook.
