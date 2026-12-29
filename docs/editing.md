# Editing the Expert translation

Use a clean checkout, Python 3.11 and a dump of the Japanese PlayStation disc SLPS-00342. Run commands in PowerShell at the repository root. The example uses the Windows Python launcher. Use a Python 3.11 interpreter directly if the launcher is unavailable.

## Prepare a working copy

1. Copy the original `Expert (Japan).cue` and `Expert (Japan) (Track 01).bin` through `Expert (Japan) (Track 21).bin` into the root. The CUE should name its adjacent tracks. Compare their SHA-256 values with [disc.json](disc.json). The tools read the original data track and write a separate English set.
2. Install dependencies and extract the records locally.

```powershell
py -3.11 -m pip install -r tools/requirements.txt
py -3.11 tools/source.py --write
```

The extractor creates `work/source/rows.json` and `work/source/system.json`. Keep these files local. The build checks the original data-track hash, individual source strings and control fields.

## Change a line

Open [records.en.json](../work/translation/en/records.en.json) and search for the resource name and numeric ID together. Change only `en`. IDs begin at zero in each resource. Preserve significant spaces, blank continuations and the `{` and `}` tokens used for Circle and Cross. Use printable ASCII. The compiler supplies page commands and terminators.

| Resource | What to edit | Maximum width |
| --- | --- | --- |
| KUMA.BIN | Menu text at 0–29, then story rows at 30–1343 | 256 px |
| SLPS_003.42 | Card messages | 240 px |
| MURA.BIN | Save locations and empty slots | 96 px |

For MURA, keep English labels identical wherever the source fingerprint repeats. Those entries share a single string. Use [records.json](records.json) to check the current pixel widths and [the glossary](../work/glossary/expert.json) to check names. Read the neighboring rows for tone, then review accuracy, edit for clarity and proofread the whole page.

[art.en.json](../work/translation/en/art.en.json) contains labels for menus, settings, puzzles and credits. Keep list lengths and order intact. Some fixed labels are in [graphics.py](../tools/graphics.py). Run `py -3.11 tools/graphics.py --preview` to inspect the local sheet at `work/source/labels.png`. The [atlas](../work/ui/atlas.json) gives each label's file, texture, position and size.

### Existing translator workspaces

In an existing workspace, a complete set of local TXT files takes precedence over the JSON for its resource. For KUMA those files are `ui.txt`, `opening.txt`, `middle.txt` and `endings.txt`. The other resources use `card.txt` and `places.txt`. Each line has its ID, one space and the text. The review notes refer to these local files. A fresh checkout uses the English JSON directly. Avoid editing both formats at once.

## Build and check

```powershell
py -3.11 tools/build.py --write
py -3.11 tools/inventory.py --audit
py -3.11 tools/test_renderer.py
py -3.11 tools/debug.py id 30
```

The build writes the English CUE, BIN, patch and font notices to `work/output`. The audit reconstructs the data track, checks the patch against the original and compares the audio tracks. The CPU test compares the renderer's pixels and tile positions with the expected layout. Check the changed page in the game too. [Debugging Expert](debug_tools.md) describes optional emulator controls and isolated previews.

Before committing, regenerate the English export and coverage inventory, then inspect the diff.

```powershell
py -3.11 tools/strip_jp.py --write
py -3.11 tools/coverage_report.py --write
git status --short
```

Keep game files, extracted dialogue, saves, local working text, test builds and emulator data out of Git. A translation change should include the English JSON, a changelog entry and any updated verification metadata. Use a distinct version for a changed build.
