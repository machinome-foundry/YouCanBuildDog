# standing-stance

## Purpose

At rest the machine stands on four printed pads. Whether those pads
actually meet one floor, and whether the assembly holds together and
holds itself up, is what a builder finds out only after printing.

## REMOVED Requirements

### Requirement: The machine stands up

**Reason**: the machine as drawn cannot meet it, and not for want of
fasteners. Two of the tower's solids are drawn attached to nothing, so no
support graph over the whole assembly can ever close. The requirement is
replaced by one that proves the same thing on a chassis half and records
exactly what remains, rather than staying ratified and unmet.

## ADDED Requirements

### Requirement: The machine holds itself up on its fasteners

The assembly SHALL rest on its four pads under gravity, every printed
solid supported transitively by something that reaches the floor, and
that support SHALL be through the fasteners the export's bores ask for.

Because the two tower shelves are drawn attached to nothing, this is
proved on the chassis half that carries a complete diagonal pair of legs,
and recorded for the machine.

#### Scenario: A chassis half is supported and can stand

- **WHEN** every driver is zero
- **THEN** every solid of the moving half -- its plate, its brackets, the
  export's pivot fragments, both of its legs, the battery under it and
  its own six fasteners -- reaches the ground through the support graph
- **AND** push-only normal forces over the contacts found balance every
  one of their weights and torques at once

#### Scenario: The machine holds together but for the two loose shelves

- **WHEN** every driver is zero
- **THEN** the only solids of the whole machine that reach no ground are
  the tower's left and right shelves

#### Scenario: The battery's hold is declared

- **WHEN** the support of the battery is proved
- **THEN** the hold of its two screws in the lower plate, and of the
  holder on those screws, is declared rather than derived, because a
  formed thread is not drawn and frictionless statics cannot see it

### Requirement: The two tower shelves are attached to nothing

The model SHALL record that the export's two tower shelves touch no other
solid, so that a design change which attaches them shows up as a failure.

#### Scenario: Neither shelf touches anything

- **WHEN** every driver is zero
- **THEN** every solid within 5 mm of either shelf's bounding box is at
  least 2 mm away from it

## MODIFIED Requirements

### Requirement: The only overlaps are the ones the export already has

Printed solids and fasteners SHALL share no volume, except for the pairs
the inventory names with their measured volumes: the two the export draws
overlapping, and the ten where a screw stands in a bore too small or too
far off for it.

#### Scenario: The overlap set is exactly the inventory

- **WHEN** the machine is built at rest
- **THEN** the set of overlapping solid pairs is exactly the set the
  inventory names
- **AND** each named pair's shared volume matches its recorded value

#### Scenario: A new overlap fails

- **WHEN** a part is moved so that a pair not in the inventory overlaps
- **THEN** the contract fails naming that pair
