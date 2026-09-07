# chassis-plate-joint Specification

## Purpose
The machine has no hips. Two plates stacked in Z, each carrying one
diagonal pair of legs, slide and turn against each other, and that joint
is the whole of how the dog walks. This capability is what the joint must
do and how far it may go.

## Requirements
### Requirement: Each chassis half carries one diagonal leg pair

The legs SHALL be split between the two halves diagonally, so that
lifting one half's pair leaves the other half's pair planted on opposite
corners.

#### Scenario: The halves hold opposite corners

- **WHEN** the four foot pads are grouped by the chassis half that
  carries them
- **THEN** each half carries exactly two pads
- **AND** the two pads of one half lie on opposite corners of the stance,
  diagonally across the machine's centreline

### Requirement: The joint turns about the measured centre

Relative rotation between the halves SHALL be about the vertical axis
through the joint centre the plates' own arcs establish.

#### Scenario: The turn axis is where the plates say it is

- **WHEN** the `turn` driver is moved and a point of the moving half is
  followed
- **THEN** its path is a circle about the vertical axis through
  (x, y) = (-0.1, 7.6) within 0.05 mm

#### Scenario: The turn does not move the held half

- **WHEN** the `turn` driver is moved to either end of its range
- **THEN** no part carried by the held half moves

### Requirement: The plates stay engaged over the whole commanded range

Across every combination of `slide` and `turn` the drivers admit, the two
plates SHALL keep enough overlap to remain a joint, and the machine's
parts SHALL stay clear of each other.

#### Scenario: The plates keep overlapping

- **WHEN** `slide` and `turn` are each set to either end of their range,
  in every combination
- **THEN** the two chassis plates still overlap in plan view by at least
  400 mm²

#### Scenario: Nothing collides across the joint's range

- **WHEN** `slide` and `turn` are swept across their ranges
- **THEN** no two printed solids share volume, apart from the pairs the
  seated-part inventory names

### Requirement: The slide moves the machine along its walking axis

The `slide` driver SHALL displace the moving half along the fore-aft
axis, the same axis the legs swing in.

#### Scenario: The slide is fore-aft

- **WHEN** the `slide` driver is set to its maximum
- **THEN** every part carried by the moving half has displaced along Y by
  that amount within 0.01 mm
- **AND** none of them has displaced in X or Z

