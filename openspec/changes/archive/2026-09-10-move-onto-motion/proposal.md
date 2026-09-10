# Move the dog onto solid-node's motion layer

## Why

`solid_node.motion` (ADR-087..089) moved ports out of `solid_node.node`
with no re-export, so this model no longer imports:

    ImportError: module 'solid_node.node' has no attribute 'RotationalPort':
    ports and the declared time base moved to 'solid_node.motion.ports'.

Fixing the import is one line per module. The point of this change is the
other half: the machine's motion is written by hand today, and the motion
layer can say most of it in declarations. The dog has three kinds of
motion and the API states them very differently well:

* **The plate joint.** `Dog.simulate()` conjugates the moving half about
  the joint centre by hand — `translate(-C)`, `rotate(turn)`,
  `translate(C + slide)` — the exact arithmetic `Revolute(at=...)`
  replaces.
* **The four leg swings.** Each is one angle reaching a leg through two
  forwarded ports and a `for` loop over a class table (`LINKS`), which
  turns three or four link bodies about two chassis pivots. Every one of
  those is a `Revolute` on the body that turns.
* **The parallelogram carry.** Each leg's lower assembly — cheeks, toe
  block, shin, foot pad, and the three screws on their axes — is
  *translated* by `R(swing)·span − span` and never rotates. That is one
  coordinate, but it is not one coordinate on one axis, and the motion
  API as it stands cannot declare it.

The third one blocks the change: see **Known gaps**. This proposal states
the whole target so it can be built the moment the primitive exists, and
recommends that stage B wait.

## What changes

### Stage A (do now)

Imports only, in `simulation/leg.py` and `simulation/chassis.py`:

    from solid_node.motion.ports import RotationalPort

Nothing else moves; `solid_node.node.AssemblyNode`, `StepNode`,
`solid_node.math`, `solid_node.simulation` and `solid_node.parameters`
are unaffected. `simulation/dog.py`, `parts.py`, `hardware.py`,
`fasteners.py`, `seats.py`, `layout.py` and the tests import nothing that
moved.

### Stage B (blocked; stated in full)

**Joints to declare — 35, all numbers already in `simulation/layout.py`,
every one of them measured off `dog02_9g.stp` and recorded there.**

Every part is a `StepNode` holding the export's own coordinates and no
assembly applies a rest placement to a leg or to a part, so each body's
parent frame *is* the export frame: an `at=` below is the same number the
hand-written `translate()` uses today, with no inversion to do.

1. `MovingHalf.pivot = Revolute(axis=(0, 0, 1), at=(JOINT_CENTRE_X, JOINT_CENTRE_Y, 0), range=(-TURN_MAX, TURN_MAX), unit='deg')`
   — `layout.JOINT_CENTRE_X/Y = (-0.09321, 7.60298)`, the mean of the two
   plates' arc centres (r = 30.11082 and 33.67284, agreeing to 0.001 mm).
2. `MovingHalf.slide = Prismatic(axis=(0, 1, 0), range=(-SLIDE_MAX, SLIDE_MAX), unit='mm')`
   — the channel runs fore-aft in the export's own frame; `SLIDE_MAX = 16.0`
   is the stated modelling choice of decision D8, not a measurement.
   **These two must compose pivot-innermost** (see Known gaps).
3. Thirteen link `Revolute`s, one per body that turns, declared on the
   part classes in `simulation/parts.py`, all
   `axis=(1, 0, 0), range=(0, LEG_SWING_MAX), unit='deg'`, anchored at
   `(0, *PIVOT)` from `layout`:

   | leg | bodies | anchor |
   |---|---|---|
   | front_left | `short_link` | `FRONT_SHORT_PIVOT (-38.6569, -15.3431)` |
   | front_left | `long_link_inner`, `long_link_outer` | `FRONT_LONG_PIVOT (-52.6534, -29.3354)` |
   | front_right | `short_link` | `FRONT_SHORT_PIVOT` |
   | front_right | `long_link_inner`, `long_link_outer` | `FRONT_LONG_PIVOT` |
   | back_left | `short_link`, `short_link_sliver` | `BACK_SHORT_PIVOT (66.4458, -15.3642)` |
   | back_left | `long_link_inner`, `long_link_outer` | `BACK_LONG_PIVOT (52.4492, -29.3564)` |
   | back_right | `short_link` | `BACK_SHORT_PIVOT` |
   | back_right | `long_link_inner`, `long_link_outer` | `BACK_LONG_PIVOT` |

   These are exactly the `(name, pivot)` pairs of each leg's `LINKS`
   table, moved from the leg to the body that turns; the x component of
   the anchor is irrelevant to a rotation about X and is written `0`.
   `LEG_SWING_MAX = 17.0` is the swept clearance limit set by the
   malformed back-left leg.
4. Twenty carry joints, five per leg (`cheek_outer`, `cheek_inner`,
   `toe_block`, `shin`, `foot_pad`) — **the primitive that does not
   exist.** Wanted, per body:

       carry = Orbit(axis=(1, 0, 0), at=(0, *SHORT_PIVOT),
                     radius=LINK_LENGTH, phase=SPAN_PHASE, unit='deg')

   one coordinate, an angle; the body translates along the circle of that
   radius about that line and its attitude is untouched. The numbers are
   `layout.LINK_SPANS[leg]` read as polar: front_left, front_right and
   back_right span `(22.9431, -32.7661)` = **40.0000 mm at −55.000°**,
   back_left spans `(22.8404, -32.7450)` = **39.9239 mm at −55.104°** —
   the 0.076 mm short leg, which is why the radius is per leg and not a
   constant. This is exactly `swung_offset()` today.

**Coordinates that stay ports — 4.** `Leg.swing` (`RotationalPort(unit='deg')`)
stays: the leg assembly is not a body that moves, it is the input the
four link joints and five carry joints share. It is declared once per leg
class rather than on the `Leg` base, so each leg's class body can name it
in its own wirings.

**Relations and wirings.**

* Six root relations, stated in `Dog`'s class body, replacing all of
  `Dog.simulate()`. Both ends named:

      front_left.drives(held.front_left.swing)      # Driver deg -> Leg.swing deg
      back_right.drives(held.back_right.swing)      # Driver deg -> Leg.swing deg
      front_right.drives(moving.front_right.swing)  # Driver deg -> Leg.swing deg
      back_left.drives(moving.back_left.swing)      # Driver deg -> Leg.swing deg
      turn.drives(moving.pivot)                     # Driver deg -> MovingHalf.pivot (Revolute) deg
      slide.drives(moving.slide)                    # Driver mm  -> MovingHalf.slide (Prismatic) mm

  All six are identity: `ratio=1`, `offset=0`, no `law=`, because the
  drivers were deliberately declared in the parts' own physical units
  (`layout.us_to_swing/us_to_slide/us_to_turn` convert the sketch's
  microseconds once, at instruction level, and stay where they are).
* Thirty-three wirings inside the four leg classes, one per moving body,
  each handing the leg's own `swing` to the child's declared coordinate:

      short_link      = FrontLeftShortLink(turn=swing)        # Leg.swing deg -> Revolute deg
      long_link_inner = FrontLeftLongLinkInner(turn=swing)    # ... 13 in all
      cheek_outer     = FrontLeftCheekOuter(carry=swing)      # Leg.swing deg -> Orbit deg
      ...                                                     # ... 20 in all

  If the framework refuses a plain port as a wiring source, the identical
  fallback is one relation per body in the same class body
  (`swing.drives(short_link.turn)`), 33 relations instead; the pose is the
  same either way and no ratio changes.

**Derived coordinates: none.** Nothing in this machine is a sum or
difference of two coordinates: one angle per leg, one angle and one
length for the plate joint, every transmission 1:1.

**Ports that disappear — 4 forwarding ports.**
`HeldHalf.front_left_swing`, `HeldHalf.back_right_swing`,
`MovingHalf.front_right_swing`, `MovingHalf.back_left_swing` exist only to
carry the root's driver one level down; the root's relations reach
`held.front_left.swing` by path instead.

**`simulate()` that shrinks.**

* `Dog.simulate()` (9 lines) → gone; six relations in the class body.
* `HeldHalf.simulate()` and `MovingHalf.simulate()` (2 lines each) → gone.
* `Leg.simulate()` (10 lines) → the three-line fastener loop only, unless
  the fan-out primitive lands too, in which case it goes as well and
  `Leg` keeps only `render()`.

**Hand-written frame inversion that leaves.** The whole of the plate
joint: `translate([-JOINT_CENTRE_X, -JOINT_CENTRE_Y, 0])`,
`rotate(self.turn, [0, 0, 1])`,
`translate([JOINT_CENTRE_X, JOINT_CENTRE_Y + self.slide, 0])` in
`Dog.simulate()`, and the per-link
`translate([0, -pivot_y, -pivot_z]) / rotate / translate([0, pivot_y, pivot_z])`
in `Leg.simulate()` — thirteen conjugations written once as a loop, one
`at=` each after this change.

**Class tables that leave.** `Leg.LINKS` and `Leg.CARRIED` are
declarations wearing a data-table disguise; both disappear into the
wirings. `Leg.SPAN_KEY` and `swung_offset()` survive only as long as the
fastener loop does.

## What does not change

* The six drivers, their defaults, ranges and units, and their names.
* All six `instructions` and their durations; `SKETCH_STEP_TIME`, and the
  three microsecond→physical conversions in `layout.py`.
* Every part's rest placement: no `render()` is touched anywhere.
* **The node tree.** No intermediate `LowerLeg` assembly is introduced,
  tempting though it is (it would turn twenty carry joints into four).
  `simulation/seats.py` keys every contact and bite pair on dotted leaf
  paths (`moving.back_left.short_link`), `test_dog.leaves()` builds those
  paths, and `test_dog.rigid_group()` reads them; inserting a node would
  rewrite about forty measured constants for no geometric gain.
* Every measurement: `layout.py`, `seats.py`, `fasteners.SITES` and
  `docs/measurements.md` are untouched.
* Every test file and every assertion (see **Tests**).
* Every pose. The acceptance is leaf-by-leaf world matrices identical,
  maximum deviation 0.

## Known gaps

Three, and the first two are why this proposal recommends **deferral**
after stage A, in line with the campaign rule that a missing primitive
defers the project.

1. **A body carried on a parallelogram has no joint.** Five bodies per
   leg translate through `R(θ)·s − s` with fixed attitude: one
   coordinate, two coupled components, not one coordinate on one axis.
   The API can only state it as *two* `Prismatic` joints per body — one
   on Y, one on Z — driven by two `law=` callables computing
   `span_y·cos θ − span_z·sin θ − span_y` and
   `span_y·sin θ + span_z·cos θ − span_z`. That is 40 joints and 40 laws
   where the machine has 4 freedoms, states one freedom as two, needs a
   law per component that no one can read as a mechanism, and offers no
   inverse. It is not the simplest expressive statement; it is worse than
   the three lines it replaces. The sentence this project wants is the
   `Orbit` OpenCycloid already asked for — *a carried body whose attitude
   the orbit leaves alone* — used here as the leg's only carrier:

       cheek_outer = FrontLeftCheekOuter(
           carry=Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                       radius=40.0000, phase=-55.000, unit='deg'))

   Second sighting of the primitive, and the first project where it is
   the *only* way to state the motion rather than a tidier one.
2. **Two joints on one body compose in binding order.** `MovingHalf`
   carries two freedoms against the ground — it turns about the joint
   centre *and* slides along the channel — and the two do not commute:
   the machine's pose is `T(slide·ŷ)·R(turn)` (slide in the held half's
   frame, not the turned one), and the other order swings the slide
   direction by up to 11°, about 3 mm at the pads. Two joints state it,
   but the joints spec composes joint motion in the order the coordinates
   were *bound*, which here is the solver's declaration order within a
   pass: correct by accident, invisible in the class, and silently
   reversible by anything that changes when a coordinate is bound. Same
   gap OpenCycloid was deferred for. Wanted, either a stated contract
   that the joints of one class compose in DECLARATION order innermost
   first, or an explicit ordering keyword:

       class MovingHalf(AssemblyNode):
           pivot = Revolute(axis=(0, 0, 1), at=(JOINT_CENTRE_X, JOINT_CENTRE_Y, 0),
                            range=(-TURN_MAX, TURN_MAX), unit='deg')
           slide = Prismatic(axis=(0, 1, 0), range=(-SLIDE_MAX, SLIDE_MAX),
                             unit='mm')   # applied outside the pivot

3. **A relation cannot fan out over list-held children.** Each leg's
   three fasteners (`<leg>_ankle`, `<leg>_knee_long`, `<leg>_knee_short`)
   are declared as `fasteners = [fastening(name) for name in LEG_SITES[...]]`,
   and the couplings spec refuses a path through a repeated or list-held
   child at class definition. All twelve ride with the carried group, so
   they stay bound in the `for` loop in `Leg.simulate()` even after the
   carry primitive lands. Wanted:

       fasteners.drives(...)   # or: swing.drives(fasteners.carry)

   fanned over the list-held declarations. Third sighting of OpenCycloid's
   fan-out gap, here over a list rather than a `.repeat()`.

Nothing else was found: the joint anchors are all genuine pivots stated in
a frame the parent owns, so the own-placed-origin wart does not bite here,
every relation of this machine is stateable in one class body, and no
node reads its own derived coordinate.

**Recommendation: defer.** Do stage A, commit it with this proposal, and
hold stage B until gap 1 (and preferably 2) has a primitive. Gap 1 alone
leaves the whole of the leg motion — the machine's entire reason for
being a parallelogram — hand-written or stated eightfold; gap 2 makes the
only two-freedom body in the model depend on an unstated ordering.

## Pre-existing state

`git status` in this repository is **clean** on branch `main` at
`44bfa9c openspec(fasten-the-dog): archive the change and sync the specs`.
There is no uncommitted work and no untracked file outside the ignored
`_build/`, `_build.lock` and `screenshot.png`. Stage 0 of the campaign
protocol is therefore a no-op here; the stage A commit is the first.

## Tests

`simulation/test_dog.py` declares six suites (34 tests including the
`LegContracts` mixin), driven entirely through `Dog.set_state(**REST)` and
geometry. **No test reads a port, a driver object or `declared_ports`**,
so the port removals are invisible to them.

* `ParallelogramTest` (10, mixed in from `leg_contracts.py`) — the
  parallelogram measured off the export and off the model: spans, knee
  bore radii, pin registration, pivot offsets, and three motion claims —
  the foot pad never rotates, the foot travels on its own link circle,
  the foot lifts monotonically. `test_each_link_turns_about_its_own_chassis_pivot`
  is the direct check of the thirteen `Revolute` anchors; it should stay
  green unchanged and is the best single witness that stage B is right.
* `StanceTest` (5) — `test_at_rest_the_model_is_the_export` compares all
  51 printed solids to the export's assembled placement and **asserts the
  count**; it is why the node tree must not gain a level.
* `FastenerTest` (6) — the site table re-read off the CAD, screw
  placement, nuts, and two `assertAssemblySupported` proofs.
* `JointTest` (4) — the plate joint: the turn axis is the joint centre,
  the turn does not move the held half, the slide is pure fore-and-aft,
  the plates stay engaged. These four are the acceptance for gap 2: they
  pass only if the two joints compose pivot-innermost.
* `IntegrityTest` (3) — solid and assembly integrity over swept poses,
  plus `test_time_alone_moves_nothing`: the refactor must not introduce a
  time base or a `Time` declaration.
* `GaitScenarioTest` (2) — the sketch's two sequences through the
  `instructions`, checking clearance every half step.

**Tests I expect to need a change: none.** Poses are identical by
construction and no assertion touches the machinery being replaced. Two
things would force one, and both are avoided above rather than accepted:
introducing an intermediate leg node (breaks `seats.py`'s pair paths,
`leaves()` and the 51-solid count) and renaming a leg attribute or a
driver (breaks `PAD_PATHS`, `LEG_PATHS`, `REST` and every instruction).
The orchestrator decides if the implementer hits something else; the
implementer must stop rather than edit a test.

## Deferred (2026-09-09)

The orchestrator deferred stage B of this change until the framework has
a carried-body (orbit) joint and states the composition order of several
joints on one body — both recorded in `solid-node/workflow/warts.md`
("Motion catalogue refactor, 2026-09-09"), as **Known gaps** 1 and 2
above describe for this project. Stage A (imports fixed, baseline
captured, poses captured) is committed on its own so the project keeps
running meanwhile; stage B, section 3 and 4 of `tasks.md`, waits for
those primitives.
