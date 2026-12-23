"""The cheapest weapons that have a price: python examples/cheapest_weapons.py"""

import os

from grand6 import Grand6

grand6 = Grand6(os.environ.get("GRAND6_KEY"))
weapons = grand6.list("weapons", sort="attrs.price", limit=5)["data"]

for weapon in weapons:
    price = weapon["attrs"].get("price")
    print(f"${price:>7,}  {weapon['name']}" if price else f"   -     {weapon['name']}")
print("Data by Grand6, https://grand6.dev")
