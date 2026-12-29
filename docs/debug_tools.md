# Debugging Expert 0.1.3

Run from the project root. The private profile is in `work/emulator/duck`. For this optional Windows workflow, set `$env:EXPERT_DUCK_SOURCE` to your own [DuckStation AI](https://github.com/headless-emu/duckstation) installation with a portable emulator and your own BIOS. If the private profile is missing, run `./tools/duck.ps1 setup` once to copy the installed controller, emulator and BIOS from that installation. The wrapper checks process identity and mute settings and supports EXPERT_GDB_PORT, default 24681. Keep one controller active.

```powershell
./tools/duck.ps1 status
./tools/duck.ps1 start
./tools/duck.ps1 act --fast wait:3100
./tools/duck.ps1 act start wait:700
./tools/duck.ps1 act --fast circle wait:2100
./tools/duck.ps1 states
./tools/duck.ps1 debug regs
./tools/duck.ps1 debug read 800da56c 4
./tools/duck.ps1 vram
```

Inspect each PNG before continuing. Waits depend on drive speed. Start on the logo brings up New Game. Circle confirms, Cross cancels and Start skips the briefing. In combat with Type A, Cross fires, Circle switches weapons and Square opens the map. Choose Exit there. Let several seconds of emulation run after any card access before stopping. Use `./tools/duck.ps1 stop` when finished. All capture and input commands use the private desktop. The controller removes its temporary breakpoints after a hit or timeout and deliberately leaves the CPU paused for the next action.

## Record and state tools

```powershell
py -3.11 tools/debug.py find "Akagi"
py -3.11 tools/debug.py id 412
py -3.11 tools/debug.py id 9 SLPS_003.42
py -3.11 tools/debug.py state work/emulator/duck/portable/savestates/SLPS-00342_1.sav
py -3.11 tools/test_renderer.py
py -3.11 tools/inventory.py --audit
```

The lookup shows the original line, current English, pixel advance and address of its pointer. Inspect local text in UTF-8. State extraction accepts DuckStation v109 Zstandard states and writes new .ram and .vram files beside the state when passed --write. The CPU harness executes the rebuilt dialogue and menu routines using Unicorn. It intercepts LoadImage, DrawSync and the wait routine. It checks tile positions, palette indices and page type against the independent font layout for every entry. It cannot test input, actual GPU scheduling, enemy AI or script reachability.

Checkpoints are local. On a fresh setup, make a checkpoint on the first completed briefing page, IDs 30–31, before advancing to the next page. Use `./tools/duck.ps1 save 1` with a free slot 1, then stop the emulator and copy that state to `work/emulator/states/v013_briefing.sav` after creating the states directory. See `work/ui/013-briefing.png`. Use only with the 0.1.3 disc. With the project emulator stopped, back up an existing slot 1 before copying the matching state into it. Restore the previous slot after the preview session.

```powershell
$slot = 'work/emulator/duck/portable/savestates/SLPS-00342_1.sav'
if (Test-Path -LiteralPath $slot) {
    Copy-Item -LiteralPath $slot -Destination "$slot.$([guid]::NewGuid()).bak"
}
Copy-Item -LiteralPath work/emulator/states/v013_briefing.sav -Destination $slot
./tools/duck.ps1 start
./tools/duck.ps1 load 1
py -3.11 tools/debug.py preview 924
py -3.11 tools/debug.py preview 924 --write
./tools/duck.ps1 act --fast circle wait:1250
./tools/duck.ps1 load 1
```

Preview checks the paused stack, font code and English source bytes. It redirects the next one or two text pointers at 800DA594 and 800DA5A8. It does not install event code or change the disc. The selected page retains its own face and end commands, which may change scene state when advanced. Capture once and reload slot 1. Never save gameplay from a preview. If interrupted, reload slot 1 to reset the pointers. Use a fresh boot when changing code or assets. There is no live code replacement or general event-jump feature.

## Address map

| Address | Purpose |
| --- | --- |
| 80010000 | Resident executable loaded from file offset 800 hex |
| 800D8264 | KUMA or MURA overlay base. Never assume both are present |
| 800F9270 | KUMA page routine. A0 points to the first 20-byte descriptor and S6 retains it. S1 reads text and S2 selects the line |
| 800F9468, 800F9574 | Header advancement of two then four bytes. The last pair is a full-width spacer |
| 800F9580, 800F9700 | Visible text dispatch and page-end parser |
| 800F9A24 | Patched story tile call. S4 carries the glyph column |
| 800177B8, 80017B70 | Resident font and column renderer. A0 cursor, A1 tile, A2 ink, A3 background, T8 column, T9 gradient. V0 cursor and V1 column return |
| 800104A0, 800104A8 | Menu and card entry points |
| 800403AC, 80040184 | Original GPU LoadImage and DrawSync |
| 801AAB1C, 801AAB08 | KUMA button words tested by the wait routine near 800F9B64 |
| 801AAB38, 801BE730 | Two line lengths and 32 timing slots. Read only |
| 8017AF5C | Page type. Read only |
| 80105654 | MURA save location pointer table, with selected pointer copied to a live slot |

For a trace, run `./tools/duck.ps1 debug until 800f9270 --timeout 5` just before entering a page. Read A0, RA and the 20 descriptor bytes. The pointer is at +16, the row offset at +12. The controller also supports debug watch, debug disasm and debug dumpram. Native controller injection made an input breakpoint unnecessary. No free RAM or thread-safe code patch point is assumed.

The importer relocates rows within a shared pool made from existing string regions. The PS1 uses little-endian absolute pointers. Four ASCII digits and the spacer begin a page. A visible English byte has bit 7 set. E1, E2 or E3, the spacer, K and three digits terminate a page. Wrap is explicit. Each row uses up to sixteen 16×16 tiles in 8-bit indexed color. The dialogue texture starts at VRAM word X 768, Y 480 or 496. Card text uses X 896, Y 256 plus the row offset. The 0.1.3 font occupies 851 of the original 952 bytes. The first 190 bytes hold 95 little-endian descriptors indexed by printable ASCII. The top four bits give the advance and the low twelve bits give a byte offset from the font base. Each byte there indexes a 12-bit vertical column in the halfword dictionary at base + 190. Bit zero is the top pixel. The blitter writes twelve native scanlines between two blank rows above and below. It carries a partial glyph across tile boundaries.

The first smoke build lost two initial letters at ID 30. The six-byte header now includes the spacer. The first CUE also failed to open with parent-relative paths. The test directory now contains independent audio copies. Both regressions were retested from a new process.
