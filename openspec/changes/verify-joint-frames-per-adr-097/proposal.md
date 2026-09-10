# Verify joint frames against ADR-097 (joint-frame-follows-declarer) — no code change

## Why

solid-node main (91c0b2a) integrated `joint-frame-follows-declarer`
(ADR-097): a class-body joint's `axis`, `at` and `carries` are now read in
the DECLARING BODY'S OWN REST FRAME, not the parent's. `at` defaults to
the body's own origin. This is stage B of the campaign tracked at
`libresolid-studio/docs/motion-general-refactor.md`; the archived
framework change
`solid-node/openspec/changes/archive/2026-09-10-joint-frame-follows-declarer/`
(`evidence/survey.md` §2.2) is the survey this record verifies against
current source.

## What was checked, and why nothing changes

This project declares 35 joints across `simulation/parts.py` (33) and
`simulation/chassis.py` (2) — `simulation/leg.py`'s two textual matches
for `Revolute(`/`Orbit(` are inside its module docstring, illustrating
the pattern in prose, not real declarations (confirmed: `leg.py` declares
zero joints of its own).

Every one of the 35 declaring bodies is held by its immediate parent at a
TRUE IDENTITY placement:

- `Leg.render()` (base class behind all four leg subclasses) and
  `HeldHalf.render()`/`MovingHalf.render()` each call only
  `place(self.fasteners)` — none of them ever calls `.translate()` or
  `.rotate()` on `short_link`, `long_link_inner/outer`, `cheek_outer/inner`,
  `toe_block`, `shin`, `foot_pad`, or on the four `Leg` instances they
  hold.
- `Dog` declares no `render()` override at all, so `held = HeldHalf()` and
  `moving = MovingHalf()` are never placed either.

Confirmed by grepping every `.translate(`/`.rotate(`/`def render` in
`simulation/*.py`: the only such calls outside these `render()` methods
are inside `Leg.simulate()` (dynamic swing motion on `self.fasteners`, not
rest placement — the fastener screws still ride the parallelogram by
hand, unrelated to this rule) and inside `fasteners.py`'s own placement
helpers (fastener siting, never touching a joint-declaring body).

Because the parent's placement of every one of the 35 declaring bodies is
the identity, the parent's frame and each body's own rest frame are the
SAME frame, both under the old convention and under ADR-097's new one.
Every `axis=`/`at=`/`carries=` literal already written is therefore
correct under the new rule exactly as it stands. **No source line in this
project needs to change** — confirmed by the framework cycle's read-only
`patch_YouCanBuildDog.py`, which re-derives this from the current source
text (every declaration text and every placement-absence check) and
performs zero edits, and independently reconfirmed here by re-reading
`simulation/leg.py`, `simulation/chassis.py`, `simulation/parts.py` and
`simulation/dog.py` against the current commit.

## Evidence

- Faceted suite on main, unedited: `parts.py` 0/0 (build-only), `dog.py`
  30/30 passed in 331.50 s — the tracker's prior "30/30 faceted green"
  reproduced exactly.
- Exact suite on main, unedited: `parts.py` 0/0 (build-only), `dog.py`
  30/30 passed in 333.45 s.
- Pose comparison: `capture_poses.py compare` of the pre-change BEFORE
  file (captured by the framework cycle on the pre-ADR-097 framework, from
  the untouched source) against an AFTER file captured on main (source
  untouched): **max deviation 0.000e+00 over 17 poses, 101 leaves.**

## Outcome

No code change. This record is the verified no-op: the project was
already correct under ADR-097's rule before this record was written, and
remains correct after. Not archived (the orchestrator reviews first).
