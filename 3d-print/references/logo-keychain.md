# Two-color logo keychain

The numbers are practical values for a 0.4 mm nozzle and PLA.

## Input

- Use the mark without the wordmark. Thin letters fail at 40 mm.
- Get a vector file if there is one. If you download a picture, check its type with `file`: a
  website can return an HTML page under an image name.
- Make sure that the person can use the logo.

## Geometry

- Base: 2.4 mm in color 1. Logo: raised 0.8–1.0 mm in color 2. Flat, with no supports.
- Outline: a circle, or the shape of the mark with a 2 mm offset. Select the stronger one. Round
  the corners.
- Keyring hole: 4.5 mm in diameter, with a wall of 2–2.5 mm. Put it at an edge, away from the logo.
- Size: 40–45 mm.
- **Minimum line 0.8 mm, minimum gap 0.6 mm.** Line-art logos often have lines of 1 % of the
  width: 0.4 mm at 40 mm. Make these lines thicker with a vector offset, and remove the smallest
  details. An offset makes the gaps narrower, so check both values again.

Export the final mark as a PNG with a transparent background, then measure it:

```bash
python3 scripts/check-min-feature.py mark.png --width-mm 36
```

`--width-mm` is the printed width of the mark itself, not of the keychain. The script needs
`numpy` and `Pillow`. All colors count as one shape.

## Plate and slicing

- Put several pieces near the center of the plate, 8 mm or more apart.
- Obey `printer.md` for the prime tower, ironing and `printer_model_id`.
- The colors are on different layers, so the print needs only one color change. If the preview
  shows more, look for logo parts that go down into the base.
- One 40 mm piece needs approximately 15–20 minutes and 4–5 g.

## Report before the start

Add these to the report in `SKILL.md`: the measured minimum line and gap, and a picture of the
plate with the tower.
