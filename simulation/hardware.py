"""The bought parts: M3 fasteners, drawn from catalogue dimensions.

The design draws none of these.  Every joint in ``dog02_9g.stp`` is a
bore holding nothing, so the machine as exported is fifty-one pieces
standing in mid-air beside each other.  These are the screws and nuts the
bores ask for, drawn here rather than taken from the CAD because they are
bought, not printed.

**Why M3.** The export drills three radii and no others where two parts
meet: 1.60 mm (3.2 mm, M3 close clearance), 2.00 mm (4.0 mm, the loose
clearance the chassis and tower use) and 1.40 mm (2.8 mm, the pilot a
thread-forming M3 is driven into).  One family fits all three and nothing
else does: an M2.5 would swim in a 3.2 bore and an M4 would not enter one.

**How a thread-forming screw is drawn.**  Where a screw threads into a
2.8 mm pilot rather than taking a nut, its engaged length is drawn at the
M3 *minor* diameter, 2.459 mm.  That is what actually sits in the hole --
the crests bite into the plastic and the root stands clear -- and it is
why the screw does not read as interfering with the part it is threaded
into.  What it does not draw is the thread itself, and frictionless
statics cannot see a thread: those holds are declared in
``simulation.fasteners.THREAD_ENGAGEMENT``.
"""

import cadquery as cq

from machinome.math import tan
from machinome.node.cadquery import CadQueryNode
from machinome.parameters import Angle, Length

#: M3 nominal, the shank of a screw passing through a clearance bore.
M3_DIAMETER = 3.0

#: M3 minor (root) diameter, ISO 68-1: the shape of the engaged length of
#: a screw driven into a pilot hole.
M3_MINOR_DIAMETER = 2.459

#: ISO 4762 socket head cap screw, M3: head 5.5 mm across, 3.0 mm high.
M3_HEAD_DIAMETER = 5.5
M3_HEAD_HEIGHT = 3.0

#: ISO 10642 countersunk socket screw, M3: a head 6.0 mm across.  Its
#: length is measured over the head, as a flat head's always is, because
#: the head goes into the work.
M3_FLAT_DIAMETER = 6.0

#: The included angle the flat head is drawn at.
#:
#: The export sinks its countersinks at exactly 90 degrees and the
#: standard head is exactly 90 too, which puts two coaxial cones of the
#: same half-angle face to face -- the conical twin of the coincident
#: faces this model refuses everywhere else, and the kernel answers it
#: the same way: asked whether the head and the sink it is pressed into
#: overlap, the exact boolean returns empty even where a point test says
#: the two solids plainly do.  The standard allows the head 90 degrees
#: minus two, so it is drawn at 88 and beds on a line rather than on a
#: surface, which is also how a real screw beds.
M3_FLAT_ANGLE = 88.0

#: ISO 4032 hex nut, M3: 5.5 mm across the flats, 2.4 mm thick.  Its
#: bore is drawn at the clearance the screw passes through rather than at
#: the thread, which is not drawn: a nut whose bore were the shank
#: diameter would share a face with the shank, and two coincident faces
#: cannot be asked whether they touch.
M3_NUT_ACROSS_FLATS = 5.5
M3_NUT_THICKNESS = 2.4
M3_NUT_BORE = 3.2

#: The standard lengths an M3 is stocked in.  A site takes one of these,
#: never a length cut to fit: see ``simulation.fasteners.screw_length``.
M3_LENGTHS = (4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0, 25.0, 30.0,
              35.0, 40.0)

#: Bright zinc.
STEEL = '#9aa0a6'

#: These are the smallest round things in the machine, and the fits that
#: matter are tenths of a millimetre across a 3 mm shank, so they are
#: tessellated an order finer than the printed parts.  On the faceted
#: kernel a coarse screw in a coarse bore reads a chord where the exact
#: kernel reads an arc, and the sliver contracts in ``simulation.seats``
#: would then differ between the two by more than they measure.
FASTENER_DEFLECTION = 0.05


class CapScrew(CadQueryNode):
    """An M3 socket head cap screw, drawn along -Z with its head at +Z.

    The seat -- the underside of the head -- is the origin, so a screw is
    placed by putting the origin on the face it is driven into and
    turning -Z to point the way it goes in.

    ``engaged`` is how much of the tip sits in a pilot hole rather than a
    clearance hole, and is drawn at the minor diameter.  Zero makes a
    plain shank for a screw that takes a nut.
    """

    length = Length(min=0)
    engaged = Length(0.0, min=0)

    head_diameter = Length(M3_HEAD_DIAMETER, min=0)
    head_height = Length(M3_HEAD_HEIGHT, min=0)
    shank_diameter = Length(M3_DIAMETER, min=0)
    root_diameter = Length(M3_MINOR_DIAMETER, min=0)

    plain = length - engaged

    color = STEEL
    angular_deflection = FASTENER_DEFLECTION

    def check(self):
        if self.engaged > self.length:
            raise ValueError(
                f'{type(self).__name__}: engaged {self.engaged} is longer '
                f'than the screw itself, {self.length}')

    def render(self):
        screw = (cq.Workplane('XY')
                 .circle(self.head_diameter / 2)
                 .extrude(self.head_height))
        if self.plain > 0:
            screw = screw.union(
                cq.Workplane('XY').circle(self.shank_diameter / 2)
                .extrude(-self.plain))
        if self.engaged > 0:
            screw = screw.union(
                cq.Workplane('XY', origin=(0, 0, -self.plain))
                .circle(self.root_diameter / 2)
                .extrude(-self.engaged))
        return screw


class FlatScrew(CadQueryNode):
    """An M3 countersunk socket screw, drawn along -Z from its head.

    Ten of this machine's thirty screws are these: wherever the export
    drills a 4 mm hole it also sinks a 90-degree cone around it, and a
    cone is a flat head asking to be let in.  The origin is the top of
    the head, so ``length`` is the whole screw, which is how a flat head
    is measured and ordered.
    """

    length = Length(min=0)
    engaged = Length(0.0, min=0)

    head_diameter = Length(M3_FLAT_DIAMETER, min=0)
    shank_diameter = Length(M3_DIAMETER, min=0)
    root_diameter = Length(M3_MINOR_DIAMETER, min=0)

    head_angle = Angle(M3_FLAT_ANGLE, min=0)

    head_height = ((head_diameter - shank_diameter) / 2
                   / tan(head_angle / 2))

    color = STEEL
    angular_deflection = FASTENER_DEFLECTION

    def check(self):
        if self.engaged + self.head_height > self.length:
            raise ValueError(
                f'{type(self).__name__}: a {self.length} mm screw has no '
                f'{self.engaged} mm of shank to engage below its head')

    def render(self):
        plain = self.length - self.head_height - self.engaged
        screw = (cq.Workplane('XY')
                 .circle(self.head_diameter / 2)
                 .workplane(offset=-self.head_height)
                 .circle(self.shank_diameter / 2)
                 .loft(ruled=True))
        if plain > 0:
            screw = screw.union(
                cq.Workplane('XY', origin=(0, 0, -self.head_height))
                .circle(self.shank_diameter / 2).extrude(-plain))
        if self.engaged > 0:
            screw = screw.union(
                cq.Workplane('XY',
                             origin=(0, 0, -self.head_height - plain))
                .circle(self.root_diameter / 2).extrude(-self.engaged))
        return screw


class HexNut(CadQueryNode):
    """An M3 hex nut, drawn along -Z from its seat at the origin.

    A nut is placed the same way its screw is: origin on the face it
    bears against, -Z the way the screw went in, so the nut stands
    beyond the far side of the stack.
    """

    across_flats = Length(M3_NUT_ACROSS_FLATS, min=0)
    thickness = Length(M3_NUT_THICKNESS, min=0)
    bore_diameter = Length(M3_NUT_BORE, min=0)

    across_corners = across_flats * 2 / 3 ** 0.5

    color = STEEL
    angular_deflection = FASTENER_DEFLECTION

    def render(self):
        return (cq.Workplane('XY')
                .polygon(6, self.across_corners)
                .circle(self.bore_diameter / 2)
                .extrude(-self.thickness))
