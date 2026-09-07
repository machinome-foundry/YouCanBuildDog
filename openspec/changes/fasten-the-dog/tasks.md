# Tasks: fasten the dog

Read the holes, draw the hardware, place it, then ask the machine to
stand.

## 1. Read the holes

- [x] 1.1 Survey every cylindrical face of the 51 derived parts and
      histogram the radii; establish which are fastener sizes and which
      are lightening holes, cable passes, servo cutouts or arcs.
- [x] 1.2 `simulation/tools/fastener_sites.py`: group bores by the axis
      line they share, cut each axis into runs at a gap wider than any
      part is thick, and report the parts each run strings together.
      Report runs touching one part separately.
- [x] 1.3 Merge axes within 0.2 mm, so the export's own 0.1 mm
      misplacements do not read as a second screw beside the first.
- [x] 1.4 Read the 90-degree countersinks and attach each to the site
      whose narrow end it meets.
- [x] 1.5 `simulation/tools/fastener_table.py`: derive the whole table --
      name, owner, seat, insertion, grip, length, engagement, head
      offset -- so a contract can re-derive it from the CAD.

## 2. The hardware

- [x] 2.1 `simulation/hardware.py`: the M3 catalogue dimensions, with
      the reading that establishes the family written down.
- [x] 2.2 `CapScrew`, drawn along -Z from the underside of its head.
- [x] 2.3 `FlatScrew`, drawn along -Z from the top of its head, its
      engaged length at the M3 root diameter.
- [x] 2.4 `HexNut`, drawn along -Z from its seat, bored at the clearance
      the screw passes through rather than at the shank.
- [x] 2.5 Tessellate the hardware an order finer than the printed parts:
      the fits that matter are tenths of a millimetre across a 3 mm
      shank.

## 3. Place them

- [x] 3.1 `simulation/fasteners.py`: the stated table, the six turnings,
      `PinJoint`, and the placement.
- [x] 3.2 The legs carry their knees and ankles, and translate them with
      the parallelogram; the halves carry the pivots the legs turn on.
- [x] 3.3 The tower carries the head and both panel pairs; the held half
      the two screws into the joint cap; the moving half the battery.
- [x] 3.4 Snapshot at rest and read the picture: heads outboard, nuts
      inboard, flat heads sunk.

## 4. What the screws found

- [x] 4.1 Measure every overlap a fastener makes, on both kernels.
- [x] 4.2 `simulation/seats.py`: `PIN_BITES` with the ten volumes and
      their own tolerance, and why the two kernels disagree about a
      sliver between two cylinders 0.1 mm apart.
- [x] 4.3 Record the back-left leg's undersized knees, the back-right
      leg's shaved links, the two loose shelves, the joint's empty axis
      and the four 6 mm holes in `design.md` and the README.

## 5. Contracts

- [x] 5.1 `test_the_table_is_what_the_cad_says` -- re-derive and compare.
- [x] 5.2 `test_every_screw_stands_on_its_own_site` -- the fasteners'
      half of `test_at_rest_the_model_is_the_export`, which now covers
      the export's 51 printed solids and says why.
- [x] 5.3 `test_every_pin_joint_has_its_nut` -- and that a countersunk
      site has none.
- [x] 5.4 `test_the_moving_half_stands_on_its_fasteners` -- the support
      proof, reachability and equilibrium.
- [x] 5.5 `test_the_machine_hangs_together_but_for_two_loose_shelves` --
      the whole machine, and what remains.
- [x] 5.6 `test_two_shelves_are_attached_to_nothing` -- the clearance
      that says why.
- [x] 5.7 Retire the characterisation contract that stood in for the
      support proof.
- [x] 5.8 Mutation checks, six, all caught:

      | mutation | caught by |
      | --- | --- |
      | an ankle screw's seat moved 0.5 mm along its own axis | `test_the_table_is_what_the_cad_says` |
      | a pin joint drawn one length shorter | `test_the_table_is_what_the_cad_says` |
      | a flat head seated at the bore instead of the cone | `test_the_table_is_what_the_cad_says` |
      | the nut left off every pin joint | `test_every_pin_joint_has_its_nut`, and the solid count in `test_at_rest_the_model_is_the_export` |
      | the shank drawn 2.7 mm, hiding every undersized bore | `test_assembly_integrity` |
      | `place()` ignoring the head offset | `test_every_screw_stands_on_its_own_site` |

      The first three mutate the *table*, and only the contract that
      re-reads the CAD can catch those -- which is why it exists. The
      last mutates the placement code with the table intact, and the
      placement contract catches it. Neither would have caught the
      other.

## 6. Close

- [x] 6.1 `solid test simulation/dog.py --faceted` and `--exact`, both
      30/30; `solid test simulation/parts.py` builds all 51.
- [x] 6.2 `solid build`; read `viewer.json` for the new solids.
- [x] 6.3 README: the hardware section and the new findings.
- [x] 6.4 `docs/measurements.md`: the bore survey and the fastener table.
- [x] 6.5 Archive; sync the specs; fill in every `Purpose` the previous
      archive left as TBD.
