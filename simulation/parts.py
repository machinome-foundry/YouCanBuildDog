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

from solid_node.node import StepNode

from .tools.split_step import PARTS_DIR, ensure_parts

ensure_parts()


class _Part(StepNode):
    """A solid of the export, tessellated for a fillet-free printed part.

    Each derived file holds exactly one product, so no ``part`` is named.
    """

    angular_deflection = 0.5


class JointCap(_Part):
    """The cap over the plate joint; the tower bolts to it."""

    step_source = os.path.join(PARTS_DIR, 'stub_s0.step')
    color = '#fa9600'


class FrontLeftShortLink(_Part):
    """Front-left upper link, chassis pivot (y,z)=(-38.7,-15.3)."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01_s0.step')
    color = '#7081ff'


class FrontLeftLongLinkInner(_Part):
    """Front-left lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1_s0.step')
    color = '#7081ff'


class FrontLeftLongLinkOuter(_Part):
    """Front-left lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1_s1.step')
    color = '#7081ff'


class FrontLeftCheekOuter(_Part):
    """Front-left lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s0.step')
    color = '#5a6bd8'


class FrontLeftCheekInner(_Part):
    """Front-left lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s1.step')
    color = '#5a6bd8'


class FrontLeftToeBlock(_Part):
    """Front-left toe block."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s2.step')
    color = '#8ad152'


class FrontLeftShin(_Part):
    """Front-left shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s3.step')
    color = '#8ad152'


class FrontLeftFootPad(_Part):
    """Front-left foot pad; its underside is the floor."""

    step_source = os.path.join(PARTS_DIR, 'Lleg_s4.step')
    color = '#2f3640'


class FrontRightShortLink(_Part):
    """Front-right upper link."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__5_s0.step')
    color = '#7081ff'


class FrontRightLongLinkOuter(_Part):
    """Front-right lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1___1_s0.step')
    color = '#7081ff'


class FrontRightLongLinkInner(_Part):
    """Front-right lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__1___1_s1.step')
    color = '#7081ff'


class FrontRightCheekOuter(_Part):
    """Front-right lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s0.step')
    color = '#5a6bd8'


class FrontRightCheekInner(_Part):
    """Front-right lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s2.step')
    color = '#5a6bd8'


class FrontRightToeBlock(_Part):
    """Front-right toe block. The export files it under the lower chassis
    product, but it sits on the foot and moves with the leg."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s6.step')
    color = '#8ad152'


class FrontRightShin(_Part):
    """Front-right shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s3.step')
    color = '#8ad152'


class FrontRightFootPad(_Part):
    """Front-right foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3_s1.step')
    color = '#2f3640'


class BackLeftShortLink(_Part):
    """Back-left upper link. 4126.6 mm3 against 4117.2 for the other three:
    this leg is not quite the same part as its siblings."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__3_s1.step')
    color = '#7081ff'


class BackLeftShortLinkSliver(_Part):
    """A 1.5 mm3 fragment on the back-left chassis pivot. Export debris,
    carried so the model is the export and not a tidied version of it."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__3_s0.step')
    color = '#9aa0a6'


class BackLeftLongLinkOuter(_Part):
    """Back-left lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__2_s0.step')
    color = '#7081ff'


class BackLeftLongLinkInner(_Part):
    """Back-left lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__2_s1.step')
    color = '#7081ff'


class BackLeftCheekOuter(_Part):
    """Back-left lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s1.step')
    color = '#5a6bd8'


class BackLeftCheekInner(_Part):
    """Back-left lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s0.step')
    color = '#5a6bd8'


class BackLeftToeBlock(_Part):
    """Back-left toe block."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s2.step')
    color = '#8ad152'


class BackLeftShin(_Part):
    """Back-left shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s3.step')
    color = '#8ad152'


class BackLeftFootPad(_Part):
    """Back-left foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__1___3___1_s4.step')
    color = '#2f3640'


class BackRightShortLink(_Part):
    """Back-right upper link."""

    step_source = os.path.join(PARTS_DIR, 'Uleg03_s0.step')
    color = '#7081ff'


class BackRightLongLinkOuter(_Part):
    """Back-right lower link, outer plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__4_s0.step')
    color = '#7081ff'


class BackRightLongLinkInner(_Part):
    """Back-right lower link, inner plate."""

    step_source = os.path.join(PARTS_DIR, 'Uleg01__4_s1.step')
    color = '#7081ff'


class BackRightCheekOuter(_Part):
    """Back-right lower-leg cheek, outer."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s0.step')
    color = '#5a6bd8'


class BackRightCheekInner(_Part):
    """Back-right lower-leg cheek, inner."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s1.step')
    color = '#5a6bd8'


class BackRightToeBlock(_Part):
    """Back-right toe block, 413.5 mm3 where the other three are 344.6.
    The export files it under the upper chassis product; it moves with
    the leg."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s3.step')
    color = '#8ad152'


class BackRightShin(_Part):
    """Back-right shin strip."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s3.step')
    color = '#8ad152'


class BackRightFootPad(_Part):
    """Back-right foot pad."""

    step_source = os.path.join(PARTS_DIR, 'Lleg__2_s2.step')
    color = '#2f3640'


class LowerPlate(_Part):
    """The lower chassis plate, z in [-5, 0]. Z-shaped, ending in a convex
    arc of r=30.11 mm about the joint centre."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s2.step')
    color = '#c0c4cc'


class FrontRightBracket(_Part):
    """Front-right leg bracket on the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s4.step')
    color = '#a8adb8'


class BackLeftBracket(_Part):
    """Back-left leg bracket on the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s5.step')
    color = '#a8adb8'


class FrontRightPivotSliver(_Part):
    """A 1.5 mm3 fragment on the front-right upper pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s1.step')
    color = '#9aa0a6'


class FrontRightLowerPivotSliver(_Part):
    """A 1.4 mm3 fragment on the front-right lower pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s3.step')
    color = '#9aa0a6'


class BackLeftPivotSliver(_Part):
    """A 0.1 mm3 fragment on the back-left lower pivot."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND_s0.step')
    color = '#9aa0a6'


class UpperPlate(_Part):
    """The upper chassis plate, z in [0, 5]. C-shaped: its central channel
    is what lets the joint cap slide along Y and turn."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s0.step')
    color = '#c0c4cc'


class FrontLeftBracket(_Part):
    """Front-left leg bracket on the upper plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s1.step')
    color = '#a8adb8'


class BackRightBracket(_Part):
    """Back-right leg bracket on the upper plate."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__1_s2.step')
    color = '#a8adb8'


class BatteryCell(_Part):
    """The cell. It sits inside its holder: an overlap the export already
    has, carried in the seated-part inventory."""

    step_source = os.path.join(PARTS_DIR, 'battery_v1_s0.step')
    color = '#191919'


class BatteryHolder(_Part):
    """The battery holder slung under the lower plate."""

    step_source = os.path.join(PARTS_DIR, 'battery_v1_s1.step')
    color = '#404040'


class TowerLeftPanel(_Part):
    """Electronics tower, left panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s3.step')
    color = '#7081ff'


class TowerRightPanel(_Part):
    """Electronics tower, right panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s4.step')
    color = '#7081ff'


class TowerSpine(_Part):
    """Electronics tower, central spine."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s2.step')
    color = '#7081ff'


class TowerHead(_Part):
    """Electronics tower, head panel."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s5.step')
    color = '#7081ff'


class TowerShelfRight(_Part):
    """Electronics tower, right shelf."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s0.step')
    color = '#7081ff'


class TowerShelfLeft(_Part):
    """Electronics tower, left shelf."""

    step_source = os.path.join(PARTS_DIR, 'COMPOUND__2_s1.step')
    color = '#7081ff'
