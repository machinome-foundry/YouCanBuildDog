"""Where every fastener goes, read off the export's own bores.

``dog02_9g.stp`` draws no fasteners.  What it does draw is the holes, and
holes are enough: an axis, the run of material a screw crosses, the parts
strung on it, and -- where there is one -- the cone sunk around its
mouth.  ``simulation.tools.fastener_sites`` reads them back; ``test_dog``
re-reads them and holds this table to what it finds, so the table cannot
drift from the CAD.

Thirty screws hold the machine together, and the export sorts them into
two kinds without ever saying so:

**Twenty pin joints.**  A 3.2 mm hole through every part on the axis and
nothing sunk around it: a cap screw passes through and a nut goes on the
far side.  All twenty are pivots -- the four legs' chassis pivots, knees
and ankles -- and a pivot is exactly what a screw through clearance holes
makes.

**Ten countersunk screws.**  A 4.0 mm hole, a 2.8 mm pilot at the far end,
and a 90-degree cone sunk 2 mm around the mouth.  A cone is a flat head
asking to be let in, and a 2.8 mm pilot is a thread-forming M3 asking to
be driven: these ten hold the tower to the joint cap, the head and both
panels to the spine, and the battery holder under the lower plate.
Reading the cone matters twice over -- it says which screw to use, and it
moves the face the head bears on 2 mm further out than the bore alone
would suggest.

Each entry says:

``point``
    Where the screw's head bears: the face for a pin joint, the mouth of
    the countersink for a flat head.
``insert``
    The way it goes in, a unit vector along the bore.
``grip``
    How much material the bores cross, end to end.
``length``
    A stocked M3 length, never one cut to fit: for a pin joint the
    shortest that clears the grip and a nut, for a flat head the longest
    whose tip stays inside the pilot it is driven into.
``engaged``
    How much of the tip sits in a 2.8 mm pilot, drawn at the M3 root
    diameter.  See ``simulation.hardware``.
``offset``
    How far below the mouth a flat head sits.  The export sinks its cones
    to 8.0 mm across where an M3 flat head is 6.0, so the head stands
    about a millimetre proud of nothing and clear of the cone.
Ten of the thirty screws stand inside a part they pass through, because
two of the four legs are drawn wrong: the back-left leg's knees are bored
2.8 mm where a 3.2 mm pin needs 3.2, and the back-right leg's links are
placed 0.105 mm off their own lower leg, so a pin true to the lower leg
shaves them.  Every one of those overlaps is measured in
``simulation.seats``; none is fixed here.

**The joint's own axis carries no screw.**  One more axis joins the joint
cap to the lower plate through 4 mm holes on the joint centre, and it is
the only site in the export whose two parts belong to different chassis
halves.  It has no countersink and no pilot, and a screw there would lock
the very joint the machine walks on, so none is placed: the hole is where
the turn axis stands, and what stands in it -- a servo shaft, a
shouldered post -- the export does not draw.

**Four 6 mm holes join nothing.**  The tower panels share four 6.0 mm
axes at their corners and the head carries a fifth; no fastener in the M3
family fits one and the export puts nothing in them.  They read as
spacers or standoffs the design leaves to the builder.
"""

from collections import namedtuple

from machinome.node.assembly import AssemblyNode
from machinome.parameters import Length

from .hardware import CapScrew, FlatScrew, HexNut
from .layout import SEAT_CLEARANCE

Site = namedtuple('Site', 'owner point insert grip length engaged offset '
                          'flat threaded_into')

#: Every fastener in the machine, by the joint it makes.
SITES = {
    # --- the held half: two leg pivots, and the tower's own two screws
    'back_right_long_pivot': Site(
        owner='held', point=(49.9073, 52.4492, -29.3564), insert=(-1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_right_short_pivot': Site(
        owner='held', point=(49.9073, 66.4458, -15.3642), insert=(-1, 0, 0),
        grip=10, length=16, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_left_long_pivot': Site(
        owner='held', point=(-50.0927, -52.6534, -29.3354), insert=(1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_left_short_pivot': Site(
        owner='held', point=(-50.0927, -38.6569, -15.3431), insert=(1, 0, 0),
        grip=10, length=16, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'tower_aft': Site(
        owner='held', point=(-0.0927, 30.3527, 14.9789), insert=(0, 0, -1),
        grip=8, length=8, engaged=3.9412, offset=0.8912,
        flat=True, threaded_into='JointCap'),
    'tower_fore': Site(
        owner='held', point=(-0.0927, -15.1473, 14.9789), insert=(0, 0, -1),
        grip=8, length=8, engaged=3.9412, offset=0.8912,
        flat=True, threaded_into='JointCap'),
    # --- the moving half: two leg pivots, and the battery under it
    'back_left_long_pivot': Site(
        owner='moving', point=(-50, 52.4492, -29.3564), insert=(1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_left_short_pivot': Site(
        owner='moving', point=(-50, 66.4458, -15.3642), insert=(1, 0, 0),
        grip=9.9073, length=16, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'battery_aft': Site(
        owner='moving', point=(-0.0927, 14.2686, -13.1449), insert=(0, 0, 1),
        grip=10.8309, length=10, engaged=3.1103, offset=1.1841,
        flat=True, threaded_into='LowerPlate'),
    'battery_fore': Site(
        owner='moving', point=(-0.0927, -40.7314, -13.1449), insert=(0, 0, 1),
        grip=10.8309, length=10, engaged=3.1103, offset=1.1841,
        flat=True, threaded_into='LowerPlate'),
    'front_right_long_pivot': Site(
        owner='moving', point=(50, -52.6534, -29.3354), insert=(-1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_right_short_pivot': Site(
        owner='moving', point=(50, -38.6569, -15.3431), insert=(-1, 0, 0),
        grip=10.0927, length=16, engaged=0, offset=0,
        flat=False, threaded_into=None),
    # --- inside the tower: the head, and both side panels
    'head_lower': Site(
        owner='tower', point=(-0.0927, 56.4167, 34.4026), insert=(0, -1, 0),
        grip=14, length=12, engaged=8.9412, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    'head_upper': Site(
        owner='tower', point=(-0.0927, 56.4167, 49.6175), insert=(0, -1, 0),
        grip=14, length=12, engaged=8.9412, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    'left_panel_aft': Site(
        owner='tower', point=(-8.3528, 45.0097, 29.9789), insert=(1, 0, 0),
        grip=11.2601, length=12, engaged=9.6811, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    'left_panel_fore': Site(
        owner='tower', point=(-8.3528, -29.4903, 29.9789), insert=(1, 0, 0),
        grip=11.2601, length=12, engaged=9.6811, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    'right_panel_aft': Site(
        owner='tower', point=(8.1674, 45.0097, 21.9789), insert=(-1, 0, 0),
        grip=11.2601, length=12, engaged=9.6811, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    'right_panel_fore': Site(
        owner='tower', point=(8.1674, -29.4903, 21.9789), insert=(-1, 0, 0),
        grip=11.2601, length=12, engaged=9.6811, offset=0.8912,
        flat=True, threaded_into='TowerSpine'),
    # --- the front-left leg: two knees and an ankle
    'front_left_ankle': Site(
        owner='front_left', point=(-63.5927, -43.8547, -76.2414), insert=(1, 0, 0),
        grip=24, length=30, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_left_knee_long': Site(
        owner='front_left', point=(-55.5927, -29.7104, -62.1014), insert=(1, 0, 0),
        grip=21.5, length=25, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_left_knee_short': Site(
        owner='front_left', point=(-55.5927, -15.7138, -48.1092), insert=(1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    # --- the front-right leg
    'front_right_ankle': Site(
        owner='front_right', point=(63.4073, -43.8547, -76.2414), insert=(-1, 0, 0),
        grip=24, length=30, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_right_knee_long': Site(
        owner='front_right', point=(55.4073, -29.7104, -62.1014), insert=(-1, 0, 0),
        grip=21.4073, length=25, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'front_right_knee_short': Site(
        owner='front_right', point=(55.4073, -15.7138, -48.1092), insert=(-1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    # --- the back-left leg, whose knee bores are undersized
    'back_left_ankle': Site(
        owner='back_left', point=(-63.5927, 61.1453, -76.2414), insert=(1, 0, 0),
        grip=24, length=30, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_left_knee_long': Site(
        owner='back_left', point=(-55.5927, 75.2896, -62.1014), insert=(1, 0, 0),
        grip=21.5927, length=25, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_left_knee_short': Site(
        owner='back_left', point=(-55.5927, 89.2862, -48.1092), insert=(1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
    # --- the back-right leg, whose links sit 0.1 mm off
    'back_right_ankle': Site(
        owner='back_right', point=(64.4073, 61.1453, -76.2414), insert=(-1, 0, 0),
        grip=25, length=30, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_right_knee_long': Site(
        owner='back_right', point=(55.4073, 75.2896, -62.1014), insert=(-1, 0, 0),
        grip=21.5, length=25, engaged=0, offset=0,
        flat=False, threaded_into=None),
    'back_right_knee_short': Site(
        owner='back_right', point=(55.4073, 89.2862, -48.1092), insert=(-1, 0, 0),
        grip=16, length=20, engaged=0, offset=0,
        flat=False, threaded_into=None),
}

def sites_of(owner):
    """The names of the fasteners ``owner`` carries."""
    return tuple(name for name, site in SITES.items() if site.owner == owner)


LEG_NAMES = ('front_left', 'front_right', 'back_left', 'back_right')

HELD = sites_of('held')
MOVING = sites_of('moving')
TOWER = sites_of('tower')
LEG_SITES = {leg: sites_of(leg) for leg in LEG_NAMES}

#: How to turn a fastener drawn along -Z so its screw goes in along
#: ``insert``.  ``(angle, axis)``, or ``None`` for the one that needs no
#: turning.  Every bore in this machine runs along a coordinate axis, so
#: these six cases are the whole of it.
_TURNS = {
    (0, 0, -1): None,
    (0, 0, 1): (180.0, (1, 0, 0)),
    (1, 0, 0): (-90.0, (0, 1, 0)),
    (-1, 0, 0): (90.0, (0, 1, 0)),
    (0, 1, 0): (90.0, (1, 0, 0)),
    (0, -1, 0): (-90.0, (1, 0, 0)),
}


class PinJoint(AssemblyNode):
    """A cap screw and its nut, making one of the machine's twenty pivots.

    Drawn about the face the head bears on, with the screw going in along
    -Z, so the whole joint is placed by one turn and one move.  Neither
    the head nor the nut is drawn flush: each stands ``SEAT_CLEARANCE``
    off its face, because two coincident faces cannot be asked whether
    they touch and the machine's whole load path hangs on the answer.
    """

    length = Length(min=0)
    grip = Length(min=0)

    screw = CapScrew(length=length)
    nut = HexNut()

    def render(self):
        self.screw.translate([0, 0, SEAT_CLEARANCE])
        self.nut.translate([0, 0, -(self.grip + SEAT_CLEARANCE)])


def fastening(name):
    """Declare the fastener at ``name``.

    Called in a class body, where a constructed node is a declaration: an
    assembly says ``[fastening(n) for n in HELD]`` and gets one child per
    site, each named for the joint it makes.  A countersunk site is one
    screw and needs no assembly around it; a pin joint is a screw and a
    nut, so it gets one.
    """
    site = SITES[name]
    if site.flat:
        return FlatScrew(name=name, length=site.length, engaged=site.engaged)
    return PinJoint(name=name, length=site.length, grip=site.grip)


def fastener_of(assembly, name):
    """The fastener ``assembly`` carries under ``name``.

    The fasteners of an assembly are declared as a list, so they are
    addressed by the name of the joint they make rather than by an
    attribute.
    """
    for node in assembly.fasteners:
        if node.name == name:
            return node
    raise KeyError(f'{type(assembly).__name__} carries no fastener {name!r}')


def place(fastenings):
    """Put each fastener on its own site.  Call from ``render()``."""
    for node in fastenings:
        site = SITES[node.name]
        turn = _TURNS[site.insert]
        if turn is not None:
            node.rotate(turn[0], list(turn[1]))
        node.translate([coordinate + step * site.offset
                        for coordinate, step in zip(site.point, site.insert)])
