# Simulate the dog

## Why

James Bruton's `dog02` ships as two STEP exports and one Arduino sketch.
Neither is the machine. The STEP is a frozen pose: every part sits at one
placement, nothing declares a joint, and an upstream "part" is a bag of
loose solids rather than a printed piece. The sketch is the other half —
six servos, four diagonal-pair walk sequences, a 200 ms step time — with
no geometry to move.

Nothing in the repository answers the questions a builder actually has:

- Each leg is a two-link parallelogram. Do the two links really stay
  parallel, so the foot pad stays flat on the floor through the swing —
  or does the foot tip as the leg rises?
- The sketch swings a leg servo 800 µs off its rest pulse. Does the leg
  have that much room, or does the link foul the chassis bracket first?
- The two chassis plates carry one diagonal leg pair each and move
  relative to each other. Over the slide and turn the sketch commands,
  do the plates stay overlapped and do the four legs stay clear of each
  other and of the body?
- At rest, do all four foot pads lie in one plane? A printed machine
  that rocks on three feet is the commonest failure of a four-legged
  design, and nothing in the export says.
- `walk forward` lifts a diagonal pair, slides, plants, then lifts the
  other pair and slides back. Does that sequence ever drive a raised
  foot through a planted one?

This change reads the export into the machine it makes, drives it from
the sketch's own six servos, and proves the assembly with contracts.

## What Changes

- A `simulation/` package in this repository, on top of the CAD and the
  sketch, editing neither.
- The `dog02_9g` export becomes one node per solid — the honest
  printed-piece unit, since upstream products bundle several pieces
  (a link is two plates, a lower leg is two cheeks plus a foot pad, the
  battery sits inside its holder). Each is loaded from a single-product
  STEP derived from the untouched original at build time into an
  ignored directory.
- Six drivers in the builder's own terms: `front_left`, `front_right`,
  `back_left`, `back_right` leg swing in degrees, `slide` in mm and
  `turn` in degrees between the two chassis plates.
- Six instructions replaying the sketch's own poses: `Rest`, `Lift A`,
  `Lift B`, `Slide Fore`, `Slide Aft`, `Turn`.
- Contracts: the parallelogram holds the foot level; the leg swing is
  bounded by what the brackets admit; the four pads are coplanar and on
  the floor at rest; the plates stay overlapped across slide and turn;
  a scenario walks the sketch's forward sequence and its turn sequence
  at the sketch's own 200 ms step time, sampling interference; the
  framework's two integrity nets, with the upstream's own overlaps
  carried as a measured inventory rather than an epsilon.
- Capabilities: `leg-parallelogram`, `chassis-plate-joint`,
  `standing-stance`, `gait-playback`.

## Impact

- Adds `pyproject.toml` (`[tool.solid-node] model`, `[tool.libresolid-studio]
  profile`), `simulation/`, and a `.gitignore` covering `_build/`,
  the derived parts directory and snapshots.
- `CAD/`, `DogCode/`, `LICENSE` and `README.md` are untouched. The
  layer never edits, repairs or reformats an upstream file.
- MIT licensed, so the geometry is redistributable; the derived
  single-product STEP files are still generated rather than committed,
  because they are a build product of the original.
- Out of scope, with reasons:
  - **`dog02_large`.** Its export fuses each whole leg into one product
    of eight solids, so the hip cannot be articulated without cutting
    upstream geometry, which this layer may not do. The 9g export keeps
    the links separate and is the one modelled.
  - **The sketch's record-and-playback mode.** The eight-motion
    programming UI is button state, not mechanism.
  - **Servo bodies, screws, nuts and wiring.** Not drawn upstream and
    not needed to answer the questions above.
