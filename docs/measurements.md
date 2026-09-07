# Measurements

Everything `simulation/layout.py` states, and where it came from. Read
off `CAD/dog02_9g.stp` with `simulation/tools/probe.py`, or off the built
model with the scripts the contracts now carry. Nothing here is nominal.

## The export

| | |
| --- | --- |
| products | 20 (1 root, 2 sub-assemblies, 17 parts) |
| solids | 51 |
| bounds | (-66.59, -67.58, -88.02) .. (66.41, 105.30, 80.32) mm |
| volume | 359 785.9 mm³ |
| writer | Autodesk Translation Framework v14.24, AP214 |

An upstream *part* is a bag of solids, not a printed piece: a link is two
plates, a lower leg four or five bodies, the battery a cell and a holder.
`simulation/tools/split_step.py` derives one single-product STEP per
solid, in the export's own assembled frame.

## The frame

| | |
| --- | --- |
| +X | lateral |
| +Y | fore-aft, and the plane the legs swing in |
| +Z | up |
| floor | z = **-88.02108** — all four pads to within 1e-5 mm |
| joint centre | (x, y) = **(-0.09321, 7.60298)** |

The joint centre is the mean of the two arcs the plates end in: the lower
plate's r = 30.11082 about (-0.09271, 7.60266), the upper plate's
r = 33.67284 about (-0.09370, 7.60329). They agree within 0.001 mm.

The electronics tower's two mounting bores lie on the centreline at
y = -15.1 and y = +30.4; their midpoint, y = 7.65, is the joint centre.

## The stance

Foot pad centres at rest, from the exact solids' centres of mass:

| leg | x | y |
| --- | --- | --- |
| front_left | -52.438 | -42.471 |
| front_right | 52.253 | -42.471 |
| back_left | -52.438 | 62.529 |
| back_right | 52.253 | 62.529 |

Track 104.691 mm, wheelbase 105.000 mm — square within 0.31 mm.

## The legs

Pivot bores are r = 1.60 mm, on axes parallel to +X, except the
back-left leg's knees. Chassis pivots (y, z):

| | short link | long link |
| --- | --- | --- |
| front legs | (-38.6569, -15.3431) | (-52.6534, -29.3354) |
| back legs | (66.4458, -15.3642) | (52.4492, -29.3564) |

The parallelogram's short side, chassis to chassis and knee to knee:
**(-13.9965, -13.9922)**.

Link span, chassis bore to knee bore, and knee bore radius:

| leg | span (dy, dz) | length | knee bore r | registration to lower leg |
| --- | --- | --- | --- | --- |
| front_left | (22.9431, -32.7661) | 40.0000 | 1.60 | 0.0000 |
| front_right | (22.9431, -32.7661) | 40.0000 | 1.60 | 0.0000 |
| **back_left** | **(22.8404, -32.7450)** | **39.9239** | **1.40** | 0.0000 |
| back_right | (22.9431, -32.7661) | 40.0000 | 1.60 | **(0.1027, -0.0211)** |

Within every leg the two links agree to 1e-4 mm, so all four are true
parallelograms — but the back-left leg is 0.076 mm shorter than its
siblings and bored 0.2 mm smaller at the knee, and the back-right leg's
links sit 0.1048 mm off its own lower leg's bores.

## Driver ranges

Swept in whole units over every pair of parts that can move against each
other, until a pair not already overlapping at rest shares volume.

| driver | last clear | what stops it |
| --- | --- | --- |
| front_left | +60° | nothing within the sweep |
| front_right | +60° | nothing within the sweep |
| **back_left** | **+17°** | its short link enters the lower plate at +18 |
| back_right | +60° | nothing within the sweep |
| slide | ±40 mm | nothing — the channel is open-ended |
| turn | +40° / -13° | its back-left link reaches the battery holder at -14 |

Slide and turn are not independent: at slide +16 with turn -13 the lower
plate drives into its own front-right bracket. Swept over every corner,
turn ±11 is the largest that stays clear everywhere.

Declared: `LEG_SWING_MAX = 17.0`, `SLIDE_MAX = 16.0` (a stated choice —
see design.md D8), `TURN_MAX = 11.0`. All 36 corners of that box are
clear of any overlap the export does not already have.

At 17°, a foot rises 8.15 mm and travels 11.83 mm along its link circle.

## Contacts and overlaps

Minimum surface distance at rest, over every pair that can move against
each other. Two pairs interpenetrate; six touch at exactly zero.

| pair | volume shared (exact) |
| --- | --- |
| moving.back_left_bracket >< moving.back_left.short_link | 17.28173 mm³ |
| moving.back_left_bracket >< moving.back_left.long_link_outer | 9.30991 mm³ |

At the back-left leg's 17° limit these grow to 18.12812 and 10.55242.
The faceted kernel reads the rest pair as 17.24780 and 9.30610.

Zero-clearance face contacts: the two chassis plates; the joint cap on
the lower plate; the front-left bracket against its short and inner long
links; the back-right bracket against its short and outer long links.

## Export defects

| | |
| --- | --- |
| products sharing the name `COMPOUND` | 3 (both chassis halves and the tower) |
| stray fragments | 4, of 0.1, 1.4, 1.5 and 1.5 mm³ |
| toe blocks filed under a chassis product | 2 (front-right and back-right) |
| non-manifold solids | 2 (the tower's left and right panels) |
| fasteners drawn | none |
