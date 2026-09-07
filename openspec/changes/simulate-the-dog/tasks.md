# Tasks: simulate the dog

Ground-up: the parts source, then a foot, then a leg, then a chassis
half, then the machine. Every group leaves the root building green.

## 1. The manifest and the parts source

- [ ] 1.1 Add `pyproject.toml` with `[tool.solid-node] model =
      "simulation.dog:Dog"` and `[tool.libresolid-studio] profile =
      "builder"`; add `.gitignore` for `_build/`, `simulation/parts/`,
      `snapshot*.png`, `screenshot.png`.
- [ ] 1.2 Write `simulation/tools/split_step.py`: open
      `CAD/dog02_9g.stp` read-only and write one single-product STEP per
      solid into `simulation/parts/`, named `<product-slug>_s<N>.step`,
      each product labelled so the file holds exactly one candidate.
      Idempotent; regenerates only what is missing or stale.
- [ ] 1.3 Contracts red: `test_tools.py` asserts the split reproduces
      every solid of the source — same count, and each output's volume
      and bounds matching the corresponding source solid within 1e-6.
- [ ] 1.4 Run the split; contracts green. Record the solid inventory in
      `docs/measurements.md`.
- [ ] 1.5 `simulation/layout.py`: the measured pivot table, the joint
      centre, the floor plane, the seat clearance constant, and the
      sketch's pulse values with the stated µs-to-degrees constant.
- [ ] 1.6 A root that already renders: `simulation/dog.py` with a `Dog`
      loading every solid at its document placement, no motion.
      `solid build`; look at a snapshot.

## 2. The foot and the lower leg

- [ ] 2.1 Contracts red: `test_leg.py` — the foot pad's underside is
      planar and at z = -88.02; the lower leg's three pivot holes are
      colinear at the measured 19.87 mm pitch.
- [ ] 2.2 `simulation/leg.py`: `LowerLeg`, grouping the five solids of
      one `Lleg` product at their document placement. Contracts green.
- [ ] 2.3 Mutation: displace one cheek 1 mm in Z; confirm the colinearity
      contract fails. Revert; confirm green.

## 3. The leg

- [ ] 3.1 Contracts red: the two links span the same vector within
      0.05 mm and 0.1 degrees, 40.06 mm long; the chassis-pivot offset
      equals the foot-pivot offset; the pad stays level within
      0.1 degrees across the swing; the pad rises at least 8 mm.
- [ ] 3.2 `Leg` in `simulation/leg.py`: the two links and the lower leg,
      a `swing` `RotationalPort`, links rotating about their own chassis
      pivots and the lower leg translating by `R(θ)·L - L`.
      Contracts green.
- [ ] 3.3 Measure the geometric swing limit: sweep until a link or the
      lower leg first fouls the bracket or plate; record the angle in
      `docs/measurements.md` and in design.md *Findings*. Set the
      declared range from it and from the sketch's commanded lift,
      recording which of the two binds.
- [ ] 3.4 Contracts: the leg is clear across the declared range, and
      fouls past it.
- [ ] 3.5 Mutation: give the long link a 2 mm longer span in node code;
      confirm the parallelogram and pad-level contracts fail. Revert.

## 4. The chassis half

- [ ] 4.1 Contracts red: a half carries exactly two pads, on opposite
      corners of the stance.
- [ ] 4.2 `simulation/chassis.py`: `ChassisHalf`, the plate solids, the
      two brackets, the foot block and its two `Leg` children, with a
      `swing` port per leg. Two instances, one per half, differing only
      in which solids and which legs they take. Contracts green.
- [ ] 4.3 Mutation: swap one leg between halves; confirm the diagonal
      contract fails. Revert.

## 5. The machine

- [ ] 5.1 Contracts red in `simulation/test_dog.py`: the pads are
      coplanar within 0.05 mm at z = -88.02; the stance is square within
      5 mm; the turn axis is the vertical through (-0.1, 7.6) within
      0.05 mm; the turn does not move the held half; the slide is pure
      +Y; the plates keep 400 mm² of overlap at every range corner.
- [ ] 5.2 `Dog` in `simulation/dog.py`: the two halves, the tower, the
      battery and the stub; six drivers (`front_left`, `front_right`,
      `back_left`, `back_right`, `slide`, `turn`) with their measured
      ranges; every leg port bound, moved or held at zero alike; the
      moving half slid and turned about the measured centre.
      Contracts green.
- [ ] 5.3 `simulation/seats.py`: the measured inventory of the export's
      own overlapping pairs — `Uleg01 (3)` against the lower plate at
      17.2 mm³, the battery cell inside its holder — each with its
      volume. Contract: the overlap set is exactly the inventory.
- [ ] 5.4 The six instructions, with durations taken from the sketch's
      200 ms step time.
- [ ] 5.5 Integrity contracts: `assertNoDisconnectedSolids` at one
      instant; `assertNoSolidInterference` swept across the drivers;
      `assertAssemblySupported` at rest.
- [ ] 5.6 `ScenarioTest`: the sketch's forward sequence and its turn
      sequence, each stage 200 ms, sampling interference on a cadence
      the durations make honest; plus the run that must fail — a direct
      ramp that drives a raised foot through a planted one, or the
      recorded routing if the design needs one.
- [ ] 5.7 Contract: the timeline alone moves nothing.
- [ ] 5.8 Mutation: flip the sign of the turn about the joint centre;
      confirm the turn-axis and plate-overlap contracts fail. Revert.

## 6. Close

- [ ] 6.1 Full regression, faceted, every node file including the root.
- [ ] 6.2 `solid build`; read `viewer.json` — walk root to leaves,
      confirm the six drivers, the six instructions, every rigid leaf's
      model file, and the symbolic driver ids in the moving operations.
- [ ] 6.3 Snapshots at rest and at one lifted pose, isometric and along
      X; look at them.
- [ ] 6.4 The exact run, once: full regression on the exact kernel.
- [ ] 6.5 README section: how to run it, what the six drivers mean, the
      instructions, the ground-up sequence of models to look at, and
      what the model found in the design.
- [ ] 6.6 Fill each spec's *Purpose*, sync specs, archive the change.
- [ ] 6.7 Record the framework finding in the shop's `docs/warts.md` and
      offer `file-a-wart`. Do not file it.
