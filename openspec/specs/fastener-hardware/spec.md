# fastener-hardware Specification

## Purpose
A printed machine is printed parts plus the hardware that holds them
together, and this design ships only the first half. The builder has to
work out from the holes what goes in them. This capability is the model
doing that reading out loud: what the fastener family is, where every
screw goes, how long it is, and which of them the design has drawn a hole
too small for.

## Requirements
### Requirement: Every fastener site is read off the export

The model SHALL derive the fastener sites from the export's own bores
rather than from a table typed by hand, and SHALL fail rather than place
a screw where the CAD no longer asks for one.

#### Scenario: The stated table matches the design

- **WHEN** the fastener table is re-derived from `CAD/dog02_9g.stp`
- **THEN** it names exactly the sites the model states
- **AND** every site's axis, insertion direction, grip, screw length,
  thread engagement and head offset matches what the model states

#### Scenario: A site joins at least two parts

- **WHEN** the bores of one axis are grouped into a site
- **THEN** that site joins two or more parts
- **AND** a run of bores touching only one part places no fastener

### Requirement: The fastener family is M3

Every fastener SHALL be M3, because the export drills only clearance and
pilot sizes for M3 where two parts meet.

#### Scenario: Only fastener radii are read

- **WHEN** the export's cylindrical faces are surveyed
- **THEN** only the 1.60, 2.00 and 1.40 mm radii are treated as fastener
  bores, being M3 close clearance, M3 loose clearance, and the pilot for
  a thread-forming M3

### Requirement: A countersink chooses the screw and moves its seat

Where a site's bore carries a 90-degree cone at its mouth, the model
SHALL fit a countersunk screw threaded into the pilot at the far end, and
SHALL seat its head at the mouth of the cone rather than at the mouth of
the bore.

#### Scenario: A countersunk site takes a flat head

- **WHEN** a site carries a countersink
- **THEN** its fastener is a countersunk screw with no nut
- **AND** its tip is thread-formed into the site's 2.8 mm pilot

#### Scenario: The head bears at the cone, not the bore

- **WHEN** a countersunk screw is placed
- **THEN** its head sits below the mouth of the cone by the depth at
  which it stands clear of the cone's wall
- **AND** no part of it protrudes past the mouth

### Requirement: A plain site takes a screw and a nut

Where a site's bores are all clearance and no cone is sunk around them,
the model SHALL fit a cap screw through the whole grip and a nut bearing
on the far face.

#### Scenario: A pin joint is a screw and a nut

- **WHEN** a site has no countersink
- **THEN** its fastener is a cap screw and a hex nut
- **AND** the nut bears on the face at the far end of the grip

#### Scenario: Neither head nor nut is drawn flush

- **WHEN** a pin joint is placed
- **THEN** its head and its nut each stand one seat clearance off the
  face they bear on

### Requirement: Screws are stocked lengths

No fastener SHALL be drawn at a length that is not sold.

#### Scenario: A length comes from the series

- **WHEN** a fastener's length is chosen
- **THEN** it is one of the standard M3 lengths
- **AND** for a pin joint it is the shortest that clears the grip, both
  seat clearances and the nut
- **AND** for a countersunk screw it is the longest whose tip stays
  inside the pilot it is driven into

### Requirement: Every screw stands on its own site

Each fastener SHALL sit on the axis of the bore it was read from,
pointing the way it goes in, with its head where the site says it bears.

#### Scenario: A screw is on its axis

- **WHEN** every driver is zero
- **THEN** each screw's cross-section is centred on its site's axis
  within 0.01 mm
- **AND** its outermost point is where its head bears, within 0.01 mm
- **AND** its reach along the axis is its own length

#### Scenario: A fastener moves with what it does not move against

- **WHEN** a leg is swung
- **THEN** the screws at its knees and its ankle move with the lower leg
- **AND** the screws at its chassis pivots do not move at all

### Requirement: The joint's own axis carries no fastener

The one site whose two parts belong to different chassis halves SHALL
carry no screw.

#### Scenario: The joint is not bolted shut

- **WHEN** the fasteners are placed
- **THEN** no fastener joins the joint cap to the lower plate
- **AND** the `slide` and `turn` drivers still move over their whole
  declared ranges without any pair of solids colliding

