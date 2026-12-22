"""Drives the real window without a display (Qt's offscreen platform)."""

import os
import time

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PyQt5.QtWidgets", exc_type=ImportError)

from PyQt5.QtWidgets import QApplication  # noqa: E402

from shrynk.gui.compress_tab import CompressTab  # noqa: E402
from shrynk.gui.decompress_tab import DecompressTab  # noqa: E402


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def run(app, tab, start):
    start()
    deadline = time.monotonic() + 15
    while tab.worker is not None:
        app.processEvents()
        assert time.monotonic() < deadline, "the worker never finished"


def test_compress_then_decompress_through_the_window(app, tmp_path):
    source = tmp_path / "notes.txt"
    data = b"first line\r\nsecond line\r\n" * 300
    source.write_bytes(data)

    compress = CompressTab()
    compress.input_edit.setText(str(source))
    run(app, compress, compress.start_compression)
    packed = tmp_path / "notes.huf"
    assert packed.stat().st_size < len(data)

    source.unlink()
    decompress = DecompressTab()
    decompress.input_edit.setText(str(packed))
    run(app, decompress, decompress.start_decompression)
    assert source.read_bytes() == data


def test_worker_can_be_released_many_times(app, tmp_path):
    # The tab waits for each QThread to end before letting go of it.
    source = tmp_path / "a.txt"
    source.write_text("aaaa bbbb cccc " * 50)
    tab = CompressTab()
    tab._confirm_overwrite = lambda _path: True
    tab.input_edit.setText(str(source))
    for _ in range(40):
        run(app, tab, tab.start_compression)
