# Change log

## 0.8.0 • First public English release

- Packaged the English patch for the Japanese PlayStation disc SLPS-00342 with an English CUE, font licenses, checksums and installation instructions for Retro Trans Automatic and xdelta3.
- Kept the translated Track 01 and patch identical to the 0.1.3 Fusion Pixel build. Rechecked the renderer, 1,387 text references, 129 graphic placements and all 209 changed sectors. Later floors, endings and real hardware still need testing.

## Repository setup

- Added the English-only source workflow, editing guide, patch instructions, contributor credits and a configurable DuckStation AI source directory. The game build remains at 0.1.3.

## 0.1.3 • Fusion Pixel Font

- Switched the English text renderer and 129 translated graphics to TakWolf’s Fusion Pixel proportional Latin font. Included the bitmap importer, reusable subsets and upstream licenses.
- Stored native 12 px columns in the existing PS1 font area. Retained the Circle and Cross tokens, updated empty-slot padding and used the 10 px cut for compact labels and doubled headings.
- Verified all 1,387 text records, 778 story pages, 209 changed sectors and the xdelta round trip. Tested a fresh briefing, 13F load, Garage entry, save prompts and card write in muted DuckStation. The three-stage playthrough remains specific to the earlier builds.

## 0.1.2 • Local English test build

- Corrected the Data Room message for an empty file on a card containing other saves. Rechecked Files 2 and 3 with the one-save card.
- Separated floor numbers from all six place names in Save Game. Verified the Game Over and Mission Complete lists and loaded File 3 after restarting.
- Cleared 13F Power Room and reached 21F Hotel. Rechecked the grenade label in the Garage. The death transition can crop the field menu on both the original disc and this build. See the [playtest notes](docs/coverage.md#playtesting).
- Verified 209 changed sectors, patch reconstruction, 1,387 text records and 778 dialogue pages. Retained the two previous versions as patches only.

## 0.1.1 • Local English test build

- Replaced the inherited HD GRANDE label with GRENADE in the field weapon selector. Preserved the label address and checked the neighboring weapons.
- Cleared the Garage and 4F Hotel, rescued all five hostages and read the computer report. Tested save, overwrite, continue, load and the Data Room.

## 0.1.0 • Local English test build

- Added a read-only disc inventory, CP932 extractor, shared text allocator, variable-width PS1 font, TIM label compiler and Mode 2 patch builder.
- Translated and reviewed 778 story pages across 33 groups, menu and card messages, save locations, settings, weapon help, puzzle items, results and staff credits.
- Corrected the page-header spacer, retained all six password permutations and changed the test CUE to use adjacent audio tracks.
- Added isolated headless testing, line lookup, a checkpoint reader and page preview, a CPU renderer regression suite and a verified Track 01 VCDIFF patch.
- Tested startup, options, the opening briefing, loadout, garage combat, map, saving, loading and the Data Room. See the [coverage report](docs/coverage.md) for scope and limits.

No public release was created.
