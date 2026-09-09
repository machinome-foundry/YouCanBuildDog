# Tasks

Behaviour-preserving throughout: the acceptance is that every leaf's
composed world matrix is unchanged at every pose, so evidence is captured
before the first edit and compared after the last.

Stage B is **blocked** on two missing framework primitives (proposal,
"Known gaps"): a carried-body joint (`Orbit`) and a stated composition
order for two joints on one body. Do sections 1–2 now, commit, and stop.
Do not refactor around the gaps.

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

## 2. Record the gaps and stop

- [ ] 2.1 Report to the orchestrator: the stage A commit, the baseline
      table, and the three gaps of the proposal, so the two blocking ones
      are written into `solid-node/workflow/warts.md` under "Motion
      catalogue refactor" with the sentences the project wants — the
      per-leg `Orbit` carry (radius 40.0000 mm at −55.000°, and 39.9239 mm
      at −55.104° for the back-left leg) and the pivot-innermost
      composition of `MovingHalf.pivot` with `MovingHalf.slide`.
- [ ] 2.2 Mark the project `deferred` in
      `libresolid-studio/docs/motion-general-refactor.md` (orchestrator's
      edit, not the implementer's).

## 3. Stage B — the motion refactor (BLOCKED, do not start)

Kept here so it can be executed unchanged once the primitives land.

- [ ] 3.1 Declare `MovingHalf.pivot` (`Revolute`, axis `(0, 0, 1)`, at
      `(JOINT_CENTRE_X, JOINT_CENTRE_Y, 0)`, range `±TURN_MAX`, deg) and
      `MovingHalf.slide` (`Prismatic`, axis `(0, 1, 0)`, range
      `±SLIDE_MAX`, mm), composing pivot-innermost.
- [ ] 3.2 Declare the thirteen link `Revolute`s on the part classes in
      `simulation/parts.py`, axis `(1, 0, 0)`, range `(0, LEG_SWING_MAX)`,
      each anchored at `(0, *PIVOT)` from `layout` per the proposal's
      table. Delete `Leg.LINKS`.
- [ ] 3.3 Declare the twenty carry joints on the five carried part classes
      of each leg, radius and phase from `layout.LINK_SPANS[leg]`. Delete
      `Leg.CARRIED`, `Leg.SPAN_KEY` and `swung_offset()`.
- [ ] 3.4 Declare `swing = RotationalPort(unit='deg')` on each of the four
      leg classes and wire all 33 moving bodies from it in the class body
      (`turn=swing` / `carry=swing`); fall back to 33 `swing.drives(...)`
      relations in the same class bodies if a port may not be a wiring
      source.
- [ ] 3.5 Delete the four forwarding ports and both halves' `simulate()`;
      state the six root relations in `Dog`'s class body and delete
      `Dog.simulate()`.
- [ ] 3.6 Fan the leg's three fasteners out of `Leg.simulate()` if gap 3
      also has a primitive; otherwise leave exactly that loop and nothing
      else in `Leg.simulate()`.
- [ ] 3.7 Do not introduce a `LowerLeg` assembly, do not rename a leg
      attribute, a part attribute or a driver, and do not touch a
      `render()`.

## 4. Evidence again (stage B)

- [ ] 4.1 Re-capture both pose files and compare: maximum deviation 0 over
      every leaf and every pose, fasteners included.
- [ ] 4.2 Re-run `solid test --faceted simulation/dog.py`: the same suites
      green as the baseline, none newly red. `JointTest`'s four tests are
      the witness for the composition order; `test_each_link_turns_about_its_own_chassis_pivot`
      is the witness for the thirteen anchors; `test_at_rest_the_model_is_the_export`
      is the witness that the tree still has its 51 solids on their own
      paths.
- [ ] 4.3 Update `README.md` with how the machine moves and what still
      moves by hand, and report every deviation from the proposal.
