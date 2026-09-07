"""James Bruton's dog02, as the machine its export and its sketch make.

Six drivers, one per servo in ``DogCode/DogCode.ino``:

* ``front_left``, ``front_right``, ``back_left``, ``back_right`` swing one
  leg each, in degrees, positive lifting the foot.  Zero is the export's
  own pose, standing on all four pads.
* ``slide`` moves the two chassis halves along the fore-aft axis against
  each other, in millimetres.
* ``turn`` rotates them against each other about the joint centre, in
  degrees.

That is the whole machine: lift a diagonal pair, move the halves, plant,
lift the other pair, move back, plant, and the dog has taken a step.
"""

from solid_node.node import AssemblyNode
from solid_node.simulation import Driver, Instruction

from .chassis import HeldHalf, MovingHalf
from .layout import (JOINT_CENTRE_X, JOINT_CENTRE_Y, LEG_SWING_MAX, SKETCH_STEP_TIME,
                     SLIDE_MAX, TURN_MAX, us_to_slide, us_to_swing, us_to_turn,
                     SKETCH_LEG_LIFT_US, SKETCH_SLIDE_AFT_US,
                     SKETCH_SLIDE_FORE_US, SKETCH_TURN_US)

#: The sketch's own lift, in degrees on this model's drivers.
LIFT = us_to_swing(SKETCH_LEG_LIFT_US)
#: The sketch's own slide ends, in mm.
SLIDE_FORE = us_to_slide(SKETCH_SLIDE_FORE_US)
SLIDE_AFT = us_to_slide(SKETCH_SLIDE_AFT_US)
#: The sketch's own turn, in degrees.
TURN = us_to_turn(SKETCH_TURN_US)


class Dog(AssemblyNode):
    """The whole machine."""

    held = HeldHalf()
    moving = MovingHalf()

    front_left = Driver(default=0.0, range=(0.0, LEG_SWING_MAX), unit='deg')
    front_right = Driver(default=0.0, range=(0.0, LEG_SWING_MAX), unit='deg')
    back_left = Driver(default=0.0, range=(0.0, LEG_SWING_MAX), unit='deg')
    back_right = Driver(default=0.0, range=(0.0, LEG_SWING_MAX), unit='deg')
    slide = Driver(default=0.0, range=(-SLIDE_MAX, SLIDE_MAX), unit='mm')
    turn = Driver(default=0.0, range=(-TURN_MAX, TURN_MAX), unit='deg')

    instructions = {
        # The sketch's own poses.  `Lift A` is servo1 and servo2's pair,
        # `Lift B` is servo3 and servo4's; each walk sequence alternates
        # them with a move of the halves, one `stepTime` a stage.
        'Rest': Instruction(
            {'front_left': 0.0, 'front_right': 0.0,
             'back_left': 0.0, 'back_right': 0.0,
             'slide': 0.0, 'turn': 0.0},
            duration=SKETCH_STEP_TIME),
        'Lift A': Instruction(
            {'front_right': LIFT, 'back_left': LIFT,
             'front_left': 0.0, 'back_right': 0.0},
            duration=SKETCH_STEP_TIME),
        'Lift B': Instruction(
            {'front_left': LIFT, 'back_right': LIFT,
             'front_right': 0.0, 'back_left': 0.0},
            duration=SKETCH_STEP_TIME),
        'Slide Fore': Instruction({'slide': SLIDE_FORE},
                                  duration=SKETCH_STEP_TIME),
        'Slide Aft': Instruction({'slide': SLIDE_AFT},
                                 duration=SKETCH_STEP_TIME),
        'Turn': Instruction({'turn': TURN, 'slide': 0.0},
                            duration=SKETCH_STEP_TIME),
    }

    def simulate(self):
        self.held.front_left_swing = self.front_left
        self.held.back_right_swing = self.back_right
        self.moving.front_right_swing = self.front_right
        self.moving.back_left_swing = self.back_left

        # The joint: turn about the centre the two plates' arcs share,
        # then slide along the channel the held plate holds still.
        self.moving.translate([-JOINT_CENTRE_X, -JOINT_CENTRE_Y, 0])
        self.moving.rotate(self.turn, [0, 0, 1])
        self.moving.translate([JOINT_CENTRE_X,
                               JOINT_CENTRE_Y + self.slide, 0])
