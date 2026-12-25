# bambu-print-skill

A [Claude Code](https://claude.com/claude-code) skill for **3D printing on Bambu Lab printers**
(P1S, P1P, X1, A1): from the idea and the parametric model to a sliced file and a safe start.

It works with only a slicer. [Home Assistant](https://github.com/greghesp/ha-bambulab) and
[Bambuddy](https://github.com/maziggy/bambuddy) are optional: with them, the agent can also read
the printer status, look at the plate and prepare queue jobs.

## What you get

- **`3d-print/SKILL.md`** — the workflow and the **start gate**: no print starts without your go,
  a look at the plate and a ready printer.
- **`3d-print/references/`** — read on demand:
  - `printer.md`: connection modes, AMS labels, build volumes, slicing, power.
  - `bambuddy.md`: a shared queue for a family or a club, and when it starts a job by itself.
  - `logo-keychain.md`: a two-color keychain from a logo.
  - `plaster-molds.md`: printed masters for slip-casting molds.
- **`3d-print/scripts/`** — two small tools that work on local files:
  - `patch-printer-model-id.py` finds and fills in an empty printer code in a `.gcode.3mf` file.
  - `check-min-feature.py` measures the thinnest line and the narrowest gap of a logo at its
    printed size.

## Install

```bash
git clone https://github.com/lubomier/bambu-print-skill.git
mkdir -p ~/.claude/skills
ln -s "$PWD/bambu-print-skill/3d-print" ~/.claude/skills/3d-print
```

Then ask Claude Code for a 3D print, or run `/3d-print`.

## Requirements

- Python 3.9+. `check-min-feature.py` also needs `numpy` and `Pillow` 9.1+.
- Bambu Studio or a different slicer with a profile for your printer.
- Optional: Home Assistant with `ha-bambulab`, or Bambuddy. The skill has no printer connection of
  its own: the agent uses the tools that you give it.

Control from third-party tools needs LAN Only + Developer Mode on current firmware. Bambu Handy and
cloud prints do not work in that mode. `references/printer.md` has the details.

## The tools

```bash
cd 3d-print
python3 scripts/patch-printer-model-id.py part.gcode.3mf --check
python3 scripts/patch-printer-model-id.py part.gcode.3mf -o part-fixed.gcode.3mf
python3 scripts/check-min-feature.py mark.png --width-mm 36
```

The first tool never changes the source file. It refuses a file that was sliced for a different
printer.

## Safety

- The skill is a set of instructions for an agent. It is not a safety device. Do not leave a printer
  without supervision because an agent watches it.
- If the agent must not start prints, do not give it the rights: `references/bambuddy.md` shows an
  API key that can only prepare jobs.
- Keep the access code, the serial number and the IP address out of git and chats. Keep the printer
  on a trusted local network.

## Tests

```bash
python3 -m unittest discover -s tests   # 12 offline tests, no printer
```

The tests cover the two scripts with generated files. They do not cover a real printer, Home
Assistant or Bambuddy.

## License

MIT — see [LICENSE](LICENSE). This project has no connection to Bambu Lab, ha-bambulab or Bambuddy.
