# Font sources for Expert

[**Fusion Pixel Font**](https://github.com/TakWolf/fusion-pixel-font/releases/tag/2026.11.10) © 2022 TakWolf. The two JSON files are ASCII bitmap subsets of the proportional Latin BDFs. See [OFL.txt](OFL.txt) for the SIL Open Font License 1.1 and [LICENSES](LICENSES/) for the notices provided with the two upstream archives. The build copies these notices alongside the patch.

The subsets use code point keys and store each column as a number with the top pixel in bit zero. Column count equals the BDF advance. The baseline is two pixels above the bottom. The glyph outlines and spacing come from the original bitmaps. The game treats braces as button icons when compiling text. Its existing Circle and Cross shapes replace those two characters at build time. The image compiler can apply integer scaling, shadows, wider tracking and a one-pixel bold effect. The resident font table contains only the characters used by the current translation.

The normal build uses these JSON files offline. To regenerate them, put the [10 px archive](https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-10px-proportional-bdf-v2026.11.10.zip) and [12 px archive](https://github.com/TakWolf/fusion-pixel-font/releases/download/2026.11.10/fusion-pixel-font-12px-proportional-bdf-v2026.11.10.zip) into `incoming` and run the following command from the repository root. The importer verifies the pinned archive hashes before reading either font.

```powershell
py -3.11 tools/import_fusion.py
```
