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
two links carry pivot bores on axes parallel to X. For the front-left leg
the short link's bores are at (y, z) = (-38.6569, -15.3431) and
(-15.7138, -48.1092); the long link's at (-52.6534, -29.3354) and
(-29.7104, -62.1014). Both links span **(22.9431, -32.7661)**, length
**40.0000 mm**, and their chassis bores are offset by
**(-13.9965, -13.9922)**, as are their knee bores. Within every one of
the four legs the two links agree to 1e-4 mm. The lower leg is therefore
carried on a true parallelogram and **translates without rotating**: the
foot pad keeps its orientation through the whole swing. The model moves a
leg by rotating both links about their own chassis pivots and translating
the lower-leg solids by `R(theta) . span - span`.

Each leg is modelled at **its own measured span**, not at a shared
nominal, because the back-left leg is not the same part as its siblings
(see Findings).

**D4. The leg driver is the link angle, not the servo pulse.** The
sketch commands microseconds (rest 1800 or 1200, lifted 1000 or 2000 --
an 800 us excursion) and never states its servo's degrees-per-us, nor
whether a horn linkage reduces it. Inventing a scale would put a made-up
number in the machine's control surface. The driver is the physical link
angle in degrees, zero at the export's own pose; `layout.us_to_swing`
maps the sketch's full 800 us lift onto the full swing the parts admit,
so the sketch's poses are reproduced in shape rather than to the degree.

**D5. The plate joint carries both the slide and the turn.** The two
chassis plates are stacked in Z -- the lower occupying z in [-5, 0], the
upper z in [0, 5] -- and each is cut to a shape that is the other's 180
degree rotation about a centre at **(-0.09321, 7.60298)**. The lower
plate ends in a convex arc of r = 30.11082 about that centre and the
upper in one of r = 33.67284; the two centres agree within 0.001 mm, and
the tower above is bolted through two bores whose midpoint is the same
point. The arcs establish the turn axis beyond doubt.

They do not by themselves prove a prismatic freedom, and no fastener is
modelled anywhere in the export. The sketch is unambiguous that the joint
slides -- `servo5` is the "slider", and `walk forward` is a slide with no
rotation -- and the upper plate's central channel is open-ended, which is
what a slide needs. The joint is therefore modelled as the sketch
describes it: a planar 2-DOF joint at the measured centre, turning first
and then sliding along the axis the held plate keeps still.

**D6. `slider1` is the frame; `slider2` moves, and the body is split
between them by measurement.** The export puts the joint cap, the
battery and the tower at the document root, parented to neither half, so
which half carries what had to be measured:

* Swept against the plates, a joint cap carried by the **moving** half
  drives into the upper plate after 2 degrees of turn and 20 mm of slide;
  carried by the **held** half it stays clear through 30 degrees and
  30 mm. A joint built to turn on a 30 mm arc must do the latter, so the
  cap belongs to the held half, and the tower bolted through it goes with
  it.
* The battery holder hangs 0.14 mm under the **lower** plate, and that
  plate carries two r = 1.4 mm bores on the centreline at y = -40.7 and
  y = +14.3, both inside the holder's footprint. The battery bolts to the
  moving half.

So the held half is the upper plate, its two brackets, the front-left and
back-right legs, the joint cap and the tower; the moving half is the
lower plate, its two brackets, the front-right and back-left legs, three
export fragments, and the battery.

**D7. Seated parts are an inventory, not an epsilon.** The export
interferes with itself: the back-left leg's short link shares 17.28173
mm³ with the bracket it hangs on, and its outer long link 9.30991 mm³.
`simulation/seats.py` names both with their exact volumes and the
contract asserts the set found is exactly that set at every state it
sweeps, pinning the volumes at rest. A new, changed or repaired overlap
all fail. No volume epsilon is used.

A second inventory sits beside it. Six pairs that move against each other
are drawn in exact face contact -- the two plates, the cap on the lower
plate, and four links lying flat on their brackets -- so their exact
booleans are degenerate, returning 0 at some states and slivers of 1e-16
to 1e-13 mm³ at others. Those pairs are held below a floating-point floor
of 1e-9 mm³, which is not a clearance and hides nothing at the scale of
the parts involved.

**D8. The slide range is a stated choice, not a measurement.** Nothing in
the export bounds the slide: the upper plate's channel is open at one
end, so parts stay clear through +/-40 mm and the cap still covers 460
mm² of tongue at -30. The bound is the servo's stroke, which the sketch
gives only in microseconds. `SLIDE_MAX = 16.0` is chosen to make a 32 mm
stride against a 105 mm stance, and is recorded as a choice wherever it
appears. The leg swing and the turn, by contrast, are measured limits.

## Findings

What the model found in the design. Every number is in
`docs/measurements.md`.

**The back-left leg is a stale copy.** It differs from the other three in
four independent ways, all consistent with links made from an earlier
revision:

* its links span 39.9239 mm where the other three span 40.0000;
* its knee bores are r = 1.40 where the others are r = 1.60, so an M3 pin
  that passes through any other leg's knee will not enter this one;
* its short link carries a duplicate bore 0.1048 mm off the real one,
  and a 1.5 mm³ fragment on it;
* and its two links sit **inside** the bracket they hang on, sharing
  17.28 and 9.31 mm³ with it -- growing to 18.13 and 10.55 as the leg
  swings.

That last one is what limits the machine: three legs swing 60 degrees
without fouling anything, and the back-left leg reaches the lower plate
at 18, so one malformed leg sets the range for all four.

**No fasteners are drawn anywhere.** Every joint is a bore with nothing
in it. The links hang on the brackets, the lower legs on the links, and
the plates on each other, through holes that hold nothing. The load path
is entirely in M3 hardware the builder buys. This is why the machine's
support cannot be proved: run on the exact kernel,
`assertAssemblySupported` correctly reports that nothing above the feet
has a support path to ground. The feet are grounded and the break is at
the first pin joint above them.

**Nothing has any running clearance.** Six pairs that must move against
each other are drawn touching at exactly 0.000000 mm: the two chassis
plates that slide on each other, the cap on the plate it retains, and
four links on the brackets they pivot on. A printed machine needs a gap
at each. The four legs are not even drawn alike in this respect -- two
touch their brackets, one has a gap, and the back-left pair
interpenetrates.

**Two solids of the electronics tower are non-manifold** at every
tessellation tried, from angular deflection 0.5 down to 0.05. Their mesh
volume changes with precision (19761.6 mm³ at 0.5, 18672.2 at 0.05),
which is what an open shell does. The exact kernel reads them; the
faceted kernel refuses them, so any faceted spatial verdict involving the
tower is unavailable.

**An upstream "part" is not a printed piece.** 20 products hold 51
solids. Worse for a mover, two of the four toe blocks are filed under a
*chassis* product rather than under the leg they sit on -- modelling by
product would have left them behind when their legs moved.

**Four stray fragments** of 0.1, 1.4, 1.5 and 1.5 mm³ sit on pivot bosses
inside the chassis and link products. They are export debris, carried
here as parts rather than quietly dropped.

**The sketch's servo-to-leg comment map contradicts itself.** `setup()`
attaches `servo3` to "front right leg" and `servo4` to "back left", while
the offset block two dozen lines later calls `servo3` "back left" and
`servo4` "front right". The walk sequences' own comments disagree with
both. What is unambiguous, and what the model uses, is that
`servo1`/`servo2` are one diagonal pair and `servo3`/`servo4` the other
-- which the CAD confirms, each chassis half carrying exactly one
diagonal pair.

**`dog02_large` cannot be articulated from its export.** Each whole leg
is one product of eight solids, so its hip has no joint to open without
cutting upstream geometry.

## Findings for the framework

* **`StepNode` cannot select between same-named products.** `part` is a
  name, and this document carries three products named `COMPOUND` -- the
  two chassis halves and the electronics tower, 150 003 mm³ of the
  machine's 359 786. The framework's own error lists them with distinct
  bounds, solid counts and volumes, so they *are* distinguishable; there
  is simply no way to say which is wanted. Worked around by D2.
* **`assertNoDisconnectedSolids` splits each solid's STL** rather than
  reading an exact node's solid count, and the split reaches trimesh's
  hole filling on a non-manifold mesh, which needs `networkx` -- absent
  from the workspace environment. `simulation/test_dog.py` counts
  face-connected components itself instead, which needs no closed mesh
  and covers all 51 solids.

Both recorded in the shop's `docs/warts.md`.

## Risks

- **The slide is inferred from the sketch, not proved by the export**
  (D5, D8). If the real joint is rotation-only, the `slide` driver models
  a freedom the machine does not have. Mitigated by stating it as a
  decision, and by contracts that bound the range rather than assert the
  mechanism.
- **The microsecond-to-degree mapping is a stated assumption** (D4), so
  the sketch's poses are reproduced in shape rather than to the degree.
- **The `standing-stance` capability's support requirement is not met**,
  and cannot be until the fasteners are modelled. The contract records
  the boundary instead of asserting a pass. This is a conflict between
  ratified behaviour and implementation evidence and belongs to the
  pilot: either the hardware becomes a later slice, or the requirement
  is amended.
- **Per-solid loading means 51 nodes**, so builds and exact runs are
  slower than a per-product layer would be. Accepted: it is the unit the
  framework's contracts are defined on.
