# English coverage • 0.1.3

The input is Expert for NTSC-J PlayStation, SLPS-00342, volume SLPS_00342. The ISO volume creation field reads 1996041114070200. No separate revision label was established. [Disc manifest](disc.json) records this particular CUE, 21 track hashes, 327 filesystem entries and 932 nonempty TIM blocks. The first track has 28,427 raw Mode 2 sectors. STR entries have separate raw hashes because the 2,048-byte view omits XA data. No additional editions were supplied.

## Translation and insertion

| Resource | Entries accounted for | Maximum measured advance | Limit in this build |
| --- | ---: | ---: | ---: |
| KUMA story, 33 groups | 1,314 | 254 px | 256 px |
| KUMA file, configuration and weapons | 30 | 203 px | 256 px |
| Resident card messages | 29 | 170 px | 240 px |
| MURA slot and location references | 14 | 71 px | 96 px |
| Texture placements in 20 files | 129 | Varies | Per rectangle |

The [record inventory](records.json) gives source fingerprints, pointer sites, destinations, widths and selected evidence. All 1,387 pointer entries passed re-extraction, control, glyph, width and isolated CPU pixel checks. All four blank continuations at 612, 1200, 1251 and 1271 preserve page termination. There are 778 story pages with 769 E1, seven E2 and two E3 endings. Repeated occurrences retain separate IDs. The 14 MURA references select seven unique labels. No complete original pointed string remained in its corresponding rebuilt file. The separate title in the memory-card system header already spells EXPERT in full-width Latin characters. It is intentionally unchanged.

Story review followed the source in 80-row slices. See [opening](review-opening.md), [middle](review-middle.md) and [ending routes](review-endings.md). The integrated renderer check supersedes estimated widths there. For UI, I checked all 30 menu rows, 29 card rows and 14 location references against their roles, reviewed concise button wording and weapon behavior, and checked spelling and fit. Entries 6 and 10 retain the original tab as trailing padding. The controls use the game's Circle and Cross shapes. The closer reading of 411–412 keeps all six passwords, including the initially misclassified 7112. The Rat, Horse and Boar names connect the inventory scraps with Ozaki's numerical hints. Name readings and credits were cross-checked with the [character roster](https://consoledictionary.com/games/20563) and [PlayStation staff credits](https://www.mobygames.com/game/59532/expert/credits/playstation/). Some credit nicknames are abbreviated for the plaques.

The [texture manifest](../work/ui/atlas.json) covers 44 title and configuration placements, 33 window and result labels, 43 staff placements, three keypad strings, three zodiac scraps, two office callouts and one warning. The map, HUD, ammunition counters, loading notices and most original English headings already use Latin characters. No other separate script archive appeared in the map models, motion tables, card structures or audio banks. A CP932 scan including single-byte kana produced instruction fragments outside the identified tables. The seven STR streams were sampled visually at one frame per second with FFmpeg, including OPEN and BADEND. No translatable captions were evident in those samples.

**Residual uncertainty** includes the framed brush art in M7TIM.ALL blocks 18–19 and the small document and sign details in M9TIM.ALL blocks 31–33. I retained them as scenery. Tiny terminal markings in GAMEN, PASO_ETC and MON_P2 and brief unsampled movie frames could contain additional lettering. Voice recordings and music are unchanged. No dubbed voices or subtitles for audio-only speech were added. Japanese gameplay text is not known to be missing from the inventoried entries.

## Playtesting

### Fusion Pixel checks on 0.1.3

The [proportional Latin font](../tools/fusion/README.md) renders 1,387 string references. The 129 translated graphic placements use the same family, 114 at 12 px and 15 at 10 px before integer scaling. All 778 dialogue pages passed CPU pixel and layout verification. The longest line, ID 924, advances 254 of 256 pixels. The English text is unchanged apart from padding for the wider space character in the three empty slots.

DuckStation identified SLPS-00342, HASH-01D76AF733506814. From clean boots, checked title, controls, options, Data Room, empty and populated file lists, load confirmation, radio dialogue, weapon help, 13F and Garage entry, Game Over and a memory-card write on a disposable copy. Checked IDs 411–412, 470–471 and 924–925 via the briefing preview. These are isolated rendering checks. The three stages were cleared on earlier builds. See the [briefing](../work/ui/013-briefing.png) and [longest line](../work/ui/013-preview-924.png).

### Three-stage run through 0.1.2

Garage and 4F Hotel cleared on 0.1.1. The run rescued all five hostages, used the CD-ROM at the terminal and carried the save into 0.1.2. On 13F the player activated all five breakers, restored power, reached the lift and cleared the stage. Data Check showed 27% progress. File 3 reopened at 21F Hotel after a full emulator restart.

The local three-stage test archive contains 185 captures. Version 0.1.2 passed the grenade selector, empty Data Room file and Save Game spacing checks. The field menu can be partially obscured when opened on the lethal hit. Matching captures on the Japanese disc and 0.1.2 show this also happens without the translation. Exiting resumes Game Over.

Unverified areas include 21F beyond entry, later floors, alternate mission outcomes, puzzles, bosses, endings, credits, physical memory-card errors and console timing. No physical console was tested.

### Initial checks on 0.1.0

Booted the English CUE in private, muted DuckStation 0.1-13282 with the software renderer and fast boot, using the installed US BIOS. The final disc appeared as SLPS-00342, HASH-79EE12737D19370C. The initial screenshots use the 010 prefix in the local test workspace. The repository includes [0.1.3 screenshots](../work/ui).

- Fresh boot, title, empty Load Game response, Options and Type A Controls. Both directional prompts and the cursor were checked.
- New Game through the full first briefing, a change of speaker, Type A selection and confirmation. Slot 1 was restored after isolated previews. Ordinary controller inputs then advanced the story. The garage loaded, weapons switched and fired, the map opened and an enemy engaged.
- Game Over → Data Save → empty File 1 → Yes. The translated card check appeared. After allowing the card to finish writing, a separate process booted the same disc. Load Game showed B01F Garage and the elapsed time. File 1 returned through loadout selection to playable combat. Options → Data Room displayed the saved statistics. The only save created was on the project card.
- Controlled previews at 411–412, 470–471 and 924–925 used the actual renderer in the briefing scene. These confirmed the digits, pickup page and longest text. The background and portrait in these screenshots belong to the briefing.

## Hardware and patch checks

All 23 modified files retained original LBAs and lengths. The 0.1.3 patch changes 209 Mode 2 Form 1 sectors, rebuilding EDC and P/Q ECC. Repacking the original contents produced the original track exactly. Reapplying the VCDIFF patch to the supplied original and comparing it with the saved BIN passed. All audio copies are byte-identical. See [build hashes](build.json). The verifier uses the local VCDIFF decoder. The sector and VCDIFF helpers were reused from the local Brave Saga toolset.

The renderer uses existing CPU memory, stack buffers, GPU calls and texture footprints. No expanded RAM or emulator-only operations are required. Reuse of the original font routines and string space could affect an undiscovered caller. The proportional layout changes the number of tile reveals and therefore the time until a page settles. Real drive timing, BIOS differences and physical memory-card behavior remain unverified.
