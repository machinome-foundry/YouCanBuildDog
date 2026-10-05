"""One node per solid of the upstream export.

The upstream ``dog02_9g.stp`` does not carry printed pieces: a product is
a bag of solids, three products share the name ``COMPOUND``, and two of
the four toe blocks are filed under a chassis product rather than under
the leg they sit on.  ``simulation.tools.split_step`` derives one
single-product STEP per solid, and this module names each one for what it
is on the machine.

Every class here is one printed piece, in the export's own frame; where a
part belongs and how it moves is ``simulation.layout`` and the assemblies.
Nothing upstream is edited: the fragments the export carries are carried
here too, named as fragments.
"""

import os

from machinome.node.step import StepNode
from machinome.motion.joints import Orbit, Revolute

from .layout import (BACK_LONG_PIVOT, BACK_SHORT_PIVOT, FRONT_LONG_PIVOT,
                     FRONT_SHORT_PIVOT, LEG_KNEE_PIVOTS, LEG_SWING_MAX)
from .tools.split_step import PARTS_DIR, ensure_parts

ensure_parts()


class _Part:
    """What every part of this export has in common.

    A plain mixin rather than a ``StepNode`` subclass: a named node class
    with no ``step_source`` is a node the test runner tries to build, and
    ``machinome test simulation/parts.py`` would fail on the base instead of
    building the 51 real parts.

    Each derived file holds exactly one product, so no ``part`` is named.
    The deflection is coarse because these are printed parts with no
    fillets to speak of; the exact geometry is untouched by it.
    """

    angular_deflection = 0.5


class JointCap(_Part, StepNode):
    """The cap over the plate joint; the tower bolts to it."""

    step_source = os.path.join(PARTS_DIR, 'stub_s0.step')
    color = '#fa9600'


class FrontLeftShortLink(_Part, StepNode):
    """Front-left upper link, chassis pivot (y,z)=(-38.7,-15.3)."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftLongLinkInner(_Part, StepNode):
    """Front-left lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftLongLinkOuter(_Part, StepNode):
    """Front-left lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1_s1.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftCheekOuter(_Part, StepNode):
    """Front-left lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s0.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftCheekInner(_Part, StepNode):
    """Front-left lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s1.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftToeBlock(_Part, StepNode):
    """Front-left toe block."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s2.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftShin(_Part, StepNode):
    """Front-left shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s3.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontLeftFootPad(_Part, StepNode):
    """Front-left foot pad; its underside is the floor."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s4.step')
    color = '#2f3640'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightShortLink(_Part, StepNode):
    """Front-right upper link."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__5_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightLongLinkOuter(_Part, StepNode):
    """Front-right lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1___1_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightLongLinkInner(_Part, StepNode):
    """Front-right lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1___1_s1.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *FRONT_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightCheekOuter(_Part, StepNode):
    """Front-right lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s0.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightCheekInner(_Part, StepNode):
    """Front-right lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s2.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightToeBlock(_Part, StepNode):
    """Front-right toe block. The export files it under the lower chassis
    product, but it sits on the foot and moves with the leg."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s6.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightShin(_Part, StepNode):
    """Front-right shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s3.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class FrontRightFootPad(_Part, StepNode):
    """Front-right foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s1.step')
    color = '#2f3640'
    carry = Orbit(axis=(1, 0, 0), at=(0, *FRONT_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['front_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftShortLink(_Part, StepNode):
    """Back-left upper link. 4126.6 mm3 against 4117.2 for the other three:
    this leg is not quite the same part as its siblings."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__3_s1.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftShortLinkSliver(_Part, StepNode):
    """A 1.5 mm3 fragment on the back-left chassis pivot. Export debris,
    carried so the model is the export and not a tidied version of it."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__3_s0.step')
    color = '#9aa0a6'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftLongLinkOuter(_Part, StepNode):
    """Back-left lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__2_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftLongLinkInner(_Part, StepNode):
    """Back-left lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__2_s1.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftCheekOuter(_Part, StepNode):
    """Back-left lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s1.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftCheekInner(_Part, StepNode):
    """Back-left lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s0.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftToeBlock(_Part, StepNode):
    """Back-left toe block."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s2.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftShin(_Part, StepNode):
    """Back-left shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s3.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackLeftFootPad(_Part, StepNode):
    """Back-left foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s4.step')
    color = '#2f3640'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_left']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackRightShortLink(_Part, StepNode):
    """Back-right upper link."""

    step_source = os.path.join(PARTS_DIR, 'Uleg03_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackRightLongLinkOuter(_Part, StepNode):
    """Back-right lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__4_s0.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackRightLongLinkInner(_Part, StepNode):
    """Back-right lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__4_s1.step')
    color = '#7081ff'
    turn = Revolute(axis=(1, 0, 0), at=(0, *BACK_LONG_PIVOT),
                    range=(0, LEG_SWING_MAX), unit='deg')


class BackRightCheekOuter(_Part, StepNode):
    """Back-right lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s0.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackRightCheekInner(_Part, StepNode):
    """Back-right lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s1.step')
    color = '#5a6bd8'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackRightToeBlock(_Part, StepNode):
    """Back-right toe block, 413.5 mm3 where the other three are 344.6.
    The export files it under the upper chassis product; it moves with
    the leg."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s3.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackRightShin(_Part, StepNode):
    """Back-right shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s3.step')
    color = '#8ad152'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class BackRightFootPad(_Part, StepNode):
    """Back-right foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s2.step')
    color = '#2f3640'
    carry = Orbit(axis=(1, 0, 0), at=(0, *BACK_SHORT_PIVOT),
                 carries=(0, *LEG_KNEE_PIVOTS['back_right']),
                 range=(0, LEG_SWING_MAX), unit='deg')


class LowerPlate(_Part, StepNode):
    """The lower chassis plate, z in [-5, 0]. Z-shaped, ending in a convex
    arc of r=30.11 mm about the joint centre."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s2.step')
    color = '#c0c4cc'


class FrontRightBracket(_Part, StepNode):
    """Front-right leg bracket on the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s4.step')
    color = '#a8adb8'


class BackLeftBracket(_Part, StepNode):
    """Back-left leg bracket on the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s5.step')
    color = '#a8adb8'


class FrontRightPivotSliver(_Part, StepNode):
    """A 1.5 mm3 fragment on the front-right upper pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s1.step')
    color = '#9aa0a6'


class FrontRightLowerPivotSliver(_Part, StepNode):
    """A 1.4 mm3 fragment on the front-right lower pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s3.step')
    color = '#9aa0a6'


class BackLeftPivotSliver(_Part, StepNode):
    """A 0.1 mm3 fragment on the back-left lower pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s0.step')
    color = '#9aa0a6'


class UpperPlate(_Part, StepNode):
    """The upper chassis plate, z in [0, 5]. C-shaped: its central channel
    is what lets the joint cap slide along Y and turn."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s0.step')
    color = '#c0c4cc'


class FrontLeftBracket(_Part, StepNode):
    """Front-left leg bracket on the upper plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s1.step')
    color = '#a8adb8'


class BackRightBracket(_Part, StepNode):
    """Back-right leg bracket on the upper plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s2.step')
    color = '#a8adb8'


class BatteryCell(_Part, StepNode):
    """The cell. It sits inside its holder: an overlap the export already
    has, carried in the seated-part inventory."""

    step_source = os.path.join(PARTS_DIR, 'battery_v1_s0.step')
    color = '#191919'


class BatteryHolder(_Part, StepNode):
    """The battery holder slung under the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'battery_v1_s1.step')
    color = '#404040'


class TowerLeftPanel(_Part, StepNode):
    """Electronics tower, left panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s3.step')
    color = '#7081ff'


class TowerRightPanel(_Part, StepNode):
    """Electronics tower, right panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s4.step')
    color = '#7081ff'


class TowerSpine(_Part, StepNode):
    """Electronics tower, central spine."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s2.step')
    color = '#7081ff'


class TowerHead(_Part, StepNode):
    """Electronics tower, head panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s5.step')
    color = '#7081ff'


class TowerShelfRight(_Part, StepNode):
    """Electronics tower, right shelf."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s0.step')
    color = '#7081ff'


class TowerShelfLeft(_Part, StepNode):
    """Electronics tower, left shelf."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s1.step')
    color = '#7081ff'


def part_files():
    """The derived STEP file each part reads, keyed by file name.

    ``simulation.tools.fastener_sites`` reads the derived parts straight
    off disk, and this is how it learns what to call each one.
    """
    return {os.path.basename(node.step_source): name
            for name, node in sorted(globals().items())
            if isinstance(node, type) and issubclass(node, StepNode)
            and getattr(node, 'step_source', None)}
