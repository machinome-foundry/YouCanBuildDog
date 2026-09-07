"""Derive the whole fastener table from the export.

``simulation.fasteners`` states the table; this derives it.  Keeping the
derivation here rather than in a one-off script is what lets a contract
re-read the CAD and hold the stated table to it, so no number in that
file can drift from the design it was read off.

Nothing here builds a node.
"""

import math
import re

from ..hardware import (M3_FLAT_ANGLE, M3_FLAT_DIAMETER, M3_DIAMETER,
                        M3_LENGTHS, M3_NUT_THICKNESS)
from ..layout import HELD_LEGS, SEAT_CLEARANCE
from ..parts import part_files
from .fastener_sites import PILOT_RADIUS, sites

LEGS = ('front_left', 'front_right', 'back_left', 'back_right')

#: The head of a flat screw must stand clear of the cone it sits in by
#: ``SEAT_CLEARANCE`` measured along the surface.  Both cones run at
#: roughly forty-five degrees to the axis, so that is this much clear
#: measured across it.
RADIAL_CLEARANCE = SEAT_CLEARANCE * math.sqrt(2)

_CAMEL = re.compile(r'(?<!^)(?=[A-Z])')


def _snake(name):
    return _CAMEL.sub('_', name).lower()


def classify(site):
    """``(name, owner)`` for one site, or ``(None, None)`` for the one
    axis that carries no screw.

    A site is named for the joint it makes and owned by whatever the
    screw does not move against: a chassis pivot belongs to the half the
    leg turns on, a knee and an ankle to the leg they ride with.
    """
    parts = set(site['parts'])
    legs = {leg for leg in ('FrontLeft', 'FrontRight', 'BackLeft', 'BackRight')
            if any(part.startswith(leg) for part in parts)}
    if legs:
        leg = _snake(legs.pop())
        has = lambda word: any(word in part for part in parts)
        if has('Bracket'):
            half = 'held' if leg in HELD_LEGS else 'moving'
            return f"{leg}_{'short' if has('ShortLink') else 'long'}_pivot", half
        if has('Shin'):
            return f'{leg}_ankle', leg
        return f"{leg}_knee_{'short' if has('ShortLink') else 'long'}", leg
    if 'BatteryHolder' in parts:
        return ('battery_fore' if site['foot'][1] < 0 else 'battery_aft'), 'moving'
    if parts == {'JointCap', 'TowerSpine'}:
        return ('tower_fore' if site['foot'][1] < 0 else 'tower_aft'), 'held'
    if parts == {'TowerHead', 'TowerSpine'}:
        return ('head_lower' if site['foot'][2] < 40 else 'head_upper'), 'tower'
    if parts == {'TowerLeftPanel', 'TowerSpine'}:
        return ('left_panel_fore' if site['foot'][1] < 0
                else 'left_panel_aft'), 'tower'
    if parts == {'TowerRightPanel', 'TowerSpine'}:
        return ('right_panel_fore' if site['foot'][1] < 0
                else 'right_panel_aft'), 'tower'
    if parts == {'JointCap', 'LowerPlate'}:
        # The joint's own axis: the only site whose two parts belong to
        # different chassis halves, and a screw there would lock the
        # joint.  See simulation/fasteners.py.
        return None, None
    raise AssertionError(f'unrecognised fastener site: {sorted(parts)}')


def _head_clearance(offset, mouth_radius, head_height):
    """The narrowest radial gap between a flat head sunk ``offset`` below
    the mouth and the hole it sits in.

    The hole is the countersink -- a cone falling one millimetre of
    radius per millimetre of depth, from ``mouth_radius`` down to the
    2.0 mm bore -- and then that bore.  The head is a cone of its own,
    3.0 mm at the rim and 1.5 at the shank.  Both profiles are straight,
    so their three corners decide the minimum.
    """
    slope = (M3_FLAT_DIAMETER / 2 - M3_DIAMETER / 2) / head_height
    junction = mouth_radius - 2.0

    def gap(depth):
        hole = mouth_radius - depth if depth <= junction else 2.0
        head = M3_FLAT_DIAMETER / 2 - (depth - offset) * slope
        return hole - head

    return min(gap(depth) for depth in
               (offset, junction, offset + head_height)
               if offset <= depth <= offset + head_height)


def _head_offset(mouth_radius, head_height):
    """How far below the mouth a flat head sits: as deep as it goes while
    still standing ``RADIAL_CLEARANCE`` off the cone."""
    low, high = 0.0, mouth_radius
    for _ in range(60):
        middle = (low + high) / 2
        if _head_clearance(middle, mouth_radius, head_height) >= RADIAL_CLEARANCE:
            low = middle
        else:
            high = middle
    return round(low, 4)


def _flat_entry(site, head_height):
    """Everything a countersunk site needs: where the head bears, which
    way the screw goes, and how much of it is thread-formed."""
    axis = max(range(3), key=lambda index: abs(site['direction'][index]))
    mouth, mouth_radius = site['sink']
    sign = -1 if mouth > site['high'] else 1
    far = site['low'] if sign < 0 else site['high']
    depth = lambda value: (value - mouth) * sign
    pilot = next(part for part, radii in site['parts'].items()
                 if PILOT_RADIUS in radii)
    pilot_start = min(depth(value) for value in site['extents'][pilot])
    offset = _head_offset(mouth_radius, head_height)
    room = depth(far)
    length = max(value for value in M3_LENGTHS if offset + value <= room + 1e-9)
    # The step from shank to root must not land exactly on the mouth of
    # the pilot bore: two coincident circles read as a sliver.
    engaged = round(max(0.0, offset + length
                        - (pilot_start - SEAT_CLEARANCE)), 4)
    point = list(site['foot'])
    point[axis] = round(mouth, 4)
    insert = [0.0, 0.0, 0.0]
    insert[axis] = float(sign)
    return dict(point=tuple(point), insert=tuple(insert), length=length,
                engaged=engaged, offset=offset, flat=True,
                threaded_into=pilot)


def _pin_entry(site):
    """A pin joint: the screw enters from outboard and takes a nut."""
    axis = max(range(3), key=lambda index: abs(site['direction'][index]))
    sign = -1 if abs(site['high']) > abs(site['low']) else 1
    entry = site['high'] if sign < 0 else site['low']
    grip = site['high'] - site['low']
    length = min(value for value in M3_LENGTHS
                 if value >= grip + 2 * SEAT_CLEARANCE + M3_NUT_THICKNESS)
    point = list(site['foot'])
    point[axis] = round(entry, 4)
    insert = [0.0, 0.0, 0.0]
    insert[axis] = float(sign)
    return dict(point=tuple(point), insert=tuple(insert), length=length,
                engaged=0.0, offset=0.0, flat=False, threaded_into=None)


def table(head_height):
    """``{name: entry}`` for every fastener the export asks for.

    ``head_height`` is a flat screw's own, which the hardware derives
    from its head angle; it is passed in rather than recomputed so the
    table always matches the screw actually drawn.
    """
    entries = {}
    for site in sites(part_files())[0]:
        name, owner = classify(site)
        if name is None:
            continue
        entry = (_flat_entry(site, head_height) if site['sink']
                 else _pin_entry(site))
        entry['owner'] = owner
        entry['grip'] = round(site['high'] - site['low'], 4)
        entries[name] = entry
    return entries
