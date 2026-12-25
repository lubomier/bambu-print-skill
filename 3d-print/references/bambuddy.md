# Bambuddy: a shared print queue

[Bambuddy](https://github.com/maziggy/bambuddy) is a self-hosted print manager for Bambu Lab
printers: a web app with uploads, MakerWorld import, server-side slicing, accounts, a queue,
the camera, smart plugs and an API. Use it when more people print on one printer and one person
keeps control. It needs LAN Only + Developer Mode (`printer.md`).

Bambuddy changes quickly. These facts come from its source code in December 2026. Check them
against the installed version.

## The queue starts prints

**Treat a new queue entry as a start.** The scheduler sends a waiting job to an idle printer
without a second question, unless one of these holds it:

- **Manual start** on the job.
- **Waiting for review.** Remove the permission *Print Without Review* (`queue:start_unreviewed`)
  from a group. Then each job of that group waits until a person with `queue:update_all` starts
  it. An upgrade gives the permission to every group that could queue, so remove it yourself.
- **Plate confirmation** (`require_plate_clear`, off by default). After a print, the next job waits until somebody
  clicks **Mark plate as cleared** on the printer card. Click it only after you look at the plate.
  It records what a person said; it does not see the plate.

**A job can start by itself at power-on.** When the printer is off, the job waits:

- With an "Auto On" smart plug, Bambuddy switches the printer on and starts the job.
- With no such plug, the job starts after somebody switches the printer on.

So add a job only when the printer is on and the plate is checked, or set manual start. Before you
switch the printer on, read the queue.

## Recommended setup for a family or a club

1. Make a group that can upload and queue, without *Print Without Review*.
2. Turn plate confirmation on.
3. Save a slicer **pipeline** (printer, process, filament, plate type). People then select
   **Run with pipeline**. The pipeline also queues the print: a second "Add to queue" prints the
   part two times.
4. Send a notification for a new job to the person who approves.
5. Write a one-page guide with the exact button names of the selected language. The interface has
   many languages, Czech included, but not Slovak. For example, "Mark plate as cleared" is
   "Označit podložku jako uvolněnou" in Czech.

MakerWorld downloads use the Bambu cloud login of each Bambuddy account. Each person logs in
personally.

## Login with OIDC

- A standards-compliant provider works (Authentik, Keycloak, Pocket ID and others).
- The issuer must be an `https://` address. Bambuddy refuses a private IP address as the issuer.
- Keep automatic user creation off (the default), so that only known people get in. Create each
  account with the exact email address of the provider, then enable the link by verified email.
- Keep one local administrator account for the day when the provider does not work.

Read the live users and groups before you change them. A difference from your notes can be
intentional.

## API keys for an agent

- Give the key only `can_read_status` and `can_queue`. Keep `can_control_printer` off.
- A key queues with the rights of its owner. Use an owner **without** *Print Without Review*:
  then the agent can prepare a job, but a person must start it.

## Smart plug

- Bambuddy supports Tasmota, Home Assistant, REST and MQTT plugs. The MQTT type only reads the
  plug. Use a different type to switch it.
- For Home Assistant, use a token of a separate user without administrator rights.
- **Set the automatic switch-off yourself.** The defaults are a delay of 5 minutes, or a nozzle
  below 70 °C. Neither default looks at the bed. Conservative limits are in `printer.md`.
- Bambuddy does not switch off during an active print. Test the switch-off only on an idle printer.

## Network

Bambuddy does not verify the TLS certificate of the printer for file transfer and the camera. Keep
both on a trusted local network. Do not put Bambuddy on the public internet without a VPN or a
login proxy.
