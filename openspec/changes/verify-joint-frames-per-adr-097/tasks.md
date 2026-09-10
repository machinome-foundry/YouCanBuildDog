# Tasks

No source edit: this is a verified no-op record (see `proposal.md`).
Repository was clean at `0e65c75` before and after this record (only this
change's own new `openspec/changes/` directory is added).

- [x] 1. Confirm `git rev-parse --show-toplevel` names this repository and
      `git status --porcelain` is clean.
- [x] 2. Re-derive, from current source, that all 35 joint declarations
      (`simulation/parts.py` 33, `simulation/chassis.py` 2) sit under a
      true-identity parent placement, and that `simulation/leg.py`'s two
      textual matches are docstring prose, not declarations. Cross-checked
      against the framework cycle's read-only `patch_YouCanBuildDog.py`
      (which performs zero edits for the same reason).
- [x] 3. Run the faceted suite, unedited.
      **Result:** `parts.py` 0/0 build-only, `dog.py` 30/30 passed in
      331.50 s.
- [x] 4. Run the exact suite, unedited.
      **Result:** `parts.py` 0/0 build-only, `dog.py` 30/30 passed in
      333.45 s.
- [x] 5. Capture AFTER poses on main (source untouched) and compare
      against the framework cycle's BEFORE file (captured on the
      pre-ADR-097 framework from the untouched source).
      **Result:** max deviation 0.000e+00 over 17 poses, 101 leaves.
- [x] 6. Write this proposal and these tasks recording the verified
      no-op; do not archive (the orchestrator reviews first).
