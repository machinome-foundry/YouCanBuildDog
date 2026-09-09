"""The four legs.

Each leg is a parallelogram: two links of the same span carry the lower
leg between the chassis and the foot.  Because the links are parallel and
equal, the lower leg **translates without rotating** -- the foot pad stays
flat on the floor however far the leg swings.  That is the whole trick of
the design, and it is why one servo per leg is enough.

A leg is driven through its ``swing`` port, in degrees, positive lifting
the foot.  Zero is the export's own pose.
"""

from solid_node.math import cos, sin
from solid_node.node import AssemblyNode
from solid_node.motion.ports import RotationalPort

from .fasteners import LEG_SITES, fastening, place
from .layout import (BACK_LONG_PIVOT, BACK_SHORT_PIVOT, FRONT_LONG_PIVOT,
                     FRONT_SHORT_PIVOT, LINK_SPANS)
from .parts import (BackLeftCheekInner, BackLeftCheekOuter, BackLeftFootPad,
                    BackLeftLongLinkInner, BackLeftLongLinkOuter,
                    BackLeftShin, BackLeftShortLink, BackLeftShortLinkSliver,
                    BackLeftToeBlock, BackRightCheekInner, BackRightCheekOuter,
                    BackRightFootPad, BackRightLongLinkInner,
                    BackRightLongLinkOuter, BackRightShin, BackRightShortLink,
                    BackRightToeBlock, FrontLeftCheekInner, FrontLeftCheekOuter,
                    FrontLeftFootPad, FrontLeftLongLinkInner,
                    FrontLeftLongLinkOuter, FrontLeftShin, FrontLeftShortLink,
                    FrontLeftToeBlock, FrontRightCheekInner,
                    FrontRightCheekOuter, FrontRightFootPad,
                    FrontRightLongLinkInner, FrontRightLongLinkOuter,
                    FrontRightShin, FrontRightShortLink, FrontRightToeBlock)


def swung_offset(angle, span):
    """How far the lower leg moves when the links swing by ``angle``.

    The links rotate about +X, so the lower leg is carried through
    ``R(angle) . span - span`` and its orientation never changes.
    Returns ``(dy, dz)``.

    ``span`` is the leg's own measured link span: three of the four legs
    share one, and the back-left leg is 0.076 mm shorter.

    ``angle`` may be a number or a symbolic driver expression, so the
    trigonometry comes from ``solid_node.math`` and works both ways.
    """
    span_y, span_z = span
    turned_y = span_y * cos(angle) - span_z * sin(angle)
    turned_z = span_y * sin(angle) + span_z * cos(angle)
    return turned_y - span_y, turned_z - span_z


class Leg(AssemblyNode):
    """A parallelogram leg, swung about its two chassis pivots.

    Subclasses declare the parts and the two pivots.  ``LINKS`` names the
    children that rotate, paired with the pivot they rotate about;
    ``CARRIED`` names the children that ride on the parallelogram.

    A leg carries the three screws below its chassis pivots -- the two
    knees and the ankle.  All three stand on axes the parallelogram
    translates, so they ride with the lower leg.  The two chassis pivots
    are the chassis half's: the leg turns about them and they never
    move.
    """

    swing = RotationalPort(unit='deg')

    #: ``(attribute name, pivot)`` for each rotating child.
    LINKS = ()
    #: Attribute names of the children the parallelogram carries.
    CARRIED = ()
    #: The key into ``LINK_SPANS`` for this leg's own measured span.
    SPAN_KEY = None

    def render(self):
        place(self.fasteners)

    def simulate(self):
        angle = self.swing.value
        for name, (pivot_y, pivot_z) in self.LINKS:
            link = getattr(self, name)
            link.translate([0, -pivot_y, -pivot_z])
            link.rotate(angle, [1, 0, 0])
            link.translate([0, pivot_y, pivot_z])
        offset_y, offset_z = swung_offset(angle, LINK_SPANS[self.SPAN_KEY])
        for name in self.CARRIED:
            getattr(self, name).translate([0, offset_y, offset_z])
        for fastening_node in self.fasteners:
            fastening_node.translate([0, offset_y, offset_z])


class _FrontLeg(Leg):
    """A leg on the front pivots."""

    SHORT_PIVOT = FRONT_SHORT_PIVOT
    LONG_PIVOT = FRONT_LONG_PIVOT


class _BackLeg(Leg):
    """A leg on the back pivots."""

    SHORT_PIVOT = BACK_SHORT_PIVOT
    LONG_PIVOT = BACK_LONG_PIVOT


class FrontLeftLeg(_FrontLeg):
    """The front-left leg, carried by the held (upper) chassis half."""

    short_link = FrontLeftShortLink()
    long_link_inner = FrontLeftLongLinkInner()
    long_link_outer = FrontLeftLongLinkOuter()
    cheek_outer = FrontLeftCheekOuter()
    cheek_inner = FrontLeftCheekInner()
    toe_block = FrontLeftToeBlock()
    shin = FrontLeftShin()
    foot_pad = FrontLeftFootPad()

    LINKS = (('short_link', FRONT_SHORT_PIVOT),
             ('long_link_inner', FRONT_LONG_PIVOT),
             ('long_link_outer', FRONT_LONG_PIVOT))
    CARRIED = ('cheek_outer', 'cheek_inner', 'toe_block', 'shin', 'foot_pad')
    SPAN_KEY = 'front_left'

    fasteners = [fastening(name)
                 for name in LEG_SITES['front_left']]


class FrontRightLeg(_FrontLeg):
    """The front-right leg, carried by the moving (lower) chassis half."""

    short_link = FrontRightShortLink()
    long_link_inner = FrontRightLongLinkInner()
    long_link_outer = FrontRightLongLinkOuter()
    cheek_outer = FrontRightCheekOuter()
    cheek_inner = FrontRightCheekInner()
    toe_block = FrontRightToeBlock()
    shin = FrontRightShin()
    foot_pad = FrontRightFootPad()

    LINKS = (('short_link', FRONT_SHORT_PIVOT),
             ('long_link_inner', FRONT_LONG_PIVOT),
             ('long_link_outer', FRONT_LONG_PIVOT))
    CARRIED = ('cheek_outer', 'cheek_inner', 'toe_block', 'shin', 'foot_pad')
    SPAN_KEY = 'front_right'

    fasteners = [fastening(name)
                 for name in LEG_SITES['front_right']]


class BackLeftLeg(_BackLeg):
    """The back-left leg, carried by the moving (lower) chassis half.

    Its short link carries the export's 1.5 mm3 fragment, which sits on
    the chassis pivot and so turns about itself.
    """

    short_link = BackLeftShortLink()
    short_link_sliver = BackLeftShortLinkSliver()
    long_link_inner = BackLeftLongLinkInner()
    long_link_outer = BackLeftLongLinkOuter()
    cheek_outer = BackLeftCheekOuter()
    cheek_inner = BackLeftCheekInner()
    toe_block = BackLeftToeBlock()
    shin = BackLeftShin()
    foot_pad = BackLeftFootPad()

    LINKS = (('short_link', BACK_SHORT_PIVOT),
             ('short_link_sliver', BACK_SHORT_PIVOT),
             ('long_link_inner', BACK_LONG_PIVOT),
             ('long_link_outer', BACK_LONG_PIVOT))
    CARRIED = ('cheek_outer', 'cheek_inner', 'toe_block', 'shin', 'foot_pad')
    SPAN_KEY = 'back_left'

    fasteners = [fastening(name)
                 for name in LEG_SITES['back_left']]


class BackRightLeg(_BackLeg):
    """The back-right leg, carried by the held (upper) chassis half."""

    short_link = BackRightShortLink()
    long_link_inner = BackRightLongLinkInner()
    long_link_outer = BackRightLongLinkOuter()
    cheek_outer = BackRightCheekOuter()
    cheek_inner = BackRightCheekInner()
    toe_block = BackRightToeBlock()
    shin = BackRightShin()
    foot_pad = BackRightFootPad()

    LINKS = (('short_link', BACK_SHORT_PIVOT),
             ('long_link_inner', BACK_LONG_PIVOT),
             ('long_link_outer', BACK_LONG_PIVOT))
    CARRIED = ('cheek_outer', 'cheek_inner', 'toe_block', 'shin', 'foot_pad')
    SPAN_KEY = 'back_right'

    fasteners = [fastening(name)
                 for name in LEG_SITES['back_right']]
