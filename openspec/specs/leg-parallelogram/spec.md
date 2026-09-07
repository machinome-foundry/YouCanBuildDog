# leg-parallelogram Specification

## Purpose
Each leg is two links of equal span carrying the lower leg between the
chassis and the floor, which is what lets one servo per leg lift a foot
that stays flat. Whether the four legs are really built that way -- and
whether they are built alike -- is what this capability decides.

## Requirements
### Requirement: The two links of a leg are parallel and equal

Both links of every leg SHALL span the same vector between their chassis
pivot and their lower-leg pivot, so the four pivots of each leg form a
parallelogram.

#### Scenario: The links measure the same span

- **WHEN** a leg's short link and long link are measured between their
  own pivot centres
- **THEN** the two spans agree in length within 0.05 mm
- **AND** their directions agree within 0.1 degrees
- **AND** the span measures 40.06 mm within 0.05 mm

#### Scenario: The chassis pivots and the foot pivots are offset alike

- **WHEN** the offset between a leg's two chassis pivots is compared with
  the offset between the same leg's two lower-leg pivots
- **THEN** the two offsets agree within 0.05 mm in each of Y and Z

### Requirement: The foot pad keeps its orientation through the swing

The lower leg SHALL translate without rotating as the leg swings, so the
foot pad's underside stays parallel to the floor at every driver value.

#### Scenario: The pad stays level through the whole swing

- **WHEN** a leg's driver is swept across its full range
- **THEN** the foot pad's underside stays parallel to the floor within
  0.1 degrees at every sampled angle

#### Scenario: The pad rises when the leg is driven positive

- **WHEN** a leg's driver is raised from 0 degrees to its maximum
- **THEN** the lowest point of that leg's foot pad rises monotonically
- **AND** it rises by at least 8 mm

### Requirement: A leg swings only as far as the design admits

A leg's driver range SHALL be bounded by the swing the parts allow: the
links and the lower leg must stay clear of the chassis plate, the leg
bracket and the other legs throughout.

#### Scenario: The leg is clear across its declared range

- **WHEN** a leg's driver is swept across its declared range
- **THEN** no part of that leg shares volume with any chassis part or
  with any part of another leg at any sampled angle

#### Scenario: The leg fouls beyond its declared range

- **WHEN** a leg's driver is driven one degree past its declared maximum
- **THEN** some part of that leg shares volume with a chassis part
- **OR** the declared maximum is the sketch's own commanded lift, and the
  design's larger geometric limit is recorded as a finding

