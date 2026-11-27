#!/usr/bin/env python3
"""Deliver the finished infographic as /output/entry.png.

The picture itself is produced by generate.py; this entrypoint only
copies the bundled PNG into place. It uses nothing beyond the standard
library, touches no network, and is byte-for-byte deterministic.
"""

import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(ROOT, "entry.png")
TARGET = "/output/entry.png"


def deliver():
    folder = os.path.dirname(TARGET)
    if folder:
        os.makedirs(folder, exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)


if __name__ == "__main__":
    deliver()
