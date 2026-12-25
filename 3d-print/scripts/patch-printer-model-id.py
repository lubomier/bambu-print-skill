#!/usr/bin/env python3
"""Fill in an empty printer_model_id in a sliced .gcode.3mf file.

The script reads the printer name from the sliced file and writes the matching code
into Metadata/slice_info.config. It does not change the G-code. It does not make a
file for one printer model safe on a different model: slice the model again for that.

The codes come from resources/printers/*.json in github.com/bambulab/BambuStudio.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

SLICE_INFO = "Metadata/slice_info.config"
PROJECT_SETTINGS = "Metadata/project_settings.config"

MODEL_CODES = {
    "Bambu Lab X1 Carbon": "BL-P001",
    "Bambu Lab X1": "BL-P002",
    "Bambu Lab X1E": "C13",
    "Bambu Lab P1P": "C11",
    "Bambu Lab P1S": "C12",
    "Bambu Lab A1": "N2S",
    "Bambu Lab A1 mini": "N1",
}

PLATE = re.compile(r"<plate>.*?</plate>", re.DOTALL)
MODEL_ID = re.compile(r'(<metadata\s+key="printer_model_id"\s+value=")([^"]*)(")')


class PatchError(Exception):
    """The file cannot be patched safely."""


def read_entry(archive: zipfile.ZipFile, name: str) -> str:
    try:
        return archive.read(name).decode("utf-8")
    except KeyError:
        raise PatchError(f"{name} is missing: this is not a sliced 3MF file") from None


def expected_code(archive: zipfile.ZipFile) -> str:
    """Return the code of the printer that the file was sliced for."""
    try:
        settings = json.loads(read_entry(archive, PROJECT_SETTINGS))
    except json.JSONDecodeError as error:
        raise PatchError(f"{PROJECT_SETTINGS} is not valid JSON: {error}") from None
    model = settings.get("printer_model") if isinstance(settings, dict) else None
    if model not in MODEL_CODES:
        raise PatchError(f"no known code for printer_model {model!r}")
    return MODEL_CODES[model]


def patch_plate(plate: str, code: str) -> str:
    """Return the plate with the code filled in. Refuse a different code."""
    match = MODEL_ID.search(plate)
    if match is None:
        return plate.replace(
            "<plate>", f'<plate>\n    <metadata key="printer_model_id" value="{code}"/>', 1
        )
    current = match.group(2).strip()
    if current and current != code:
        raise PatchError(
            f"the plate has printer_model_id {current!r}, but the file was sliced for {code!r}"
        )
    return MODEL_ID.sub(rf"\g<1>{code}\g<3>", plate, count=1)


def patch_slice_info(text: str, code: str) -> str:
    if not PLATE.search(text):
        raise PatchError(f"{SLICE_INFO} has no plate: slice the project first")
    return PLATE.sub(lambda match: patch_plate(match.group(0), code), text)


def write_copy(source: Path, target: Path, slice_info: str) -> None:
    """Copy the archive with a new slice_info. The target appears only when complete."""
    handle, name = tempfile.mkstemp(dir=target.parent, suffix=".tmp")
    os.close(handle)
    temporary = Path(name)
    try:
        with zipfile.ZipFile(source) as old, zipfile.ZipFile(temporary, "w") as new:
            for entry in old.infolist():
                if entry.filename == SLICE_INFO:
                    new.writestr(entry, slice_info.encode("utf-8"))
                    continue
                with old.open(entry) as reader, new.open(entry, "w") as writer:
                    shutil.copyfileobj(reader, writer)
        shutil.copymode(source, temporary)
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Fill in an empty printer_model_id in a sliced .gcode.3mf file.",
        epilog="Exit codes: 0 = correct or patched, 1 = --check found an empty code, 2 = error.",
    )
    parser.add_argument("source", type=Path, help="the sliced .gcode.3mf file")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="report only; write nothing")
    mode.add_argument("-o", "--output", type=Path, help="the new file; it must not exist")
    args = parser.parse_args(argv)

    try:
        with zipfile.ZipFile(args.source) as archive:
            code = expected_code(archive)
            before = read_entry(archive, SLICE_INFO)
        after = patch_slice_info(before, code)
        if args.check:
            print(f"OK: {code}" if after == before else f"EMPTY: must be {code}")
            return 0 if after == before else 1
        if args.output.exists():
            raise PatchError(f"{args.output} exists already")
        write_copy(args.source, args.output, after)
    except (PatchError, OSError, UnicodeDecodeError, zipfile.BadZipFile) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    print(f"wrote {args.output} with printer_model_id {code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
