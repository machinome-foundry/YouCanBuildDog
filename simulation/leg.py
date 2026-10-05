"""The four legs.

Each leg is a parallelogram: two links of the same span carry the lower
leg between the chassis and the foot.  Because the links are parallel and
equal, the lower leg **translates without rotating** -- the foot pad stays
flat on the floor however far the leg swings.  That is the whole trick of
the design, and it is why one servo per leg is enough.

A leg is driven through its ``swing`` port, in degrees, positive lifting
the foot.  Zero is the export's own pose.

The parallelogram itself is not written here any more.  Every link that
turns declares its own ``turn = Revolute(...)`` in ``simulation.parts``,
anchored at the chassis pivot it turns about; every part the parallelogram
carries declares its own ``carry = Orbit(...)``, anchored at the same
pivot and carrying the leg's own knee pivot (``layout.LEG_KNEE_PIVOTS``).
Each leg subclass below wires its own ``swing`` down into both kinds of
child in its own class body -- ``turn=swing`` for a link,
``carry=swing`` for a carried part -- so a leg is now a parallelogram
because of what its thirteen link and twenty carry joints say, not
because of arithmetic run by hand.  ``swing`` is declared once per leg
class rather than on this base, because a wiring keyword must be a name
the same class body can see.

The three fastener screws below each leg's chassis pivots still ride the
parallelogram by hand, in ``simulate()``: they are held in a list
(``fasteners = [fastening(name) for name in LEG_SITES[...]]``) and a
relation cannot yet fan out over a list-held declaration, so
``swung_offset()`` survives for them alone.
"""

from machinome.math import cos, sin
from machinome.node.assembly import AssemblyNode
from machinome.motion.ports import RotationalPort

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
    trigonometry comes from ``machinome.math`` and works both ways.

    This is now only the fasteners' arithmetic: every carried part uses
    the identical formula through its own declared ``Orbit`` instead
    (see the module docstring).
    """
    span_y, span_z = span
    turned_y = span_y * cos(angle) - span_z * sin(angle)
    turned_z = span_y * sin(angle) + span_z * cos(angle)
    return turned_y - span_y, turned_z - span_z


class Leg(AssemblyNode):
    """A parallelogram leg, swung about its two chassis pivots.

    Subclasses declare the parts, each already carrying its own joint,
    and wire them from their own ``swing`` port.  ``SPAN_KEY`` is the key
    into ``LINK_SPANS`` this leg's fasteners ride on; it is the one piece
    of the old hand-written arithmetic that survives, because the three
    fastener screws are list-held and a relation cannot fan out over a
    list yet.

    The two chassis pivots are the chassis half's: the leg turns about
    them and they never move.
    """

    #: The key into ``LINK_SPANS`` for this leg's own measured span, used
    #: only for the fasteners now (see the module docstring).
    SPAN_KEY = None

    def render(self):
        place(self.fasteners)

    def simulate(self):
        offset_y, offset_z = swung_offset(self.swing.value,
                                          LINK_SPANS[self.SPAN_KEY])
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

    swing = RotationalPort(unit='deg')

    short_link = FrontLeftShortLink(turn=swing)
    long_link_inner = FrontLeftLongLinkInner(turn=swing)
    long_link_outer = FrontLeftLongLinkOuter(turn=swing)
    cheek_outer = FrontLeftCheekOuter(carry=swing)
    cheek_inner = FrontLeftCheekInner(carry=swing)
    toe_block = FrontLeftToeBlock(carry=swing)
    shin = FrontLeftShin(carry=swing)
    foot_pad = FrontLeftFootPad(carry=swing)

    SPAN_KEY = 'front_left'

    fasteners = [fastening(name)
                 for name in LEG_SITES['front_left']]


class FrontRightLeg(_FrontLeg):
    """The front-right leg, carried by the moving (lower) chassis half."""

    swing = RotationalPort(unit='deg')

    short_link = FrontRightShortLink(turn=swing)
    long_link_inner = FrontRightLongLinkInner(turn=swing)
    long_link_outer = FrontRightLongLinkOuter(turn=swing)
    cheek_outer = FrontRightCheekOuter(carry=swing)
    cheek_inner = FrontRightCheekInner(carry=swing)
    toe_block = FrontRightToeBlock(carry=swing)
    shin = FrontRightShin(carry=swing)
    foot_pad = FrontRightFootPad(carry=swing)

    SPAN_KEY = 'front_right'

    fasteners = [fastening(name)
                 for name in LEG_SITES['front_right']]


class BackLeftLeg(_BackLeg):
    """The back-left leg, carried by the moving (lower) chassis half.

    Its short link carries the export's 1.5 mm3 fragment, which sits on
    the chassis pivot and so turns about itself.
    """

    swing = RotationalPort(unit='deg')

    short_link = BackLeftShortLink(turn=swing)
    short_link_sliver = BackLeftShortLinkSliver(turn=swing)
    long_link_inner = BackLeftLongLinkInner(turn=swing)
    long_link_outer = BackLeftLongLinkOuter(turn=swing)
    cheek_outer = BackLeftCheekOuter(carry=swing)
    cheek_inner = BackLeftCheekInner(carry=swing)
    toe_block = BackLeftToeBlock(carry=swing)
    shin = BackLeftShin(carry=swing)
    foot_pad = BackLeftFootPad(carry=swing)

    SPAN_KEY = 'back_left'

    fasteners = [fastening(name)
                 for name in LEG_SITES['back_left']]


class BackRightLeg(_BackLeg):
    """The back-right leg, carried by the held (upper) chassis half."""

    swing = RotationalPort(unit='deg')

    short_link = BackRightShortLink(turn=swing)
    long_link_inner = BackRightLongLinkInner(turn=swing)
    long_link_outer = BackRightLongLinkOuter(turn=swing)
    cheek_outer = BackRightCheekOuter(carry=swing)
    cheek_inner = BackRightCheekInner(carry=swing)
    toe_block = BackRightToeBlock(carry=swing)
    shin = BackRightShin(carry=swing)
    foot_pad = BackRightFootPad(carry=swing)

    SPAN_KEY = 'back_right'

    fasteners = [fastening(name)
                 for name in LEG_SITES['back_right']]
