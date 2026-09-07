# Design: fasten the dog

## Context

`dog02_9g.stp` is 51 printed solids and not one fastener. The machine's
whole load path is in hardware the builder buys, and the export names
none of it: no bill of materials, no annotation, no note in the
repository, nothing in the video's description.

What the export does carry is holes, and holes are evidence. This change
reads them.

## Coordinates

Unchanged from `simulate-the-dog`: +X lateral, +Y fore-aft and the plane
the legs swing in, +Z up, floor at z = -88.02108.

A fastener is described in the frame of its own site: a `point` where its
head bears, an `insert` unit vector along the bore, and depths measured
from that point along that vector. Every bore in this machine runs along
a coordinate axis, so the six turnings are the whole of the placement
arithmetic.

## Goals

- Read the fastener family off the geometry, not off a guess.
- Place a real, stocked screw at every site the export asks for.
- Close the machine's load path so `assertAssemblySupported` can be asked
  the question the `standing-stance` capability wants answered.
- Keep every place the design is wrong visible and measured.

## Non-goals

- The six servos. The export draws none.
- Washers, thread-locker, or the cable the tower carries.
- Correcting any bore, anywhere. The undersized ones stay undersized and
  the screw stands inside them, measured.

## Decisions

### D1 -- The family is M3, because only M3 fits all three radii

Where two parts meet, the export drills 1.60, 2.00 and 1.40 mm radii and
nothing else. 3.2 mm is M3 close clearance; 4.0 mm is M3 loose clearance;
2.8 mm is the pilot a thread-forming M3 is driven into. An M2.5 would
swim in a 3.2 bore and an M4 would not enter one. Every other radius in
the export -- 0.9, 1.0, 1.75, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0,
8.4, 8.5, 10.5, 12, 14, 15, 18 and the two joint arcs -- is a lightening
hole, a cable pass, a servo cutout or an arc, and none is drilled to a
fastener size.

### D2 -- A countersink says flat head, and says where the head bears

Ten sites carry a 90-degree cone around the mouth of their 4.0 mm hole,
running from 4.0 mm across at the bore to 8.0 across at the surface. Two
things follow, and the second is the one that is easy to miss:

1. the screw is a countersunk socket screw, not a cap screw;
2. **the face the head bears on is 2 mm further out than the bore.** A
   model that seats a head on the top of the cylindrical bore puts every
   one of those ten screws 2 mm too deep.

The sink is drawn 8.0 mm across where an M3 flat head is 6.0, so the head
sits about a millimetre below flush. That is recorded, not corrected: the
countersink is a generic CAD feature and its diameter is not evidence
about the screw.

### D3 -- The head is drawn at 88 degrees, not 90

Two coaxial cones of the same half-angle are the conical twin of two
coincident faces, and the kernel treats them the same way: asked whether
a 90-degree head pressed into a 90-degree sink overlaps it after the
support solver's drop, the exact boolean returns empty, while a solid
classifier says points inside one are inside the other and a plain cone
put in the screw's place intersects normally.

ISO 10642 allows the head 90 degrees minus two, so it is drawn at 88. It
then beds on a line rather than on a surface, which is also how a real
screw beds. The offset below the mouth is solved for the deepest
position that keeps the head one seat-clearance off the cone.

This did not fix the battery joint (see D6), which is why the finding is
recorded for the framework as well as worked around here.

### D4 -- Length is chosen from the stocked series, never cut to fit

`M3_LENGTHS` is 4, 5, 6, 8, 10, 12, 16, 20, 25, 30, 35, 40. A pin joint
takes the shortest length that clears its grip, both seat clearances and
a nut; a countersunk screw takes the longest whose tip stays inside the
pilot it is driven into. Nothing is drawn at a length nobody sells.

### D5 -- A fastener belongs to what it does not move against

A chassis pivot is a screw through a bracket and a link that turn on it,
so it belongs to the chassis half: the leg rotates about it and it never
moves. A knee or an ankle pin rides with the lower leg the parallelogram
carries, so it belongs to the leg. Placed that way, every screw stays on
its own axis at every driver value and no fastener has to be simulated.

### D6 -- The battery's hold is declared, not proved

The battery holder hangs *under* the lower plate on two screws driven
upward into it. Neither half of that hold is something frictionless
statics can find: the thread is not drawn, and dropping the screw along
gravity slides it straight back down its own vertical hole. The head
bearing up inside its countersink is a real contact -- but it is the one
the kernel will not compute (D3), even at 88 degrees, even after a 3 mm
drop, on two solids both of which pass a validity check.

So the two screws' hold in the plate and the holder's hold on the screws
are declared through `assertAssemblySupported(supports=...)`, which is
what that parameter is for, with the reason written where a reader will
find it. Four declared edges out of a hundred and forty.

### D7 -- The joint's own axis carries no screw

One site joins the joint cap to the lower plate through 4.0 mm holes on
the joint centre. It is the only site in the export whose two parts
belong to *different chassis halves*, it has no countersink and no pilot,
and a screw there would lock the very joint the machine walks on. None is
placed. The hole reads as where the turn axis stands -- a servo shaft, a
shouldered post -- and the export does not draw what stands in it.

## Findings

Each is measured; none is fixed here.

- **The back-left leg cannot take its own pins.** Both knees are bored
  2.8 mm where the pin they need is 3.2. All three of its knee screws
  stand 4.56 mm³ inside their own links. A builder must ream four bores
  before this leg goes together. This is the same stale-copy leg whose
  links span 39.9239 mm and whose interference already limits the whole
  machine to 17 degrees of swing.
- **The back-right leg's links are shaved by a true pin.** Its links are
  placed 0.105 mm off their own lower leg, so a pin centred on the lower
  leg cuts 0.015 mm³ from each. Its inner link's duplicate bore, 0.10 mm
  from the real one, catches the pin along its whole length: 0.926 mm³.
  The misregistration was recorded in `simulate-the-dog` as a number;
  this is what it costs.
- **Two tower shelves are attached to nothing.** `shelf_left` and
  `shelf_right` carry no bore of any size and the nearest solid to either
  is 2.88 mm away -- the left one sits 12.7 mm outboard of the panel it
  belongs to. They are the two solids of a hundred and one that the
  fasteners cannot reach.
- **Four 6 mm holes fit nothing.** The tower panels share four 6.0 mm
  axes at their corners and the head carries a fifth. No M3 fits one and
  the export puts nothing in them; they read as spacers or standoffs left
  to the builder.
- **The pivot fragments are drilled 2.8.** Three brackets and one short
  link carry a coincident 1.5 mm³ fragment, each bored 2.8 where the part
  it duplicates is bored 3.2, so the pin passes through the real part and
  stands inside the fragment. Artefacts, not parts.

## Findings for the framework

- `assertAssemblySupported` loses a support edge when the exact
  intersection of two valid solids returns empty although they overlap.
  Reproduced on the battery holder and its screw: a solid classifier puts
  points of one inside the other, a primitive cone in the screw's place
  intersects with 4.65 mm³, and `BRepAlgoAPI_Common` of the two returns
  nothing. Recorded in the shop's `docs/warts.md`.

## Risks

- The fastener table is derived from bore geometry, so a different export
  of the same design could group its bores differently. `FastenerTest`
  re-derives the table from the CAD on every run and fails rather than
  drifting.
- The countersink reading (D2) rests on one cone angle. If a future
  export sinks its holes at 82 degrees the family changes, and the site
  reader will refuse the cone rather than mis-seat the head.
