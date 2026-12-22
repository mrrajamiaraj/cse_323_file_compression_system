"""Compress and restore whole files. No Qt here, so it can be tested and reused on its own."""

from __future__ import annotations

import os
from typing import Callable, Dict, List, Tuple

from .fileio import estimate_huf_size, read_huf, write_huf
from .huffman import (
    build_code_table,
    build_frequency_table,
    build_huffman_tree,
    decode,
    encode,
    top_n_chars,
)

Progress = Callable[[int, str], None]


def _ignore(_percent: int, _label: str) -> None:
    return None


def format_size(n_bytes: int) -> str:
    if n_bytes < 1024:
        return f"{n_bytes} B"
    if n_bytes < 1024 ** 2:
        return f"{n_bytes / 1024:.2f} KB"
    return f"{n_bytes / (1024 ** 2):.2f} MB"


def compress_file(
    input_path: str, output_path: str, progress: Progress = _ignore
) -> Dict[str, object]:
    # newline="" keeps \r\n and \r as they are. The default would turn both into \n,
    # and the restored file would no longer match the original.
    with open(input_path, "r", encoding="utf-8", newline="") as handle:
        text = handle.read()
    if not text:
        raise ValueError("File is empty.")

    progress(25, "Analyzing character frequencies...")
    freq_table = build_frequency_table(text)

    progress(50, "Building Huffman tree...")
    tree_root = build_huffman_tree(freq_table)
    code_table = build_code_table(tree_root)

    progress(85, "Encoding file...")
    encoded_bits = encode(text, code_table)
    input_size = os.path.getsize(input_path)
    estimated_size = estimate_huf_size(len(text), tree_root, encoded_bits)
    if estimated_size >= input_size:
        raise ValueError(
            f"Compression would increase size ({format_size(input_size)} -> "
            f"{format_size(estimated_size)}). "
            "This file is too small or not repetitive enough."
        )

    progress(100, "Writing output...")
    write_huf(output_path, len(text), tree_root, encoded_bits)
    top_chars: List[Tuple[str, float]] = top_n_chars(freq_table)
    return {
        "input_size": input_size,
        "output_size": os.path.getsize(output_path),
        "top_chars": top_chars,
    }


def decompress_file(
    input_path: str, output_path: str, progress: Progress = _ignore
) -> Dict[str, object]:
    progress(40, "Reading Huffman tree...")
    original_len, tree_root, encoded_bits = read_huf(input_path)

    progress(85, "Decoding file...")
    text = decode(encoded_bits, tree_root)
    if original_len and len(text) != original_len:
        raise ValueError("Invalid .huf file.")

    progress(100, "Writing output...")
    with open(output_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    return {
        "input_size": os.path.getsize(input_path),
        "output_size": os.path.getsize(output_path),
    }
