# Expert — translation project

An English fan translation of **Expert** for the original PlayStation, with tools for editing the script, rebuilding menu graphics and making a patch. The supported disc is the Japanese edition **SLPS-00342**.

![English title menu](work/ui/013-title.png) ![Captain Akagi's opening briefing](work/ui/013-briefing.png)

## Contribute

We need readers to check the English against the Japanese, and players to test the later floors, puzzles and alternate endings. If a line sounds off or a prompt gets cut off, please share the floor, what you did, the build number and a screenshot. For a bug report, include your console or emulator version too.

Join the [Retro Trans Discord](https://discord.gg/nZBZfTDfCP) or [open an issue](https://github.com/retro-trans/Expert/issues).

## Play it

Get [Expert English v0.8.0](https://github.com/retro-trans/Expert/releases/tag/v0.8.0) for the Japanese PlayStation disc. The patch translates dialogue, briefings, menus, memory-card prompts, weapon help, puzzle clues and credits. Voices and music are unchanged.

### Apply

Download [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest). Open **Automatic**, refresh the catalog and select your original **Track 01 BIN**. Choose **Latest**, then **Patch**. Save the result in a new folder as `Expert-English-v0.8.0.bin`. Only a split raw BIN with 2,352 bytes per sector is supported. Keep the original files together.

| Platform | Edition or DLC | Required input | Patch |
| --- | --- | --- | --- |
| PlayStation | Japan, SLPS-00342 | `Expert (Japan) (Track 01).bin` | `Expert-English-v0.8.0.xdelta` |

For manual patching, download the xdelta asset and run this command in a folder containing the patch and a copy of your original data track.

```sh
xdelta3 -d -s "Expert (Japan) (Track 01).bin" Expert-English-v0.8.0.xdelta Expert-English-v0.8.0.bin
```

**For either method**, download `Expert-English-v0.8.0.cue` and put it beside the English BIN. Copy your original audio tracks 02–21 into that folder with their original names, from `Expert (Japan) (Track 02).bin` through `Expert (Japan) (Track 21).bin`. **Boot the English CUE** to play with music.

Both data tracks are 66,860,304 bytes each. Check downloads against `SHA256SUMS.txt` and the BIN files against these SHA-256 hashes.

| Track 01 | SHA-256 |
| --- | --- |
| Original | `0862a573cd43a61d83024027b1f36d9ef240ab64e5e6ed3a7d2a7192b75f84f7` |
| English | `36dc0c16132b7de2001c209f3b4aa62eabde859ec045a1dd938f44e209246210` |

Back up your memory card and boot the disc fresh. An earlier English card save loaded in DuckStation on the same game data. Avoid carrying emulator save states across builds.

See the [disc manifest](docs/disc.json) for all original track hashes. If you [build locally](#translate-it), the build prepares the full set in `work/output`. Boot `Expert (English) v0.8.0.cue` in that folder.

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
- **Testing** cleared the Garage, 4F Hotel and 13F Power Room on earlier builds. The run reached 21F Hotel. Version 0.8.0 has identical game data to 0.1.3, which passed the renderer checks and targeted gameplay, load and save tests. Later missions, endings and real hardware still need testing.

See the [test report and known issues](docs/coverage.md) and [changelog](CHANGELOG.md).
