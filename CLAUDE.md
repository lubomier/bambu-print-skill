<!-- router: Public Claude Code skill for 3D printing on Bambu Lab printers (design, slicing, safe start, optional Home Assistant and Bambuddy), with two offline file tools and tests -->
# Working on this repo

Public, standalone. Keep it free of private hosts, domains, IP addresses, paths, people, printer
names, serial numbers and access codes. Use placeholders such as `sensor.<printer>_print_status`.

## Layout

- `3d-print/` is the skill: `SKILL.md`, `references/`, `scripts/`.
- `tests/test_scripts.py` covers the scripts offline, with generated files.

## Before a commit

```bash
python3 -m unittest discover -s tests
gitleaks detect --no-git --source .   # if it is installed
```

## Rules

- No test and no script may contact a printer, Home Assistant or Bambuddy.
- Keep the start gate in `SKILL.md` strict: a go from the person, an empty plate, a ready printer.
  Other files point to it and do not repeat it.
- Check a fact about Bambu Lab, ha-bambulab or Bambuddy in a primary source before you add it. Mark
  a fact from use only as *(field note)*.
- A printer code goes into the table in `printer.md` and into `MODEL_CODES` in the script. Take it
  from `resources/printers/*.json` in the BambuStudio repository.
- Write instructions in English, in short sentences, with one instruction in each sentence.
