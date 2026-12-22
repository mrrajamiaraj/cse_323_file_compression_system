import random

import pytest

from shrynk.core import (
    build_code_table,
    build_frequency_table,
    build_huffman_tree,
    compress_file,
    decode,
    decompress_file,
    encode,
    read_huf,
)


def round_trip(tmp_path, data: bytes) -> bytes:
    source, packed, restored = (tmp_path / n for n in ("in.txt", "out.huf", "back.txt"))
    source.write_bytes(data)
    compress_file(str(source), str(packed))
    decompress_file(str(packed), str(restored))
    return restored.read_bytes()


@pytest.mark.parametrize(
    "data",
    [
        b"line one\nline two\n" * 200,
        b"line one\r\nline two\r\n" * 200,  # regression: came back 400 bytes shorter
        b"old mac\rline endings\r" * 200,
        b"mixed\r\nendings\nin one\rfile" * 200,
        ("\ufeff" + "with a byte order mark " * 100).encode("utf-8"),
        ("বাংলা লেখা এবং emoji 🙂 " * 100).encode("utf-8"),
        b"a" * 5000,
    ],
    ids=["unix", "windows", "old-mac", "mixed", "bom", "bangla-emoji", "one-character"],
)
def test_restored_file_is_identical(tmp_path, data):
    assert round_trip(tmp_path, data) == data


def test_random_text_round_trips(tmp_path):
    rng = random.Random(323)
    for _ in range(25):
        letters = rng.sample("abcdefghijklmnopqrstuvwxyz \r\n\t", rng.randint(2, 12))
        text = "".join(rng.choices(letters, k=rng.randint(2000, 4000)))
        assert round_trip(tmp_path, text.encode()) == text.encode()


def test_codes_are_prefix_free_and_optimal_for_a_known_case():
    freq = {"a": 45, "b": 13, "c": 12, "d": 16, "e": 9, "f": 5}  # the CLRS textbook example
    codes = build_code_table(build_huffman_tree(freq))
    assert sum(freq[c] * len(code) for c, code in codes.items()) == 224
    for a in codes.values():
        assert not any(a != b and b.startswith(a) for b in codes.values())


def test_every_truncated_file_is_reported(tmp_path):
    source, packed, cut = (tmp_path / n for n in ("in.txt", "out.huf", "cut.huf"))
    source.write_bytes(b"the quick brown fox jumps over the lazy dog\n" * 30)
    compress_file(str(source), str(packed))
    data = packed.read_bytes()
    for size in range(len(data)):
        cut.write_bytes(data[:size])
        with pytest.raises(ValueError):
            decompress_file(str(cut), str(tmp_path / "never.txt"))
    assert not (tmp_path / "never.txt").exists()


def test_decode_rejects_bits_that_stop_inside_a_code():
    text = "aaaabbbccd"
    root = build_huffman_tree(build_frequency_table(text))
    bits = encode(text, build_code_table(root))
    assert decode(bits, root) == text
    with pytest.raises(ValueError):
        decode(bits[:-1], root)


def test_other_file_types_are_refused(tmp_path):
    path = tmp_path / "photo.huf"
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\0" * 50)
    with pytest.raises(ValueError):
        read_huf(str(path))


def test_file_that_would_grow_is_refused_and_not_written(tmp_path):
    source, packed = tmp_path / "tiny.txt", tmp_path / "tiny.huf"
    source.write_text("abc")
    with pytest.raises(ValueError, match="increase size"):
        compress_file(str(source), str(packed))
    assert not packed.exists()


def test_binary_input_raises_a_decode_error(tmp_path):
    source = tmp_path / "binary.txt"
    source.write_bytes(b"\xff\xfe\x00\x80" * 100)
    with pytest.raises(UnicodeDecodeError):
        compress_file(str(source), str(tmp_path / "x.huf"))
