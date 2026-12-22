# Shrynk

[![CI](https://github.com/mrrajamiaraj/cse_323_file_compression_system/actions/workflows/ci.yml/badge.svg)](https://github.com/mrrajamiaraj/cse_323_file_compression_system/actions/workflows/ci.yml)

A desktop app that compresses text files with Huffman coding and restores them byte for byte. The algorithm and the `.huf` file format are written from scratch in Python; PyQt5 draws the window. Built for CSE 323 (Operating Systems) at North South University.

<img src="docs/screenshot.png" alt="Shrynk after compressing a report: 11.39 KB became 7.05 KB, 38.1% smaller, with the five most frequent characters listed" width="480">

## Features

- Restores the exact original, including Windows, Unix and mixed line endings, byte order marks, Bangla and emoji
- Runs the work on a background thread, so the window stays responsive
- Refuses to write a file that would be larger than the original
- Reports damaged or incomplete `.huf` files instead of producing broken text
- Still opens files made by earlier versions

## Install and run

You need Python 3.10 or newer. It was developed on Ubuntu 22.04.

```bash
git clone https://github.com/mrrajamiaraj/cse_323_file_compression_system.git
cd cse_323_file_compression_system
python3 -m venv .venv
source .venv/bin/activate
pip install .
shrynk
```

To compress, choose a `.txt` file on the **Compress** tab and press **Compress**. To restore, choose the `.huf` file on the **Decompress** tab. The result is saved next to the original unless you turn off **Auto**. If a file with that name exists, the app asks before replacing it.

To start it from an icon, edit the two paths in `Shrynk.desktop`, copy it to your desktop, and allow launching from its right-click menu.

You can also use it from Python without a window:

```python
from shrynk.core import compress_file, decompress_file

compress_file("notes.txt", "notes.huf")
decompress_file("notes.huf", "restored.txt")
```

## How it works

```mermaid
flowchart LR
    A[Text] --> B[Count characters]
    B --> C[Build Huffman tree<br/>with a priority queue]
    C --> D[Give each character<br/>a prefix-free code]
    D --> E[Pack bits into bytes]
    E --> F[.huf file]
    F --> G[Read tree, then walk it<br/>bit by bit]
    G --> A
```

A `.huf` file holds everything needed to restore the text. Numbers are big-endian.

| Bytes | Content |
|---|---|
| 5 | Signature, `SHR2K` |
| 4 | Number of characters in the original |
| 4 | Size of the tree in bytes |
| varies | Tree in pre-order: `0` for a branch, `1` plus a length and a UTF-8 character for a leaf |
| 1 | How many bits of the last byte are used |
| varies | Encoded text |

## How well it compresses

Measured on files in this repository, next to zlib at its highest setting:

| File | Original | Shrynk | zlib |
|---|---|---|---|
| `docs/project-report.md` | 11,662 B | 7,216 B (62%) | 4,555 B (39%) |
| `docs/builder-handbook.md` | 16,744 B | 10,488 B (63%) | 6,778 B (40%) |

zlib wins because it also replaces repeated phrases, while Huffman coding on its own only shortens frequent characters. Shrynk is for learning how that half works, not for replacing ZIP.

## Limits

- UTF-8 text only
- The whole file is held in memory, and bits are kept as text while encoding, so very large files need a lot of RAM

## Project layout

| Path | Purpose |
|---|---|
| `shrynk/core/huffman.py` | Tree, codes, encoding and decoding |
| `shrynk/core/fileio.py` | The `.huf` format |
| `shrynk/core/codec.py` | Whole-file compress and restore, no GUI needed |
| `shrynk/worker.py` | Background threads |
| `shrynk/gui/` | Window, tabs and colours |
| `docs/` | Course report and a build-it-yourself handbook |

## Tests

```bash
pip install -e ".[dev]"
QT_QPA_PLATFORM=offscreen python -m pytest
```

The tests restore files with every kind of line ending, cut a `.huf` file at every possible length, and drive the real window without a display.

## Author

Maintained by [Md. Raja Mia Raj](https://github.com/mrrajamiaraj). Earlier home of the code: `taslim-h/Shrynk`.
