"""Where the export says a fastener goes.

The design draws no fasteners: every joint in ``dog02_9g.stp`` is a bore
holding nothing.  This module reads the bores back and says what each one
is for, so ``simulation/fasteners.py`` states a table a contract can
re-derive from the CAD rather than a table someone typed.

A **site** is one screw: an axis, the run of material it passes through,
and the parts it joins.  Sites are found by collecting every cylindrical
face whose radius is one this machine fastens with, grouping them by the
axis line they share, and cutting each axis into runs at a gap wider than
any part is thick.  A run touching only one part is not a fastener: it is
a bore holding nothing, and they are reported separately.

Nothing here builds a node.  It reads ``simulation/parts/``, which
``simulation.tools.split_step`` derives from the upstream STEP.
"""

import math
import os
from collections import defaultdict

from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBndLib import BRepBndLib
from OCP.GeomAbs import GeomAbs_Cone, GeomAbs_Cylinder
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

from .split_step import PARTS_DIR, ensure_parts

#: Bore radii this machine fastens with.  1.60 is M3 close clearance
#: (3.2 mm), 2.00 the loose clearance the chassis and tower use (4.0 mm),
#: and 1.40 the 2.8 mm pilot a thread-forming M3 is driven into.  Every
#: other radius in the export is a lightening hole, a cable pass, a servo
#: cutout or an arc, and none of them is drilled to any of these.
CLEARANCE_RADII = (1.60, 2.00)
PILOT_RADIUS = 1.40
FASTENER_RADII = CLEARANCE_RADII + (PILOT_RADIUS,)

#: Two bores on one axis belong to one screw unless more than this much
#: air separates them.  The widest real gap a screw crosses here is the
#: 6.0 mm between a lower leg's two cheeks; the narrowest gap between two
#: different screws is the 68 mm between the left and right side of a
#: shared pivot axis, so anything in between separates them.
RUN_GAP = 8.0

#: A countersink is drawn at ninety degrees included, so its wall rises
#: one millimetre of radius for every millimetre of depth.
SINK_HALF_ANGLE = 45.0

#: Two axes this close apart are one axis.  The export places the
#: back-right leg's links 0.1048 mm off their own lower leg and leaves a
#: duplicate bore 0.10 mm from the real one; both would otherwise read as
#: a second screw beside the first.
AXIS_TOLERANCE = 0.2


def _read(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(path) != IFSelect_RetDone:
        raise RuntimeError(f'could not read {path}')
    reader.TransferRoots()
    return reader.OneShape()


def _axis_extent(face, direction):
    """How far a face reaches along its own axis."""
    box = Bnd_Box()
    BRepBndLib.Add_s(face, box)
    low = box.Get()[:3]
    high = box.Get()[3:]
    index = max(range(3), key=lambda i: abs(direction[i]))
    return low[index], high[index]


def cones(names):
    """Every 90-degree countersink in the derived parts.

    A countersink says two things a cylinder cannot: that the screw is a
    flat head, and where its head really bears -- not at the mouth of the
    4 mm bore, but at the mouth of the cone two millimetres further out.
    Reading them is what puts the ten threaded screws where they go.
    """
    ensure_parts()
    found = []
    for file_name in sorted(os.listdir(PARTS_DIR)):
        if not file_name.endswith('.step'):
            continue
        shape = _read(os.path.join(PARTS_DIR, file_name))
        part = names.get(file_name, file_name)
        explorer = TopExp_Explorer(shape, TopAbs_FACE)
        while explorer.More():
            face = TopoDS.Face_s(explorer.Current())
            surface = BRepAdaptor_Surface(face)
            if surface.GetType() == GeomAbs_Cone:
                cone = surface.Cone()
                if abs(math.degrees(cone.SemiAngle())
                       - SINK_HALF_ANGLE) < 1e-6:
                    found.append(_cone(part, cone, face))
            explorer.Next()
    return found


def _cone(part, cone, face):
    axis = cone.Axis()
    direction = tuple(round(value, 6) + 0.0 for value in
                      (axis.Direction().X(), axis.Direction().Y(),
                       axis.Direction().Z()))
    point = (axis.Location().X(), axis.Location().Y(), axis.Location().Z())
    grows = next(value for value in direction if value) > 0
    if not grows:
        direction = tuple(-value + 0.0 for value in direction)
    along = sum(p * d for p, d in zip(point, direction))
    foot = tuple(p - along * d for p, d in zip(point, direction))
    low, high = _axis_extent(face, direction)
    # The reference radius is measured at the axis location; the cone
    # widens along its own direction, which the flip above may have
    # reversed.
    step = 1.0 if grows else -1.0
    return dict(part=part, direction=direction,
                foot=tuple(round(value, 4) for value in foot),
                low=low, high=high,
                radius_low=cone.RefRadius() + step * (low - along),
                radius_high=cone.RefRadius() + step * (high - along))


def bores(names):
    """Every fastener-radius bore in the derived parts, in world coordinates.

    ``names`` maps a derived STEP file name to the part name to report.
    Each bore is ``(part, radius, direction, foot, low, high)`` where
    ``direction`` is the axis unit vector with a positive leading
    component, ``foot`` the axis line's closest point to the origin, and
    ``low``/``high`` the face's reach along the axis.
    """
    ensure_parts()
    found = []
    for file_name in sorted(os.listdir(PARTS_DIR)):
        if not file_name.endswith('.step'):
            continue
        shape = _read(os.path.join(PARTS_DIR, file_name))
        part = names.get(file_name, file_name)
        explorer = TopExp_Explorer(shape, TopAbs_FACE)
        while explorer.More():
            face = TopoDS.Face_s(explorer.Current())
            surface = BRepAdaptor_Surface(face)
            if surface.GetType() == GeomAbs_Cylinder:
                cylinder = surface.Cylinder()
                radius = round(cylinder.Radius(), 4)
                if radius in FASTENER_RADII:
                    found.append(_bore(part, radius, cylinder, face))
            explorer.Next()
    return found


def _bore(part, radius, cylinder, face):
    axis = cylinder.Axis()
    direction = tuple(round(value, 6) + 0.0 for value in
                      (axis.Direction().X(), axis.Direction().Y(),
                       axis.Direction().Z()))
    leading = next(value for value in direction if value)
    if leading < 0:
        direction = tuple(-value + 0.0 for value in direction)
    point = (axis.Location().X(), axis.Location().Y(), axis.Location().Z())
    along = sum(p * d for p, d in zip(point, direction))
    foot = tuple(p - along * d for p, d in zip(point, direction))
    low, high = _axis_extent(face, direction)
    return dict(part=part, radius=radius, direction=direction,
                foot=tuple(round(value, 4) for value in foot),
                low=low, high=high)


def _axis_groups(found):
    """Group bores by the axis line they lie on, within AXIS_TOLERANCE."""
    groups = []
    for bore in found:
        for group in groups:
            if group['direction'] != bore['direction']:
                continue
            if max(abs(a - b) for a, b
                   in zip(group['foot'], bore['foot'])) <= AXIS_TOLERANCE:
                group['bores'].append(bore)
                break
        else:
            groups.append(dict(direction=bore['direction'],
                               foot=bore['foot'], bores=[bore]))
    return groups


def sites(names):
    """``(fastener_sites, lone_bores)`` read off the export.

    A site is a dict with the axis ``direction``, the ``foot`` of its axis
    line, the ``low`` and ``high`` the screw spans, and ``parts`` mapping
    each joined part to the radii it is drilled to.  A lone bore has the
    same shape and exactly one part.
    """
    found = []
    lone = []
    sinks = cones(names)
    for group in _axis_groups(bores(names)):
        runs = []
        for bore in sorted(group['bores'], key=lambda b: b['low']):
            if runs and bore['low'] <= runs[-1]['high'] + RUN_GAP:
                runs[-1]['high'] = max(runs[-1]['high'], bore['high'])
                runs[-1]['bores'].append(bore)
            else:
                runs.append(dict(low=bore['low'], high=bore['high'],
                                 bores=[bore]))
        for run in runs:
            parts = defaultdict(set)
            for bore in run['bores']:
                parts[bore['part']].add(bore['radius'])
            site = dict(direction=group['direction'], foot=group['foot'],
                        low=round(run['low'], 4), high=round(run['high'], 4),
                        parts={part: sorted(radii)
                               for part, radii in sorted(parts.items())},
                        extents={part: _part_extent(run['bores'], part)
                                 for part in sorted(parts)})
            site['sink'] = _sink_of(site, sinks)
            (found if len(parts) > 1 else lone).append(site)
    key = (lambda site: (site['direction'], site['foot'], site['low']))
    return sorted(found, key=key), sorted(lone, key=key)


def _sink_of(site, sinks):
    """The countersink at one end of a site's run, if it has one.

    Returned as ``(mouth, mouth_radius)``: how far out along the axis the
    head really bears, and how wide the cone is there.  A cone counts
    when it is on the site's own axis, belongs to one of its parts, and
    its narrow end meets one end of the run.
    """
    for cone in sinks:
        if cone['direction'] != site['direction']:
            continue
        if max(abs(a - b) for a, b
               in zip(cone['foot'], site['foot'])) > AXIS_TOLERANCE:
            continue
        if cone['part'] not in site['parts']:
            continue
        narrow_low = cone['radius_low'] < cone['radius_high']
        narrow, mouth = ((cone['low'], cone['high']) if narrow_low
                         else (cone['high'], cone['low']))
        radius = max(cone['radius_low'], cone['radius_high'])
        for end in (site['low'], site['high']):
            if abs(narrow - end) < 1e-3:
                return (round(mouth, 4), round(radius, 4))
    return None


def _part_extent(run_bores, part):
    """How far one part's own bores reach along the axis."""
    mine = [bore for bore in run_bores if bore['part'] == part]
    return (round(min(bore['low'] for bore in mine), 4),
            round(max(bore['high'] for bore in mine), 4))
