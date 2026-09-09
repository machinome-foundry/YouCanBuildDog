"""The two chassis halves.

The machine is two 5 mm plates stacked in Z, each carrying one *diagonal*
pair of legs.  Lifting one half's pair therefore leaves the machine
standing on the other half's, on opposite corners.

The joint between them is at the centre: the lower plate ends in a
tongue whose end is an arc about the joint centre, and that tongue is
trapped between the upper plate and the joint cap bolted on top of it.
The tongue can slide along the upper plate's channel and turn about the
arc's own centre, and those two freedoms are the whole of how the machine
walks and turns.

Which half carries the cap was settled by measurement, not by the export's
grouping, which puts the cap at the document root with no parent at all.
Swept against the plates, a cap carried by the *moving* half drives into
the upper plate after 2 degrees of turn and 20 mm of slide; a cap carried
by the *held* half stays clear through 30 degrees and 30 mm, which is
what a joint built to turn on a 30.11 mm arc must do.  The cap is
therefore part of the held half, and the electronics tower bolted through
it goes with it.

The battery is read the same way: its holder hangs 0.14 mm under the
lower plate, and the lower plate carries two r = 1.4 mm bores on the
centreline at y = -40.7 and y = +14.3, both inside the holder's footprint.
It bolts to the moving half.
"""

from solid_node.node import AssemblyNode
from solid_node.motion.ports import RotationalPort

from .fasteners import HELD, MOVING, TOWER, fastening, place
from .leg import BackLeftLeg, BackRightLeg, FrontLeftLeg, FrontRightLeg
from .parts import (BackLeftBracket, BackLeftPivotSliver, BackRightBracket,
                    BatteryCell, BatteryHolder, FrontLeftBracket,
                    FrontRightBracket, FrontRightLowerPivotSliver,
                    FrontRightPivotSliver, JointCap, LowerPlate, TowerHead,
                    TowerLeftPanel, TowerRightPanel, TowerShelfLeft,
                    TowerShelfRight, TowerSpine, UpperPlate)


class Tower(AssemblyNode):
    """The electronics tower, bolted through the joint cap.

    Its two mounting bores sit on the centreline at y = -15.1 and
    y = +30.4, whose midpoint is the joint centre: the tower stands
    squarely over the joint.
    """

    spine = TowerSpine()
    left_panel = TowerLeftPanel()
    right_panel = TowerRightPanel()
    head = TowerHead()
    shelf_left = TowerShelfLeft()
    shelf_right = TowerShelfRight()

    fasteners = [fastening(name) for name in TOWER]

    def render(self):
        place(self.fasteners)


class Battery(AssemblyNode):
    """The cell in its holder, slung under the lower plate."""

    cell = BatteryCell()
    holder = BatteryHolder()


class HeldHalf(AssemblyNode):
    """The upper plate, its two brackets, its diagonal leg pair, and the
    body the joint cap carries.

    This half is the frame the joint's motion is measured against, so
    nothing in it ever moves.
    """

    plate = UpperPlate()
    front_left_bracket = FrontLeftBracket()
    back_right_bracket = BackRightBracket()

    front_left = FrontLeftLeg()
    back_right = BackRightLeg()

    joint_cap = JointCap()
    tower = Tower()

    fasteners = [fastening(name) for name in HELD]

    front_left_swing = RotationalPort(unit='deg')
    back_right_swing = RotationalPort(unit='deg')

    def render(self):
        place(self.fasteners)

    def simulate(self):
        self.front_left.swing = self.front_left_swing
        self.back_right.swing = self.back_right_swing


class MovingHalf(AssemblyNode):
    """The lower plate, its two brackets, its diagonal leg pair, the
    battery it carries, and the export's three pivot fragments.

    The root slides and turns this whole half against ``HeldHalf``.
    """

    plate = LowerPlate()
    front_right_bracket = FrontRightBracket()
    back_left_bracket = BackLeftBracket()
    front_right_pivot_sliver = FrontRightPivotSliver()
    front_right_lower_pivot_sliver = FrontRightLowerPivotSliver()
    back_left_pivot_sliver = BackLeftPivotSliver()

    front_right = FrontRightLeg()
    back_left = BackLeftLeg()

    battery = Battery()

    fasteners = [fastening(name) for name in MOVING]

    front_right_swing = RotationalPort(unit='deg')
    back_left_swing = RotationalPort(unit='deg')

    def render(self):
        place(self.fasteners)

    def simulate(self):
        self.front_right.swing = self.front_right_swing
        self.back_left.swing = self.back_left_swing
