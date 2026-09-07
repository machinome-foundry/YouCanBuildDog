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

## The fasteners

The export draws none. Every number below is read off its bores by
`simulation/tools/fastener_sites.py` and turned into a screw by
`simulation/tools/fastener_table.py`.

### The bore survey

Every cylindrical face of the 51 solids, by radius:

| r (mm) | faces | what it is |
| --- | --- | --- |
| 0.90, 1.00 | 18 | small features, no fastener |
| **1.40** | 29 | **2.8 mm pilot for a thread-forming M3** |
| 1.50, 1.75 | 6 | small features |
| **1.60** | 57 | **3.2 mm, M3 close clearance** |
| **2.00** | 13 | **4.0 mm, M3 loose clearance** |
| 2.50 | 8 | small features |
| 3.00 | 41 | 6 mm holes, incl. 5 that join nothing |
| 3.50 – 18.00 | 60 | lightening holes, cable passes, servo cutouts |
| 30.1108, 33.6728 | 2 | the two joint arcs |

Grouped by axis line and cut into runs, those give **31 sites joining two
or more parts** and 8 lone bores that hold nothing. One of the 31 is the
joint's own axis, which takes no screw.

### The countersinks

Ten sites carry a 90° cone at the mouth of their 4.0 mm hole. Each runs
from Ø4.0 at the bore to Ø8.0 at the surface — 2 mm deep — except the
battery holder's, which reaches Ø8.59.

That 2 mm matters twice: it says the screw is a flat head, and it puts
the face the head bears on 2 mm further out than the bore does.

### The thirty screws

| site | kind | grip | screw |
| --- | --- | --- | --- |
| four chassis short pivots | pin | 9.91 – 10.09 | M3×16 + nut |
| four chassis long pivots | pin | 16.00 | M3×20 + nut |
| four knee-short pins | pin | 16.00 | M3×20 + nut |
| four knee-long pins | pin | 21.41 – 21.59 | M3×25 + nut |
| four ankle pins | pin | 24.00 – 25.00 | M3×30 + nut |
| tower to joint cap ×2 | countersunk | 8.00 | M3×8, 3.94 engaged |
| tower head to spine ×2 | countersunk | 14.00 | M3×12, 8.94 engaged |
| side panels to spine ×4 | countersunk | 11.26 | M3×12, 9.68 engaged |
| battery holder to plate ×2 | countersunk | 10.83 | M3×10, 3.11 engaged |

Head and nut each stand 0.05 mm off the face they bear on. A flat head
sits 0.89 mm below the mouth of its cone (1.18 for the battery's), which
is the deepest it goes while still standing clear of the cone's wall.

The head is drawn at 88° rather than 90 — inside ISO 10642's tolerance —
because two coaxial cones of the same half-angle are the conical twin of
two coincident faces, and the kernel answers a boolean between them the
same way it answers one between coplanar faces.

### What the screws bit

Ten pairs where a screw stands inside a part it passes through, at rest:

| pair | exact | faceted |
| --- | --- | --- |
| back_left short_link >< knee_short screw | 4.55531 | 4.85042 |
| back_left long_link_inner >< knee_long screw | 4.55531 | 4.85044 |
| back_left long_link_outer >< knee_long screw | 4.55531 | 4.85044 |
| back_right short_link >< knee_short screw | 0.01510 | 0.06529 |
| back_right long_link_outer >< knee_long screw | 0.01519 | 0.06542 |
| back_right long_link_inner >< knee_long screw | 0.92605 | 1.02273 |
| front_right_pivot_sliver >< short_pivot screw | 1.46692 | 1.44558 |
| front_right_lower_pivot_sliver >< long_pivot screw | 1.44670 | 1.42567 |
| back_left_pivot_sliver >< long_pivot screw | 0.11916 | 0.11742 |
| back_left short_link_sliver >< short_pivot screw | 1.46692 | 1.44558 |

The first three are the back-left leg's 2.8 mm knee bores; the next three
are the back-right leg's 0.105 mm misregistration and its duplicate bore;
the last four are the export's own pivot fragments.

The two kernels disagree by at most 6.5% and never by more than
0.051 mm³ — a sliver between two cylinders a tenth of a millimetre apart
is an arc to one and a chord to the other.

### The two loose shelves

| shelf | bounds (x) | nearest solid | distance |
| --- | --- | --- | --- |
| shelf_left | -48.00 .. -26.04 | joint cap | 3.02106 mm |
| shelf_right | 11.04 .. 33.00 | tower right panel | 2.87580 mm |

Neither carries a bore of any radius. The left panel it should belong to
spans x = -13.35 .. -5.16, so the left shelf sits 12.7 mm outboard of it.

## Export defects

| | |
| --- | --- |
| products sharing the name `COMPOUND` | 3 (both chassis halves and the tower) |
| stray fragments | 4, of 0.1, 1.4, 1.5 and 1.5 mm³ |
| toe blocks filed under a chassis product | 2 (front-right and back-right) |
| non-manifold solids | 2 (the tower's left and right panels) |
| fasteners drawn | none |
| bodies attached to nothing | 2 (the tower's two shelves) |
| bores too small for the screw their site asks for | 6 |
| holes fitting nothing in the M3 family | 5 (Ø6.0) |
