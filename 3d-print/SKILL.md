---
name: 3d-print
description: Design parts, slice and safely start prints on a Bambu Lab printer. Use for any 3D print job.
user-invocable: true
---

# 3D print

You take an object from an idea to a finished print on a Bambu Lab printer (P1S, P1P, X1, A1).
Home Assistant with `ha-bambulab` and Bambuddy are optional. A printer is a hot machine in a
person's home: the person decides when it starts.

## Find the setup first

Find out these facts before you plan. Ask only for the facts that you cannot read.

- The printer model, the nozzle diameter and the plate type.
- The connection mode, because it decides what you can control: `references/printer.md`.
- The path to the printer: Bambu Studio, Home Assistant, Bambuddy, or a file for the person.
- The filament that is really in each AMS slot.

## The start gate

A start needs **all three** items. This applies to every start, also to a small or repeated one.

1. **A go from the person for this print.** The person can give it in advance ("print it when it
   is ready"). An advance go is conditional: start only when every check passes. If one check
   fails, stop and ask.
2. **An empty plate.** Take a new camera snapshot immediately before the start and look at it.
   Report what you see: a finished part, filament strings, a tool. The camera does not show the
   full plate, so the person confirms that it is empty. If there is no camera, ask.
3. **A printer that is on, idle and loaded** with the filament that the print needs.

Each start is a real print. Do not start a print as a "test" of a connection, a script or a queue.
Use a status read or a dry run for that. In Bambuddy, a new queue entry can start without a
second question: it needs the same gate.

## Workflow

1. **Collect the request.** Record the function, the size, the colors and the parts that must
   mate. Select small technical values yourself (layer height, wall count) and tell the person.
2. **Design.** Write a parametric source (build123d, CadQuery or OpenSCAD). Export one STL or 3MF
   for each part, in its print orientation. Make sure that each mesh is watertight and fits the
   build volume in `references/printer.md`.
3. **Look at the result.** Render the part and open the picture. Correct it before you slice.
4. **Slice** for the exact printer, nozzle, plate and filament. Obey the slicing section of
   `references/printer.md`.
5. **Check the sliced file:**

   ```bash
   python3 scripts/patch-printer-model-id.py part.gcode.3mf --check
   ```

6. **Report before the start:** the size, the time, the grams for each slot, the color changes,
   the position of the prime tower, ironing on or off, the preview pictures and the plate snapshot.
7. **Pass the start gate,** then start.
8. **Watch the first layer** and each color change through the camera. If the print fails, pause
   it when you have control, and tell the person immediately.
9. **After the print,** tell the person to remove the part. Do not report "done" on the printer
   status only: look at the camera.

If you delegate a part of this work, give the other agent the start gate word for word. Tell it
which task comes first. Keep the start itself with one agent.

## Power

- Do not cut the power during a print, a pause, a preparation or a filament change.
- Cut the power only after the nozzle and the bed are cool: `references/printer.md` has the limits.
- Before you switch the printer on, look for waiting jobs. A queue can start one at power-on.

## Secrets

- Do not print the access code, the serial number or the IP address of the printer. Keep them out
  of git, logs and reports. A raw status report can contain the serial number.
- Keep the printer on a trusted local network. Do not forward its ports to the internet.
- The person logs in to the Bambu account. Do not ask for the password.

## References

- `references/printer.md`: read it before you connect, slice or switch power. It has the
  connection modes, the AMS, the build volumes, the model codes, the prime tower and ironing.
- `references/bambuddy.md`: read it before you use or set up Bambuddy: the queue, accounts, plugs.
- `references/logo-keychain.md`: the recipe for a two-color keychain from a logo.
- `references/plaster-molds.md`: printed masters and boxes for plaster slip-casting molds.
