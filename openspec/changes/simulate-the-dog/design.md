# Design: simulate the dog

## Context

The upstream is two files and a sketch.

`CAD/dog02_9g.stp` is a Fusion 360 / ST-Developer AP214 export, 20
products, 19 occurrences, 51 solids. Its structure is:

    dog02_9g v66  (root assembly)
      stub                      1 solid   central cap over the plate joint
      slider2  (sub-assembly)   one chassis half + its diagonal leg pair
        Uleg01 (5)              short link, front-right
        Uleg01 (1) (1)          long link (two plates), front-right
        Lleg (1) (3)            lower leg, front-right
        Uleg01 (3)              short link, back-left
        Uleg01 (2)              long link (two plates), back-left
        Lleg (1) (3) (1)        lower leg, back-left
        COMPOUND                7 solids: the lower plate, two brackets,
                                a foot block and three stray slivers
      slider1  (sub-assembly)   the other chassis half + the other diagonal
        Uleg01, Uleg01 (1), Lleg              front-left
        Uleg03, Uleg01 (4), Lleg (2)          back-right
        COMPOUND                4 solids: the upper plate, two brackets,
                                a foot block
      battery v1                2 solids: the cell, and its holder around it
      COMPOUND                  6 solids: the electronics tower

`DogCode/DogCode.ino` drives six servos on pins 2-7: four leg servos, a
"slider" and a "rotation". It records eight motions from four buttons and
plays them back; each motion is one of four walk sequences that lift a
diagonal leg pair, move the plates, plant, lift the other pair, move
back, plant — six stages of `stepTime = 200` ms each.

`dog02_large.stp` is the same machine for larger servos, exported with
each whole leg fused into one 8-solid product. It is out of scope.

## Coordinates

The machine frame is the export's own; nothing is re-origined.

- **+X** is lateral. The legs sit at x ≈ ±47.5; the chassis plates span
  x ∈ [-45, 45].
- **+Y** is fore-aft, and the direction the legs swing. Front legs are at
  y ≈ -39, back legs at y ≈ +66.
- **+Z** is up. The two chassis plates are 5 mm each and stacked: the
  `slider2` plate occupies z ∈ [-5, 0], the `slider1` plate z ∈ [0, 5].
  The electronics tower rises to z = 80.3, the battery hangs to z = -37,
  and the foot pads bottom out at **z = -88.02**, which is the floor.

Every leg pivot axis is parallel to **+X**, so a leg swings in the YZ
plane. Drivers measure:

| driver | measures | zero |
| --- | --- | --- |
| `front_left`, `front_right`, `back_left`, `back_right` | the leg link's rotation about its own chassis pivot, degrees, positive lifting the foot | the export's own pose |
| `slide` | `slider2`'s plate displaced along +Y relative to `slider1`'s, mm | the export's own pose |
| `turn` | `slider2`'s plate rotated about +Z through the joint centre, degrees | the export's own pose |

## Goals

- The export becomes a machine with six real degrees of freedom, driven
  in the builder's own terms, on top of files this layer never edits.
- Every joint number is read off the parts, not guessed.
- The contracts answer the questions in the proposal, and fail honestly
  where the design or the export is at fault.

## Non-Goals

- Modelling `dog02_large`.
- Modelling servo bodies, fasteners, wiring, or the sketch's recording UI.
- Presenting the export's display solids as print-ready parts.
- Dynamics, contact forces, or gait stability beyond static support.

## Decisions

**D1. The unit is the solid, not the upstream product.** An upstream
"part" is a bag of loose solids: `Uleg01 (1)` is two identical 5 mm
plates 6 mm apart, `Lleg` is two cheeks plus a foot pad plus two small
blocks, `battery v1` is a cell inside its holder. Loading a product as
one node makes `assertNoDisconnectedSolids` fail on almost every node
and hides real interference inside a node the contracts cannot see
into. Each solid therefore becomes its own `StepNode`, which is the
framework's printed-solid unit, and sub-assemblies group them.

**D2. Parts are loaded from single-product STEP files derived at build
time.** The export carries **three distinct products all named
`COMPOUND`** — the two chassis halves and the electronics tower — and
`StepNode.part` selects by name only, so those three (150 003 mm³ of
the machine's 359 786 mm³) cannot be named at all:

    dog02_9g.stp has 3 products named 'COMPOUND'; the name is ambiguous

`simulation/tools/split_step.py` therefore writes one single-product
STEP per solid into an ignored `simulation/parts/` at build time, so
each node's file holds exactly one candidate product and needs no
`part` at all. The original is opened read-only and never rewritten.
See "Findings for the framework".

**D3. Each leg is a parallelogram, measured, not assumed.** Every leg's
two links carry pivot holes of r = 1.60 mm on axes parallel to X. For
the front-left leg the short link's holes are at (y, z) = (-38.7, -15.3)
and (-15.7, -48.1); the long link's at (-52.7, -29.3) and (-29.7, -62.1).
Both links are the same vector **(Δy, Δz) = (+23.0, -32.75)**, length
**40.06 mm**, and their chassis pivots are offset by exactly
**(-14.0, -14.0)**, as are their lower-leg pivots. All four legs repeat
those two numbers. The lower leg is therefore carried on a true
parallelogram and **translates without rotating**: the foot pad keeps
its orientation through the whole swing. The model moves a leg by
rotating both links about their own chassis pivots by the driver angle
and translating the lower-leg solids by `R(θ)·L - L`.

**D4. The leg driver is the link angle, not the servo pulse.** The
sketch commands microseconds (rest 1800 or 1200, lifted 1000 or 2000 —
an 800 µs excursion) and never states its servo's degrees-per-µs, nor
whether a horn linkage reduces it. Inventing a scale would put a made-up
number in the machine's control surface. The driver is the physical link
angle in degrees, zero at the export's own pose; the sketch's 800 µs
lift is mapped onto it by one constant stated in `simulation/layout.py`
and recorded as a finding once the geometric swing limit is measured.

**D5. The plate joint carries both the slide and the turn.** The two
chassis plates are coincident 90 × 135 mm rectangles stacked in Z, each
cut to a shape that is the other's 180° rotation about a centre at
**(x, y) = (-0.1, 7.6)**: the `slider2` plate ends in a convex arc of
r = 30.11 mm about that centre, the `slider1` plate in one of
r = 33.67 mm, and the `slider2` plate carries an r = 2.0 mm hole exactly
on it. The tower above is bolted through two r = 2.0 mm holes on the
same centreline at y = -15.1 and y = +30.4, whose midpoint is y = 7.65 —
the joint centre. The arcs establish the turn axis beyond doubt. They do
not by themselves prove a prismatic freedom, and no fastener is modelled,
so the export alone cannot settle whether the joint also slides. The
sketch is unambiguous that it does — `servo5` is the "slider", and
`walk forward` is a slide with no rotation — so the joint is modelled as
the sketch describes it, a planar 2-DOF joint at the measured centre,
and `chassis-plate-joint` bounds the consequence by requiring the plates
to stay overlapped and clear over the whole commanded range.

**D6. `slider2` moves and `slider1` is held.** The joint is relative, so
one half must be the frame. `slider1` carries the upper plate that the
electronics tower bolts to, so holding it keeps the tower still and
makes the viewer legible.

**D7. Seated parts are an inventory, not an epsilon.** The export
already interferes with itself: the back-left short link overlaps the
lower chassis plate by 17.2 mm³, and the battery cell sits inside its
holder. These are the upstream's own overlaps, not the model's.
`simulation/seats.py` names each overlapping pair with its measured
volume and the contract asserts the set found is exactly that set, so a
new, changed or repaired overlap all fail. No volume epsilon is used
anywhere.

## Findings

Recorded as they are measured during implementation. Established so far:

- **The export's "parts" are not printed pieces.** 20 products hold 51
  solids; a link is two plates, a lower leg five bodies, the battery two.
- **The lower chassis plate carries three stray slivers** of 0.1, 1.5 and
  1.4 mm³ inside its `COMPOUND` product — export debris, not parts.
- **The export interferes with itself** at `Uleg01 (3)` against the lower
  chassis plate, 17.2 mm³, and at the battery cell inside its holder.
- **The sketch's servo-to-leg comment map contradicts itself.** `setup()`
  attaches `servo3` to "front right leg" and `servo4` to "back left",
  while the offset block two dozen lines later calls `servo3` "back left"
  and `servo4` "front right". The walk sequences' own comments disagree
  with both. What is unambiguous, and what the model uses, is that
  `servo1`/`servo2` are one diagonal pair and `servo3`/`servo4` the
  other — which the CAD confirms, each chassis half carrying exactly one
  diagonal pair.

## Findings for the framework

- **`StepNode` cannot select between same-named products.** `part` is a
  name, and this document carries three products named `COMPOUND`. The
  framework's own error lists them with distinct bounds, solid counts and
  volumes, so they are distinguishable — there is simply no way to say
  which one is wanted. Worked around by D2. To be recorded in the shop's
  `docs/warts.md`.

## Risks

- **The slide is inferred from the sketch, not proved by the export**
  (D5). If the real joint is rotation-only, the `slide` driver models a
  freedom the machine does not have. Mitigated by stating it as a
  decision, and by contracts that bound the range rather than assert the
  mechanism.
- **The µs-to-degrees mapping is a stated assumption** (D4), so the
  sketch's poses are reproduced in shape rather than to the degree.
- **Per-solid loading means many nodes**, so builds and exact runs are
  slower than a per-product layer would be. Accepted: it is the unit the
  framework's contracts are defined on.
