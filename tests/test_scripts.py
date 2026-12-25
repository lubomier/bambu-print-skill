"""Offline tests for the skill scripts. They never contact a printer."""

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw
    import numpy  # noqa: F401  (check-min-feature.py needs it)
except ImportError:
    Image = None

SCRIPTS = Path(__file__).resolve().parent.parent / "3d-print" / "scripts"
SLICE_INFO = "Metadata/slice_info.config"


def run(script, *args):
    command = [sys.executable, str(SCRIPTS / script), *map(str, args)]
    return subprocess.run(command, capture_output=True, text=True, timeout=120, check=False)


class TempDirCase(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.dir = Path(holder.name)


class PatchPrinterModelId(TempDirCase):
    def sliced(self, *codes, model="Bambu Lab P1S"):
        """Write a small sliced file. A code of None leaves the metadata line out."""
        plates = ""
        for index, code in enumerate(codes, 1):
            line = "" if code is None else f'    <metadata key="printer_model_id" value="{code}"/>\n'
            plates += f'  <plate>\n    <metadata key="index" value="{index}"/>\n{line}  </plate>\n'
        path = self.dir / "in.gcode.3mf"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("Metadata/plate_1.gcode", "G28\nG1 X10\n" * 500)
            archive.writestr("Metadata/plate_1.gcode.md5", "0123")
            archive.writestr("Metadata/project_settings.config", json.dumps({"printer_model": model}))
            archive.writestr(SLICE_INFO, f"<config>\n{plates}</config>\n")
        return path

    def patch(self, source):
        target = self.dir / "out.gcode.3mf"
        return run("patch-printer-model-id.py", source, "-o", target), target

    def test_fills_every_empty_plate_and_keeps_the_rest(self):
        source = self.sliced("", "C12", None)
        result, target = self.patch(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(source) as old, zipfile.ZipFile(target) as new:
            self.assertIsNone(new.testzip())
            self.assertEqual(old.namelist(), new.namelist())
            for name in old.namelist():
                if name != SLICE_INFO:
                    self.assertEqual(old.read(name), new.read(name))
            self.assertEqual(new.read(SLICE_INFO).count(b'"printer_model_id" value="C12"'), 3)

    def test_uses_the_printer_the_file_was_sliced_for(self):
        result, target = self.patch(self.sliced("", model="Bambu Lab A1 mini"))
        self.assertEqual(result.returncode, 0, result.stderr)
        with zipfile.ZipFile(target) as archive:
            self.assertIn(b'value="N1"', archive.read(SLICE_INFO))

    def test_check_reports_and_writes_nothing(self):
        source = self.sliced("")
        before = source.read_bytes()
        self.assertEqual(run("patch-printer-model-id.py", source, "--check").returncode, 1)
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(run("patch-printer-model-id.py", self.sliced("C12"), "--check").returncode, 0)

    def test_refuses_and_leaves_no_file(self):
        cases = {
            "other printer": lambda: self.sliced("C11"),
            "unknown printer": lambda: self.sliced("", model="Some Printer"),
            "not sliced": lambda: self.sliced(),
        }
        for name, make in cases.items():
            with self.subTest(name):
                result, target = self.patch(make())
                self.assertEqual(result.returncode, 2)
                self.assertIn("error:", result.stderr)
                self.assertFalse(target.exists())
        self.assertEqual([p.name for p in self.dir.iterdir()], ["in.gcode.3mf"])

    def test_refuses_an_existing_output_and_a_bad_archive(self):
        source = self.sliced("")
        self.assertEqual(run("patch-printer-model-id.py", source, "-o", source).returncode, 2)
        source.write_text("not a zip")
        self.assertEqual(run("patch-printer-model-id.py", source, "--check").returncode, 2)


@unittest.skipIf(Image is None, "Pillow and numpy are necessary")
class CheckMinFeature(TempDirCase):
    """The marks are 800 px wide and 40 mm wide, so 1 px is 0.05 mm."""

    def check(self, *boxes, background=(0, 0, 0, 0), ink=(0, 0, 0, 255), size=(900, 500), extra=()):
        image = Image.new("RGBA", size, background)
        draw = ImageDraw.Draw(image)
        for x, y, width, height in boxes:
            draw.rectangle((x, y, x + width - 1, y + height - 1), fill=ink)
        path = self.dir / "logo.png"
        image.save(path)
        return run("check-min-feature.py", path, "--width-mm", 40, *extra)

    def test_solid_shape_passes_in_spite_of_its_corners(self):
        result = self.check((50, 50, 800, 300))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_thin_line_fails_and_is_measured(self):
        result = self.check((50, 50, 800, 100), (50, 300, 800, 8))  # 8 px = 0.4 mm
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"line: ~ 0\.4[05] mm .* TOO THIN")
        self.assertRegex(result.stdout, r"gap: .* OK")

    def test_thin_line_on_a_thick_shape_fails(self):
        self.assertEqual(self.check((50, 50, 400, 300), (450, 200, 400, 8)).returncode, 1)

    def test_narrow_gap_fails(self):
        result = self.check((50, 50, 800, 100), (50, 156, 800, 100))  # 6 px = 0.3 mm
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertRegex(result.stdout, r"gap: ~ 0\.3[05] mm .* TOO THIN")
        self.assertRegex(result.stdout, r"line: .* OK")

    def test_line_and_gap_at_the_limit_pass(self):
        result = self.check((50, 50, 800, 16), (50, 78, 800, 16))  # 0.8 mm line, 0.6 mm gap
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_opaque_dark_on_light_and_invert(self):
        white, black = (255, 255, 255, 255), (0, 0, 0, 255)
        boxes = ((50, 50, 800, 300),)
        self.assertEqual(self.check(*boxes, background=white).returncode, 0)
        result = self.check(*boxes, background=black, ink=white, extra=("--invert",))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_unusable_input_is_an_error(self):
        self.assertEqual(self.check().returncode, 2)  # empty image
        self.assertEqual(self.check((1, 1, 40, 40)).returncode, 2)  # resolution too low
        self.assertEqual(run("check-min-feature.py", self.dir / "no.png", "--width-mm", 40).returncode, 2)


if __name__ == "__main__":
    unittest.main()
