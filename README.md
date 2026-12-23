![Grand6 Python client with real output of its examples](.github/assets/banner.png)

# grand6 for Python

[![CI](https://github.com/Grand6-dev/grand6-python/actions/workflows/ci.yml/badge.svg)](https://github.com/Grand6-dev/grand6-python/actions/workflows/ci.yml)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-222c36)](LICENSE)

A typed Python client of the [Grand6 API](https://developers.grand6.dev): GTA 6 safe codes, vehicles, weapons, places, cheats and news.

- Standard library only, Python 3.11 and newer
- Type hints for your editor
- Pages through lists, waits and tries again after a 429

## Use it for

- A script that checks prices or lists every vehicle of one category
- The data layer of a Flask, Django or FastAPI site
- A bot in any chat that has a Python library

## Install

```sh
pip install git+https://github.com/Grand6-dev/grand6-python
```

## Use

```python
from grand6 import Grand6

grand6 = Grand6()  # or Grand6("your-key")

safe = grand6.list("safes", q="laundry")["data"][0]
print(safe["name"], safe["attrs"]["code"])  # Abandoned laundry, Belville 62412

for car in grand6.all("vehicles", category="coupe", limit=100):
    print(car["name"], car["attrs"].get("manufacturer"))

entry = grand6.get("weapons", "adb-fra")
```

| Method | What it reads |
| --- | --- |
| `list(kind, **params)` | One page of `vehicles`, `weapons`, `places`, `safes`, `cheats` and the other lists |
| `all(kind, **params)` | Every entry of a list. Each page is one request |
| `get(kind, slug)` | One entry |
| `search(q)` | Entries and news by words |
| `nearby(x, y)` | What is around a position, the nearest first |
| `map(**params)` | Points as GeoJSON |
| `news()`, `patches()`, `status()` | News, game updates and counts |

Errors raise `Grand6Error` with `status`, `code` and `retry_after`. A wait longer than `max_wait` (60 seconds) is not slept through, the error comes at once.

Without a key you have 30 requests an hour for your IP address. [A free key](https://developers.grand6.dev/account/keys) gives you a limit of your own.

## Examples

```sh
python examples/safe_codes.py laundry
python examples/cheapest_weapons.py
```

![Output of the two examples](.github/assets/output.png)

This is what they printed against the live API on 2026-12-23. The data changes.

## Work on it

```sh
pip install -e .
python -m unittest discover -s tests
```

## Licence

The code is under the [MIT licence](LICENSE). The data has its own licences: show "Data by Grand6" with a link to <https://grand6.dev> where people see it. The [licence page](https://developers.grand6.dev/licence) has the details.

Grand6 is a fan project. It is not connected to Rockstar Games or Take-Two Interactive.
