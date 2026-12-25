# Bambu Lab printer: connection, AMS, slicing, power

An item marked *(field note)* comes from use on a P1S with an AMS. No official source was found
for it, so check it on your printer.

## Connection modes

New firmware has Authorization Control, which limits third-party control. According to
ha-bambulab it starts with P1 `01.08.02.00`, X1C `01.08.05.00` and A1 `01.05.00.00`.

| Mode | Third-party tools | Bambu Handy and cloud |
|---|---|---|
| Cloud | Read the status and switch the chamber light. No other control. | Work |
| LAN Only | Read the status. Control stays limited. | Do not work |
| LAN Only + Developer Mode | Full local control through MQTT and FTP, and the live stream | Do not work |

- Only the person changes the mode, on the printer display. Enable LAN Only first. The Developer
  Mode option appears after that.
- Tell the person what they lose before they change it: Bambu Handy and cloud prints stop.
- After a mode change, read the access code on the display again. **It can change** *(field note)*.
  Update it in each tool that uses it: Home Assistant, Bambuddy, the slicer.
- If a tool shows the status but its controls do nothing, look at the mode first.

## Home Assistant (ha-bambulab)

Entity names depend on the printer name. Look them up; do not guess.

- `sensor.<printer>_print_status`: `idle`, `prepare`, `running`, `pause`, `finish`, `failed`.
- One sensor for each AMS tray, with the attributes `type`, `color` and `tag_uid`.
- A chamber camera entity. It is unavailable while the printer is off.
- A print speed select (Silent, Standard, Sport, Ludicrous). It exists only when the firmware
  permits control, and it is available only during a print. Otherwise use the printer display.

## AMS

- **A spool without RFID has the type and color that somebody entered by hand.** A `tag_uid` of
  only zeros shows such a spool. The label can be old or wrong.
- Report the label and ask which filament is really in the slot. Do not decide from the label.
- The printer uses the filament in the slot, not the color in the file. Assign each part to a slot
  explicitly, and show the person the list "part, slot, color".

## Build volume

Values from the BambuStudio 0.4 mm nozzle profiles, in mm:

| Printer | X × Y × Z | Excluded area |
|---|---|---|
| X1 Carbon, P1S, P1P | 256 × 256 × 250 | 18 × 28 at the front left corner |
| A1 | 256 × 256 × 256 | none in the profile |
| A1 mini | 180 × 180 × 180 | none in the profile |

Leave space for the prime tower and the brim.

## Slicing

- Slice for the exact printer model. G-code for one model is not safe on a different model.
- **Prime tower:** a print with more than one color needs one. Put it 10–15 mm from the nearest
  part (`wipe_tower_x`, `wipe_tower_y`) and keep it small. A tower in a far corner adds travel at
  each color change.
- **Ironing** makes a flat top surface smooth and adds time. Set "Top surfaces" when the person
  wants it. Keep the values of the profile. As an example, a P1S project with PLA at 0.2 mm had a
  flow of 10 %, a spacing of 0.15 mm and a speed of 30 mm/s. Look at the preview: each color must
  get its ironing pass, with no added color change. Report the added time.

### An empty `printer_model_id`

A sliced file has the code of its printer in `Metadata/slice_info.config`. A server-side slicer
can leave the value empty for a 3MF project *(field note)*. Then a tool cannot match the file to
the printer. Check each `.gcode.3mf`, and write a corrected copy if the value is empty:

```bash
python3 scripts/patch-printer-model-id.py part.gcode.3mf --check
python3 scripts/patch-printer-model-id.py part.gcode.3mf -o part-fixed.gcode.3mf
```

The script reads the printer from the file itself. It refuses a file that has a different code:
slice the model again for the correct printer.

| Printer | Code |
|---|---|
| X1 Carbon | `BL-P001` |
| X1 | `BL-P002` |
| X1E | `C13` |
| P1P | `C11` |
| P1S | `C12` |
| A1 | `N2S` |
| A1 mini | `N1` |

For a different printer, read `model_id` in `resources/printers/*.json` of the BambuStudio
repository. Then add the printer to `MODEL_CODES` in the script.

## Power through a smart plug

- Before you switch the plug on, look for waiting jobs in the queue and look at the plate.
- After you switch it on, wait until the print status is not `unavailable`. Use a time limit.
- Switch it off only when the status is `idle`, `finish` or `failed`, and the temperatures are
  low. Conservative limits: nozzle below 50 °C, bed below 40 °C, and 10 minutes after the end.
- Make sure that only one system controls the plug. Two automations can cut a print.
- Do not connect a camera-based failure detector to the plug. Let it pause the print or send a
  message.

## Sources

Checked in December 2026:

- `github.com/bambulab/BambuStudio`: model codes, build volumes, the `slice_info.config` format.
- `github.com/greghesp/ha-bambulab`: firmware versions, entities, the speed select.
- `blog.bambulab.com`: the Authorization Control announcement.
- `wiki.bambulab.com`, pages "LAN Mode" and "Developer Mode": read as search extracts only.
