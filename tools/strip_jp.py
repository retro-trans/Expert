"""Build a portable English-only revision of the text after review."""

import json
import sys
from pathlib import Path

from build import compile_text

files, proof = compile_text()
rows = sorted(proof, key=lambda r: (r["file"], r["id"]))
records = [
    {k: r[k] for k in ("file", "id", "category", "ptr", "fingerprint", "en")}
    for r in rows
]
data = json.dumps(records, ensure_ascii=False, indent=1)
assert data.isascii()
print(len(records), records[0])
if "--write" in sys.argv:
    Path("work/translation/en/records.en.json").write_text(data, "ascii")
