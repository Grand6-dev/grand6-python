"""Find a safe code: python examples/safe_codes.py laundry"""

import os
import sys

from grand6 import Grand6, Grand6Error

words = " ".join(sys.argv[1:]) or "laundry"
grand6 = Grand6(os.environ.get("GRAND6_KEY"))

try:
    page = grand6.list("safes", q=words, limit=5)
except Grand6Error as error:
    sys.exit(f"{error.code}: {error}")

for safe in page["data"]:
    print(f"{safe['name']}: {safe['attrs'].get('code', 'no code known')}")
    print(f"  {safe['attrs'].get('where', '')}")
print(f"{page['meta']['total']} found. Data by Grand6, https://grand6.dev")
