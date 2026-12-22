from __future__ import annotations

import time
from typing import Callable, Dict

from PyQt5.QtCore import QThread, pyqtSignal

from shrynk.core.codec import compress_file, decompress_file, format_size

__all__ = ["CompressWorker", "DecompressWorker", "format_size"]


class _FileWorker(QThread):
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    task: Callable[..., Dict[str, object]]
    failure_message = "Something went wrong."

    def __init__(self, input_path: str, output_path: str) -> None:
        super().__init__()
        self.input_path = input_path
        self.output_path = output_path

    def run(self) -> None:
        started = time.perf_counter()
        try:
            result = type(self).task(self.input_path, self.output_path, self.progress.emit)
        except UnicodeDecodeError:
            self.error.emit("Not a valid text file.")
        except PermissionError:
            self.error.emit("Output location is not writable.")
        except ValueError as exc:
            self.error.emit(str(exc))
        except Exception:
            self.error.emit(self.failure_message)
        else:
            self.finished.emit(
                {
                    **result,
                    "input_path": self.input_path,
                    "output_path": self.output_path,
                    "elapsed": time.perf_counter() - started,
                }
            )


class CompressWorker(_FileWorker):
    task = staticmethod(compress_file)
    failure_message = "Compression failed."


class DecompressWorker(_FileWorker):
    task = staticmethod(decompress_file)
    failure_message = "Decompression failed."
