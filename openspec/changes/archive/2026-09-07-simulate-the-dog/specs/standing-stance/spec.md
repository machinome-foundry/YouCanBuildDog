# standing-stance

## Purpose

At rest the machine stands on four printed pads. Whether those pads
actually meet one floor, and whether the assembly holds together and
holds itself up, is what a builder finds out only after printing.

## ADDED Requirements

### Requirement: The four pads lie on one floor at rest

With every driver at zero, the undersides of the four foot pads SHALL be
coplanar and SHALL lie on the machine's floor plane.

#### Scenario: The pads are coplanar

- **WHEN** every driver is zero
- **THEN** the lowest point of each of the four foot pads lies within
  0.05 mm of the same horizontal plane

#### Scenario: The floor is where the export puts it

- **WHEN** every driver is zero
- **THEN** that plane is z = -88.02 within 0.05 mm

#### Scenario: The stance is square

- **WHEN** every driver is zero
- **THEN** the four pad centres form a rectangle whose sides differ by no
  more than 5 mm from the opposite side

### Requirement: The machine stands up

The assembly SHALL rest on its four pads under gravity, every printed
solid supported transitively by something that reaches the floor.

#### Scenario: The assembly is supported at rest

- **WHEN** every driver is zero
- **THEN** the assembly is supported under gravity on its four pads

### Requirement: Every printed solid is one connected body

Each solid the layer loads SHALL be exactly one connected body, so that
nothing the export carries is a bag of fragments presented as a part.

#### Scenario: No solid is disconnected

- **WHEN** the machine is built
- **THEN** every printed solid below the root is exactly one connected
  body

### Requirement: The only overlaps are the ones the export already has

Printed solids SHALL share no volume, except for the pairs the seated-part
inventory names with their measured volumes.

#### Scenario: The overlap set is exactly the inventory

- **WHEN** the machine is built at rest
- **THEN** the set of overlapping solid pairs is exactly the set the
  inventory names
- **AND** each named pair's shared volume matches its recorded value

#### Scenario: A new overlap fails

- **WHEN** a part is moved so that a pair not in the inventory overlaps
- **THEN** the contract fails naming that pair
