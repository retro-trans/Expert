# Expert — translation project

An English fan translation of **Expert** for the original PlayStation, with tools for editing the script, rebuilding menu graphics and making a patch. The supported disc is the Japanese edition **SLPS-00342**.

![English title menu](work/ui/013-title.png) ![Captain Akagi's opening briefing](work/ui/013-briefing.png)

## Contribute

We need readers to check the English against the Japanese, and players to test the later floors, puzzles and alternate endings. If a line sounds off or a prompt gets cut off, please share the floor, what you did, the build number and a screenshot. For a bug report, include your console or emulator version too.

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Expert/issues).

## Play it

**No patch has been published yet.** The current development build is **0.1.3**. It covers dialogue, briefings, menus, memory-card prompts, weapon help, puzzle clues and staff credits. The voices and music are unchanged. You can [build it locally](#translate-it) from your own disc.

### Apply

| Edition | Clean input | Patch produced by the local build |
| --- | --- | --- |
| PlayStation, Japan, SLPS-00342 | `Expert (Japan) (Track 01).bin` | `Expert (English) v0.1.3.xdelta` |

The input is a raw 2,352-byte-per-sector data track. Its SHA-256 should be `0862a573cd43a61d83024027b1f36d9ef240ab64e5e6ed3a7d2a7192b75f84f7`. Check the [disc manifest](docs/disc.json) for the CUE and all 21 tracks.

The build already makes a playable set. Open **`work/output/Expert (English) v0.1.3.cue`** with the BIN and all 20 audio tracks beside it.

To apply the generated patch separately, run this example from the project root with a new, empty destination folder.

```powershell
New-Item -ItemType Directory -Path play
py -3.11 tools/vcdiff.py apply "Expert (Japan) (Track 01).bin" "work/output/Expert (English) v0.1.3.xdelta" "play/Expert (English) v0.1.3.bin"
Copy-Item -LiteralPath "work/output/Expert (English) v0.1.3.cue" -Destination play
Copy-Item -Path "work/output/Expert (Japan) (Track *).bin" -Destination play
Get-FileHash -LiteralPath "play/Expert (English) v0.1.3.bin"
```

Compare the result to `target` in the [build manifest](docs/build.json), then open the CUE in `play`. Leave the original disc files together. An earlier English memory-card save loaded on 0.1.3 in DuckStation. Back up your card and start the new build from a fresh boot. Emulator save states are build-specific.

## Check the translation

After building, look up a line by ID or search for an English phrase.

```powershell
py -3.11 tools/debug.py id 30
py -3.11 tools/debug.py find "Akagi"
```

The lookup shows the resource, record ID, pointer address, pixel width, original text and English text. Include the resource and ID when suggesting an edit. The [screenshots](work/ui) show how the text fits on screen.

## Translate it

Follow the [editing guide](docs/editing.md) for disc layout, dependencies and the English record format. With those in place, run these commands from the project root.

```powershell
py -3.11 tools/source.py --write
# Edit the en fields in work/translation/en/records.en.json.
py -3.11 tools/build.py --write
py -3.11 tools/inventory.py --audit
py -3.11 tools/test_renderer.py
```

Extracted Japanese dialogue stays local. Only the English translation, metadata and selected screenshots are shared here.

## What is here

| Path | Purpose |
| --- | --- |
| [work/translation/en](work/translation/en) | English text and graphic labels |
| [work/glossary/expert.json](work/glossary/expert.json) | Characters, terms and voice notes |
| [work/ui](work/ui) | Screenshots and the text rectangles for translated graphics |
| [tools](tools) | Extraction, font, image, patch and verification tools |
| [docs](docs) | Editing and debugging guides, review notes, manifests and test results |

## Using these tools

The verified setup uses Python 3.11 and PowerShell on Windows. Install dependencies with `py -3.11 -m pip install -r tools/requirements.txt`. Keep Python assertions enabled. The build includes its own VCDIFF encoder and decoder. Only the optional [emulator debugging workflow](docs/debug_tools.md) needs DuckStation.

## Do not sell this

Please keep this fan translation free. Do not sell the patch or distribute prepatched game images. Players supply their own copy of Expert. The font has its own [license and notices](tools/fusion/README.md).

## Credits

| Role | Contributor |
| --- | --- |
| Project lead | pow |
| Translation, editing, tools and emulator test assistance | OpenAI Codex |
| [Fusion Pixel Font](https://github.com/TakWolf/fusion-pixel-font) | TakWolf and contributors |

The sector and VCDIFF helpers came from the Brave Saga translation toolset. [DuckStation](https://github.com/stenzek/duckstation) was used for gameplay checks, [Keystone](https://github.com/keystone-engine/keystone) to assemble the renderer and [Unicorn](https://github.com/unicorn-engine/unicorn) to test its output. The [coverage notes](docs/coverage.md) list the character and credit references.

## Status

- **Translation** covers 1,314 story rows across 778 pages, 73 menu, card and location references, and 129 graphic placements.
- **Review** included AI-assisted accuracy, editorial and proofreading passes. Human proofreading coverage has not been measured.
- **Testing** cleared the Garage, 4F Hotel and 13F Power Room on earlier builds. The run reached 21F Hotel. Version 0.1.3 passed the renderer checks and targeted gameplay, load and save tests. Later missions, endings and real hardware still need testing.

See the [test report and known issues](docs/coverage.md) and [changelog](CHANGELOG.md).
