# Fasten the dog

## Why

The simulation layer models `dog02_9g` faithfully, and that is the
problem: **the export draws no fasteners.** Every joint in the machine is
a bore holding nothing. The links hang on the brackets, the lower legs
hang on the links, the tower and the battery hang on the plates, and
nothing carries load between any of them. `simulate-the-dog` left the
`standing-stance` capability's support requirement ratified and unmet for
exactly that reason, and recorded a characterisation contract in its
place.

That is the whole of what is missing before the model is a machine a
maker could build. It is also the one part a reader cannot look up: the
video does not state the hardware, the repository ships no bill of
materials, and the CAD names no screw.

But the CAD *does* draw the holes, and the holes say more than they look
like they do. Three radii appear where two parts meet and nowhere else --
3.2 mm, 4.0 mm and 2.8 mm -- and they are M3 close clearance, M3 loose
clearance and the pilot a thread-forming M3 is driven into. Around every
4.0 mm hole there is a 90-degree cone, which is a flat head asking to be
let in. Read them back and the machine states its own bill of materials.

## What Changes

- **A fastener inventory read off the export.** Every cylindrical bore of
  a fastener radius, grouped by the axis it lies on, cut into runs, and
  reported with the parts it strings together and the countersink at its
  mouth. Thirty of the thirty-one sites take a screw; the thirty-first is
  the joint's own axis and is deliberately left empty.
- **M3 hardware drawn from catalogue dimensions**: a socket head cap
  screw, a countersunk socket screw, and a hex nut. Bought parts, drawn
  in Python, never taken from the CAD.
- **Thirty fasteners placed**: twenty pin joints (a cap screw and a nut)
  at the legs' chassis pivots, knees and ankles, and ten countersunk
  screws threaded into plastic at the tower, the joint cap and the
  battery holder. Each belongs to the assembly it does not move against,
  so a leg carries its own knees and ankle and the chassis carries the
  pivots the leg turns on.
- **The support requirement met on the moving half** -- reachability and
  frictionless static equilibrium over its whole diagonal pair of legs --
  and recorded for the whole machine, where it now reaches ninety-nine of
  a hundred and one solids.
- **Five findings the fasteners made visible**, each measured: the
  back-left leg's knees cannot take the pin they need, the back-right
  leg's links are shaved by a pin true to their lower leg, two tower
  shelves are attached to nothing, one axis would lock the joint, and
  four 6 mm holes fit nothing in the family.

## Impact

- `simulation/hardware.py`, `simulation/fasteners.py`,
  `simulation/tools/fastener_sites.py` and
  `simulation/tools/fastener_table.py` are new.
- `simulation/leg.py` and `simulation/chassis.py` gain their fasteners.
- `simulation/seats.py` gains the ten pin bites and their own tolerance.
- `simulation/test_dog.py` gains `FastenerTest` and loses the
  characterisation contract that stood in for the support proof.
- `CAD/` and `DogCode/` are untouched, as before.
- Out of scope: the servos. The export draws none, the sketch names six,
  and inventing their bodies and horns is a different slice from reading
  the holes the design did draw.
