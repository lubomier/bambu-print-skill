# Printed masters for plaster slip-casting molds

You print the **master** (the positive shape) and the **mold box**. You pour plaster around the
master. The dry plaster mold then takes the liquid clay (slip). The printed parts do not touch the
slip, so you can make a new mold from the same master.

The numbers are practical starting values. The datasheets of the plaster and the slip have
priority.

## Ask first

- The final size after firing, and the volume if it is a vessel.
- The slip and its total shrinkage from the datasheet.
- Functional or decorative. For a functional part, keep only the features that have a task: draft,
  registration keys, a grip edge.
- A product photo shows the principle and the approximate size. It is not a specification.

## Design

- **Shrinkage is a parameter.** Use the datasheet value. If there is none, start with 12 % and
  make a test piece. Divide, do not add: `master = final / (1 − shrinkage)`. For 12 %, the factor
  is 1.136, not 1.12.
- **Undercuts:** a shape with no undercut can use a one-piece mold. Divide a shape with a flange or
  an undercut into two or more mold parts with registration keys.
- Add draft to vertical walls. Hard printed walls do not bend, and the plaster can break at the
  corners. Approximately 5° makes the release easier.
- Add a pour opening with a reserve of slip, because the level falls during the cast.
- Design the box walls, the base board, the keys and the clamps as separate flat parts.

## Print

- PETG is the safer material for masters and boxes. Plaster becomes warm when it sets, and PLA
  softens at a lower temperature. PLA can work for small, thin pours.
- Print the master at 0.12–0.16 mm with more walls. Each layer line goes to each cast, so sand or
  coat the visible surfaces.
- Apply a release agent, for example mold soap, before you pour the plaster.

## Use

- Let the plaster mold dry fully before the first cast.
- A mold becomes wet with each cast. Plan 2–3 casts for each mold in one day, then let it dry.
- For food contact, use a glaze that its manufacturer declares food-safe, and fire it as specified.
  A printed part is not a food-safe replacement.

## Deliver

- The parametric source, one STL for each printed part in its print orientation, and renders of the
  product, a section and the mold assembly.
- A short guide: the dimensions, the shrinkage, the steps and a shopping list.
- The result of these checks: each mesh is watertight, each part fits the build volume, and the
  mating parts have clearance.
