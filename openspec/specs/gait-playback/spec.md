# gait-playback Specification

## Purpose
The sketch commands microseconds and the CAD draws millimetres, and
nothing in the repository connects them. This capability is the machine
walking the sketch's own sequences, at the sketch's own step time, with
its parts staying clear of each other while it does.

## Requirements
### Requirement: The machine offers the sketch's poses

The model SHALL present the poses the sketch commands as instructions,
and SHALL land exactly on their targets.

#### Scenario: The poses are offered

- **WHEN** the model is published
- **THEN** it offers the instructions `Rest`, `Lift A`, `Lift B`,
  `Slide Fore`, `Slide Aft` and `Turn`

#### Scenario: Rest is the export's own pose

- **WHEN** `Rest` is triggered and allowed to finish
- **THEN** every driver reads zero

#### Scenario: A lift raises one diagonal pair only

- **WHEN** `Lift A` is triggered and allowed to finish
- **THEN** the two pads of one chassis half are clear of the floor plane
- **AND** the other two pads are still on it

### Requirement: The forward walk sequence runs without collision

The sketch's `walk forward` sequence — lift one diagonal pair, slide,
plant, lift the other pair, slide back, plant — SHALL run at the sketch's
own step time without any two printed solids sharing volume, apart from
the pairs the seated-part inventory names.

#### Scenario: The forward sequence is clear throughout

- **WHEN** the forward sequence is run in the sketch's order, each stage
  taking the sketch's 200 ms step time
- **THEN** no two printed solids share volume at any sample, apart from
  the inventory's pairs

#### Scenario: A raised foot never passes through a planted one

- **WHEN** the forward sequence is run
- **THEN** no foot pad of the lifted pair shares volume with a foot pad
  or lower leg of the planted pair

### Requirement: The turn sequence runs without collision

The sketch's `turn left` sequence — lift a pair, centre the slide and
rotate, plant, lift the other pair, rotate back, plant — SHALL run at the
sketch's own step time without collision.

#### Scenario: The turn sequence is clear throughout

- **WHEN** the turn sequence is run in the sketch's order at 200 ms a
  stage
- **THEN** no two printed solids share volume at any sample, apart from
  the inventory's pairs

### Requirement: The machine is still when it is not commanded

The model SHALL NOT move on the viewer's timeline alone; it moves only as
its drivers are moved.

#### Scenario: Time alone moves nothing

- **WHEN** the timeline is swept with every driver held at zero
- **THEN** no part moves

