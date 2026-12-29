"""Export game-specific verification and scene coverage without source text."""

import json
import sys
from pathlib import Path
from collections import Counter
from build import K, compile_text, read
from graphics import compile_images, manifest

scenes = [
    "Title and file help",
    "Armament selection",
    "Initial briefing and entry",
    "Team orders",
    "Intelligence and hostage report",
    "Hostage loss",
    "Wounded hostage and power restoration",
    "Hostage rescue orders",
    "Yuki and knife duel",
    "Rescue",
    "Bomb alert",
    "Interrogation",
    "KAMIKAZE password",
    "Wire sequence A",
    "Wire sequence B",
    "Wire decoy",
    "Ozaki missing",
    "Ozaki rescue",
    "Gas incident",
    "Last valve",
    "Tamaki and gas victims",
    "Survivor report",
    "Lunatic Wolf",
    "After the confrontation",
    "Approach to the chairman",
    "McGuire",
    "Alternate confrontation",
    "Empty office",
    "Director Goto",
    "Abduction",
    "Alternate power briefing",
    "Alternate bomb call",
    "Ozaki situation report",
    "Final orders",
    "Failed rescue report",
]
files, proof = compile_text()
compile_images()
rows = json.loads(Path("work/source/rows.json").read_text("utf8"))
seen = {
    0: "options",
    1: "controls",
    7: "empty-file",
    8: "empty-file",
    11: "armament",
    12: "weapons",
    13: "weapons",
    30: "briefing",
    31: "briefing",
    411: "preview-411",
    412: "preview-411",
    470: "preview-470",
    471: "preview-470",
    924: "preview-924",
    925: "preview-924",
}
remaining = Counter()
report = []
for r in sorted(proof, key=lambda x: (x["file"], x["id"])):
    name, i = r["file"], r["id"]
    original = read(name)
    off = int.from_bytes(original[r["ptr"] : r["ptr"] + 4], "little") - r["origin"]
    blob = original[off : original.index(0, off)]
    if blob in files[name]:
        remaining[name] += 1
    entry = {
        k: r[k]
        for k in [
            "file",
            "id",
            "category",
            "fingerprint",
            "ptr",
            "offset",
            "px",
            "limit",
        ]
    }
    if name == K:
        entry["group"] = rows[i]["scene"]
        entry["context"] = scenes[entry["group"]]
        entry["pageEnd"] = r["tail"][:4]
        screen = seen.get(i)
    else:
        screen = "cardcheck" if name == "SLPS_003.42" and i in [9, 10] else None
    if screen:
        entry["evidence"] = "work/ui/013-" + screen + ".png"
        assert Path(entry["evidence"]).exists()
    entry["text"] = "English" if r["en"] else "intentionally blank"
    report.append(entry)
assert not remaining, remaining
print(len(report), len(manifest), len(scenes), report[30])
if "--write" in sys.argv:
    Path("docs/records.json").write_text(json.dumps(report, indent=1), "utf8")
