"""Everything measured off the export, in millimetres and degrees.

Nothing here is guessed.  Each constant records what was measured and
where, so a reader can go back to the part and check it.  This module
defines no node, so editing it rebuilds exactly the nodes that import it.
"""

# --- the machine frame -------------------------------------------------
#
# The export's own frame is kept: +X lateral, +Y fore-aft and the
# direction the legs swing, +Z up.

#: The floor.  All four foot pads' undersides measure this same value to
#: within 1e-5 mm, so the export stands flat with nothing to shim.
FLOOR_Z = -88.02108

#: The vertical axis the two chassis plates turn about.  The lower plate
#: ends in a convex arc of r = 30.11082 mm about (-0.09271, 7.60266) and
#: the upper plate in one of r = 33.67284 about (-0.09370, 7.60329); the
#: two centres agree within 0.001 mm and this is their mean.
JOINT_CENTRE_X = -0.09321
JOINT_CENTRE_Y = 7.60298

#: A part is never modelled flush against its seat; two coincident faces
#: cannot be asked whether they touch.  Unused so far: every part here is
#: placed by the export's own geometry, which already carries its fits.
SEAT_CLEARANCE = 0.05

# --- the leg parallelogram ---------------------------------------------
#
# Every leg's two links span the same vector between their chassis pivot
# and their knee pivot, measured from the pivot bores themselves.  Three
# legs span 40.0000 mm.  The back-left leg spans 39.9239 -- 0.076 mm
# short -- and is not the same part as its siblings: see LINK_SPANS.

#: The span of the two links of each leg, ``(dy, dz)`` from the chassis
#: pivot to the knee pivot, measured from the bores.  Within any one leg
#: the two links agree to 1e-4 mm, which is what makes it a parallelogram
#: and what keeps the foot pad level.
LINK_SPANS = {
    'front_left': (22.9431, -32.7661),
    'front_right': (22.9431, -32.7661),
    'back_left': (22.8404, -32.7450),
    'back_right': (22.9431, -32.7661),
}

#: The design's round number, which three of the four legs hit to 4e-5 mm.
LINK_LENGTH = 40.0000

#: The radius the knee pivot is bored to on each leg.  The back-left leg
#: is drilled 1.40 where the other three are 1.60: a pin that passes
#: through any other leg's knee will not enter this one.
KNEE_BORE_RADII = {
    'front_left': 1.60,
    'front_right': 1.60,
    'back_left': 1.40,
    'back_right': 1.60,
}

#: The offset between a leg's two chassis pivots, and equally between its
#: two knee pivots -- the parallelogram's short side.
PIVOT_OFFSET = (-13.9965, -13.9922)

#: Chassis pivots (y, z) of the upper (short) and lower (long) link.  The
#: two front legs share one pair and the two back legs another.
FRONT_SHORT_PIVOT = (-38.6569, -15.3431)
FRONT_LONG_PIVOT = (-52.6534, -29.3354)
BACK_SHORT_PIVOT = (66.4458, -15.3642)
BACK_LONG_PIVOT = (52.4492, -29.3564)

#: Which pivots each leg swings about.
LEG_PIVOTS = {
    'front_left': (FRONT_SHORT_PIVOT, FRONT_LONG_PIVOT),
    'front_right': (FRONT_SHORT_PIVOT, FRONT_LONG_PIVOT),
    'back_left': (BACK_SHORT_PIVOT, BACK_LONG_PIVOT),
    'back_right': (BACK_SHORT_PIVOT, BACK_LONG_PIVOT),
}

#: The knee pivot (y, z) each leg's carried parts orbit around: the
#: short-link chassis pivot plus the leg's own measured span, both
#: already recorded above.  Derived, not measured -- it is exactly the
#: point `LINK_SPANS` already describes relative to the chassis pivot,
#: and it is what an `Orbit`'s `carries` names for the parallelogram's
#: carried bodies (`layout.LINK_SPANS`, "the leg parallelogram").
LEG_KNEE_PIVOTS = {
    leg: (LEG_PIVOTS[leg][0][0] + span[0], LEG_PIVOTS[leg][0][1] + span[1])
    for leg, span in LINK_SPANS.items()
}

#: How far a link's knee bore misses the lower leg's own upper bore at
#: rest, per leg, as ``(dy, dz)``.  Three legs register exactly.  The
#: **back-right** leg is out by 0.1048 mm, the export's own placement
#: offset of (0.0927, -0.1027, 0.0211) applied to its links but not to
#: its lower leg.  Recorded rather than corrected: it is the export's
#: error, and `test_leg.py` holds it to these values so a change shows.
PIN_REGISTRATION = {
    'front_left': (0.0000, 0.0000),
    'front_right': (0.0000, 0.0000),
    'back_left': (0.0000, 0.0000),
    'back_right': (0.1027, -0.0211),
}

# --- the stance --------------------------------------------------------

#: Foot pad centres (x, y) at rest.
PAD_CENTRES = {
    'front_left': (-52.438, -42.471),
    'front_right': (52.253, -42.471),
    'back_left': (-52.438, 62.529),
    'back_right': (52.253, 62.529),
}

#: Which chassis half carries which leg.  Each half takes one diagonal
#: pair, which is what lets the machine lift two feet and stay on the
#: other two.
HELD_LEGS = ('front_left', 'back_right')
MOVING_LEGS = ('front_right', 'back_left')

# --- driver ranges -----------------------------------------------------
#
# Swept in whole units, over every pair of parts that can move against
# each other, until a pair not already overlapping at rest shares volume.
# The readings are in `docs/measurements.md`.

#: How far a leg may swing.  The front-left, front-right and back-right
#: legs are clear through 60 degrees, which is more than the mechanism
#: could ever want; the **back-left** leg fouls the lower plate at 18,
#: because its two links already sit inside their own bracket at rest.
#: One malformed leg therefore sets the range for all four.
LEG_SWING_MAX = 17.0

#: How far the halves may slide against each other.
#:
#: Nothing in the export bounds this.  The upper plate's channel is open
#: at one end, so the lower plate's tongue simply slides out of it: parts
#: stay clear through +/-40 mm and the joint cap still covers 460 mm2 of
#: tongue at -30.  The bound is the servo's stroke, which the sketch
#: states only in microseconds.  This value is therefore a stated
#: modelling choice -- a 32 mm stride against a 105 mm stance -- and not
#: a measurement.  See design.md decision D8.
SLIDE_MAX = 16.0

#: How far the halves may turn against each other.
#:
#: Turn alone is clear through +40 degrees and to -13; at -14 the
#: back-left leg's outer link reaches the battery holder slung under the
#: lower plate.  But slide and turn are not independent: at the corner
#: slide = +16 with turn = -13 the lower plate drives into its own
#: front-right bracket.  Swept over every corner of the declared ranges,
#: +/-11 is the largest turn that stays clear everywhere, so that is the
#: range -- a joint's limit is the limit of the box it is driven in, not
#: of one axis at a time.
TURN_MAX = 11.0

# --- the sketch --------------------------------------------------------
#
# `DogCode/DogCode.ino` commands microseconds and never states its
# servo's degrees per microsecond, nor whether a horn linkage reduces it.
# Rather than invent a scale, the drivers are physical and the sketch's
# own excursions are mapped onto them by these constants.

#: The sketch's rest pulse, and the pulse it drives a leg to when lifting
#: it: `servo1Pos = 1800` at rest, `1000` lifted.  An 800 us excursion.
SKETCH_LEG_REST_US = 1800
SKETCH_LEG_LIFT_US = 1000

#: The sketch's slider and rotation pulses: centre 1500, slide to 1000 or
#: 2000, rotate to 800.
SKETCH_SLIDE_CENTRE_US = 1500
SKETCH_SLIDE_FORE_US = 1000
SKETCH_SLIDE_AFT_US = 2000
SKETCH_TURN_CENTRE_US = 1500
SKETCH_TURN_US = 800

#: `stepTime` in the sketch: every stage of every walk sequence waits this
#: long, in seconds here.
SKETCH_STEP_TIME = 0.200


def us_to_swing(pulse):
    """The leg swing angle, in degrees, the sketch's `pulse` stands for.

    The sketch's full 800 us lift is mapped onto the full swing the parts
    admit, so `SKETCH_LEG_LIFT_US` lands exactly on `LEG_SWING_MAX` and
    `SKETCH_LEG_REST_US` on zero.  See design.md decision D4.
    """
    span = SKETCH_LEG_REST_US - SKETCH_LEG_LIFT_US
    return (SKETCH_LEG_REST_US - pulse) / span * LEG_SWING_MAX


def us_to_slide(pulse):
    """The slide, in mm, the sketch's `pulse` stands for."""
    span = SKETCH_SLIDE_AFT_US - SKETCH_SLIDE_CENTRE_US
    return (pulse - SKETCH_SLIDE_CENTRE_US) / span * SLIDE_MAX


def us_to_turn(pulse):
    """The turn, in degrees, the sketch's `pulse` stands for."""
    span = SKETCH_TURN_CENTRE_US - SKETCH_TURN_US
    return (SKETCH_TURN_CENTRE_US - pulse) / span * TURN_MAX
