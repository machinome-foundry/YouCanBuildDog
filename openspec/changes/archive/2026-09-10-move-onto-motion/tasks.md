# Tasks

Behaviour-preserving throughout: the acceptance is that every leaf's
composed world matrix is unchanged at every pose, so evidence is captured
before the first edit and compared after the last.

Stage B was **blocked** on two missing framework primitives (proposal,
"Known gaps"): a carried-body joint (`Orbit`) and a stated composition
order for two joints on one body. Both landed in solid-node main on
2026-09-10 (ADR-093, ADR-094; archived framework changes
`solid-node/openspec/changes/archive/2026-09-10-joint-composition-order`
and `2026-09-10-orbit-joint`, plan note
`solid-node/workflow/docs/composed-joints.md`), and stage B is now done, on those two
primitives exactly as proposed. Gap 3 (a relation fanning out over a
list-held declaration, the leg's three fasteners) is still open and is
NOT part of this stage: the fastener loop stays hand-written, per
task 3.6's own fallback.

## 0. Pre-existing state

- [x] 0.1 Confirm `git rev-parse --show-toplevel` is this repository and
      `git status` is clean at `44bfa9c`. It was clean when the proposal
      was written, so there is nothing to commit; if something appeared,
      commit it as `chore: commit the working state before the motion
      refactor`, leaving `_build/`, `_build.lock` and `screenshot.png`
      untracked.

      Confirmed: `git rev-parse --show-toplevel` names this repository
      (`projects/Robots/YouCanBuildDog`), and `git status` was clean apart
      from the untracked `openspec/changes/move-onto-motion/` proposal
      directory. Nothing to commit at stage 0.

## 1. Stage A — imports and baseline

- [x] 1.1 Change the two broken imports, and nothing else:
      `simulation/leg.py` and `simulation/chassis.py`
      `from solid_node.node import AssemblyNode, RotationalPort` →
      `from solid_node.node import AssemblyNode` plus
      `from solid_node.motion.ports import RotationalPort`.
- [x] 1.2 Run the one declared model
      (`pyproject.toml [tool.solid-node] model = "simulation.dog:Dog"`):
      `PYTHONPATH=. .venv/bin/solid test --faceted simulation/dog.py`.
      Record the per-suite result below as the baseline — this project's
      suite has never been run against this framework build, so whatever
      it reports IS the baseline, red included.
- [x] 1.3 There are no plain `pytest` tests; `simulation/test_dog.py` is a
      `solid test` companion module. Do not run `pytest` on it.

      Confirmed: not run.
- [x] 1.4 Capture poses:
      `PYTHONPATH=. python <shop>/docs/motion-general-refactor/capture_poses.py capture simulation.dog:Dog /tmp/YouCanBuildDog-before.json`
      and a second `extra` capture over the six named instructions
      (`Rest`, `Lift A`, `Lift B`, `Slide Fore`, `Slide Aft`, `Turn`),
      which are the poses the gait tests actually visit.

      Done: `/tmp/YouCanBuildDog-before.json` — 17 range-derived poses,
      101 leaves. `/tmp/YouCanBuildDog-instructions-before.json` — the
      same 17 poses plus the six named instructions' own driver targets
      (read off `Dog.instructions[...].targets`, not retyped by hand) as
      23 poses total, 101 leaves.
- [x] 1.5 Commit as
      `refactor(simulation): import ports from solid_node.motion`, with
      the baseline per suite in the message body, together with this
      change's `proposal.md` and `tasks.md`.

Baseline (`solid test --faceted simulation/dog.py`, volume epsilon 0 mm³):
30 tests run, **30 passed, 0 failed**. `solid test` reports one pass/fail
total per model run, not a per-suite breakdown; the sum below is exactly
the reported total (10+5+6+4+3+2 = 30), so every suite is recorded green.

| suite | tests | result |
|---|---|---|
| ParallelogramTest | 10 | green |
| StanceTest | 5 | green |
| FastenerTest | 6 | green |
| JointTest | 4 | green |
| IntegrityTest | 3 | green |
| GaitScenarioTest | 2 | green |

## 2. Record the gaps and stop (2026-09-09, superseded)

- [x] 2.1 Reported to the orchestrator: the stage A commit, the baseline
      table, and the three gaps of the proposal; the two blocking ones
      were written into `solid-node/workflow/warts.md` under "Motion
      catalogue refactor" with the sentences the project wanted — the
      per-leg `Orbit` carry (radius 40.0000 mm at −55.000°, and 39.9239 mm
      at −55.104° for the back-left leg) and the pivot-innermost
      composition of `MovingHalf.pivot` with `MovingHalf.slide`.
- [x] 2.2 Marked the project `deferred` in
      `libresolid-studio/docs/motion-general-refactor.md`.

## 3. Stage B — the motion refactor (2026-09-10, done)

Executed against ADR-093 (declaration-order composition) and ADR-094
(`Orbit`) as they actually shipped, which needed two deviations from the
letter of the proposal — recorded at each step.

- [x] 3.1 Declared `MovingHalf.pivot` (`Revolute`, axis `(0, 0, 1)`, at
      `(JOINT_CENTRE_X, JOINT_CENTRE_Y, 0)`, range `±TURN_MAX`, deg) and
      `MovingHalf.slide` (`Prismatic`, axis `(0, 1, 0)`, range
      `±SLIDE_MAX`, mm) in `simulation/chassis.py`. `pivot` is declared
      BEFORE `slide` in the class body, which under ADR-093 is what makes
      it compose innermost — the FIRST declared joint is innermost, not
      the first *bound* one, which is how the proposal's own "Known gap 2"
      had described the open question. `JointTest`'s four tests, which
      are the acceptance for this composition, are green (see 4.2).
- [x] 3.2 Declared the thirteen link `Revolute`s on the part classes in
      `simulation/parts.py`, axis `(1, 0, 0)`, range `(0, LEG_SWING_MAX)`,
      each anchored at `(0, *PIVOT)` from `layout` per the proposal's
      table (`FRONT_SHORT_PIVOT`, `FRONT_LONG_PIVOT`, `BACK_SHORT_PIVOT`,
      `BACK_LONG_PIVOT`). Deleted `Leg.LINKS`.
- [x] 3.3 Declared the twenty carry joints on the five carried part
      classes of each leg — **deviation**: as shipped, `Orbit` takes
      `carries` (a point), not `radius=`/`phase=` (the proposal's "Known
      gap 1" spelling, written before ADR-094 settled); radius and phase
      are derived and refused as arguments. Wrote, per class:

          carry = Orbit(axis=(1, 0, 0), at=(0, *SHORT_PIVOT),
                        carries=(0, *KNEE_PIVOT),
                        range=(0, LEG_SWING_MAX), unit='deg')

      `KNEE_PIVOT` is not a number the proposal or `layout.py` already
      had: added `layout.LEG_KNEE_PIVOTS`, one entry per leg, derived as
      the leg's own chassis short pivot plus its own `LINK_SPANS` entry
      (`FRONT_KNEE_PIVOT`'s y,z, `(-15.7138, -48.1092)`, independently
      matches `fasteners.SITES['front_left_knee_short'].point`'s y,z to
      four decimal places — a derivation, not a new measurement). Added
      `range=(0, LEG_SWING_MAX)` to every carry joint, matching the link
      `Revolute`s and the leg's own swing driver; the proposal's "Known
      gap 1" sentence did not state a range. Deleted `Leg.CARRIED`.
      **Kept** `Leg.SPAN_KEY` and `swung_offset()` — see 3.6.
- [x] 3.4 Declared `swing = RotationalPort(unit='deg')` on each of the
      four leg classes (`FrontLeftLeg`, `FrontRightLeg`, `BackLeftLeg`,
      `BackRightLeg`) and wired all 33 moving bodies from it in the same
      class body (`turn=swing` for the thirteen links, `carry=swing` for
      the twenty carried parts); a plain port works as a wiring source as
      proposed, so the 33-relation fallback was not needed.
- [x] 3.5 Deleted the four forwarding ports
      (`HeldHalf.front_left_swing`/`back_right_swing`,
      `MovingHalf.front_right_swing`/`back_left_swing`) and both halves'
      `simulate()`. Stated the six root relations in `Dog`'s class body:

          front_left.drives(held.front_left.swing)
          back_right.drives(held.back_right.swing)
          front_right.drives(moving.front_right.swing)
          back_left.drives(moving.back_left.swing)
          turn.drives(moving.pivot)
          slide.drives(moving.slide)

      and deleted `Dog.simulate()` entirely.
- [x] 3.6 Gap 3 (fan-out over a list-held declaration) has NO primitive
      yet — not part of this stage's unblocking (only `Orbit` and the
      composition order landed). Per the task's own fallback, left
      exactly the fastener loop and nothing else in `Leg.simulate()`:

          def simulate(self):
              offset_y, offset_z = swung_offset(self.swing.value,
                                                LINK_SPANS[self.SPAN_KEY])
              for fastening_node in self.fasteners:
                  fastening_node.translate([0, offset_y, offset_z])

      **Deviation from the letter of 3.3**: `Leg.SPAN_KEY` and
      `swung_offset()` are kept rather than deleted, because this loop
      still needs both; 3.3's "delete `SPAN_KEY` and `swung_offset()`"
      was written assuming gap 3 might close alongside gaps 1–2, and it
      has not.
- [x] 3.7 No `LowerLeg` assembly introduced; no leg attribute, part
      attribute or driver renamed; no `render()` touched.

## 4. Evidence again (stage B)

- [x] 4.1 Re-captured both pose files on the current framework (stage A's
      captures predate ADR-093/094 and were retaken rather than reused)
      and compared: **maximum deviation 0.000e+00** over 17 range-derived
      poses (101 leaves) and over the 23-pose file carrying the six named
      instructions' own driver targets, fasteners included (fastener
      placement is a leaf transform like any other, captured the same
      way).
- [x] 4.2 Re-ran `solid test --faceted simulation/dog.py`: **30 passed, 0
      failed** (295.05 s), the same 30 as the baseline, none newly red.
      `JointTest`'s four tests (composition-order witness),
      `test_each_link_turns_about_its_own_chassis_pivot` (the thirteen
      anchors) and `test_at_rest_the_model_is_the_export` (the 51-solid
      tree shape) are all green.
- [x] 4.3 Updated `README.md`'s "How it is built" (items 7–9) to describe
      the joint-and-relation design in place of the old hand-conjugated
      one. Every deviation from the proposal is recorded above (3.3,
      3.6) and in the implementer's report to the orchestrator.
