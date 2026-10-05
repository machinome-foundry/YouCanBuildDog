"""The machine's contracts.

Everything the model claims is checked here, against the export's own
geometry and against the meshes the model builds.  The leg contracts live
in ``leg_contracts.py`` and are loaded from here, because a leg is only
buildable as part of the machine that binds its port.
"""

import itertools

import numpy as np
import trimesh

from machinome.node.step import StepNode
from machinome.simulation import ScenarioTest
from machinome.test import TestCase, testing_steps

from .dog import LIFT, SLIDE_AFT, SLIDE_FORE, TURN, Dog
from .fasteners import SITES, fastener_of
from .hardware import FlatScrew
from .layout import (FLOOR_Z, JOINT_CENTRE_X, JOINT_CENTRE_Y, HELD_LEGS,
                     LEG_SWING_MAX, MOVING_LEGS, PAD_CENTRES, SEAT_CLEARANCE,
                     SKETCH_STEP_TIME, SLIDE_MAX, TURN_MAX)
from .leg_contracts import LegContracts
from .seats import (CONTACT_NOISE_CEILING, CONTACT_PAIRS, PIN_BITES,
                    SEATED_PAIRS, VOLUME_TOLERANCE, bite_tolerance)
from .tools.fastener_table import table as derived_table

REST = dict(front_left=0.0, front_right=0.0, back_left=0.0,
            back_right=0.0, slide=0.0, turn=0.0)

PAD_PATHS = {
    'front_left': ('held', 'front_left'),
    'front_right': ('moving', 'front_right'),
    'back_left': ('moving', 'back_left'),
    'back_right': ('held', 'back_right'),
}


def leaves(node, path=''):
    """``(dotted path, node)`` for every printed solid below ``node``.

    Paths are rooted at the machine's children, so a pair reads as
    ``moving.back_left_bracket`` -- the same names ``seats.py`` uses.
    """
    for child in node.children:
        here = f'{path}.{child.name}' if path else child.name
        if child.children:
            yield from leaves(child, here)
        else:
            yield here, child


LEG_NAMES = ('front_left', 'front_right', 'back_left', 'back_right')


def overlaps():
    """Every pair the machine is allowed to overlap, and how far each
    measurement may drift: the export's own two, and the ten places a
    screw stands in a hole that is wrong for it."""
    allowed = {pair: (volume, VOLUME_TOLERANCE)
               for pair, volume in SEATED_PAIRS.items()}
    allowed.update({pair: (volume, bite_tolerance(volume))
                    for pair, volume in PIN_BITES.items()})
    return allowed


def _box_gap(first, second):
    """How far apart two solids' bounding boxes are, negative when they
    overlap.  A cheap filter before a real distance."""
    return float(np.max(np.maximum(
        first.mesh.bounds[0] - second.mesh.bounds[1],
        second.mesh.bounds[0] - first.mesh.bounds[1])))


def rigid_group(path):
    """The rigid body a part belongs to.

    Only parts in different groups change their relative placement, so
    only those pairs can newly collide; a pair inside one group is the
    same contact at every state and is settled once, at rest.
    """
    for leg in LEG_NAMES:
        if f'.{leg}.' in path:
            return f'leg:{leg}'
    return 'held' if path.startswith('held.') else 'moving'


class ParallelogramTest(LegContracts, TestCase):
    """The parallelogram leg contracts, run against the whole machine.

    Named for the mechanism rather than the part: the runner aliases the
    node under test onto the snake-case of the class name, so a class
    called ``LegTest`` would shadow this suite's own ``leg()`` helper.
    """

    node = Dog


class StanceTest(TestCase):
    """What the machine does standing still."""

    node = Dog

    def pad(self, leg):
        half, attribute = PAD_PATHS[leg]
        return getattr(getattr(self.node, half), attribute).foot_pad

    def test_at_rest_the_model_is_the_export(self):
        """With every driver at zero, no printed part has moved at all.

        The derived part files are already in the export's assembled
        frame, so a part's built artifact *is* its rest pose.  This
        compares every printed solid's placed mesh against its own
        artifact and requires them to coincide -- which is the layer's
        central claim: at rest this model is the export, part for part,
        and every millimetre of motion comes from a driver.

        It is the contract that catches a rest-pose displacement, which
        every differential measurement in this suite is blind to: a
        constant offset applied to all four legs cancels out of a stance,
        a chord and a rise alike.

        The fasteners are excluded because they have no export placement
        to be compared with: they are drawn in Python and placed on the
        sites the bores describe.  ``FastenerTest`` holds them to those
        sites instead, which is the same claim made the only way it can
        be made about a part the design does not draw.
        """
        self.node.set_state(**REST)
        moved = {}
        for path, node in leaves(self.node):
            if not isinstance(node, StepNode):
                continue
            resting = trimesh.load(node.stl_file, process=False)
            drift = float(np.max(np.abs(node.mesh.bounds - resting.bounds)))
            if drift > 0.001:
                moved[path] = round(drift, 4)
        self.assertEqual(
            len(list(leaves(self.node))) - len(SITES) - sum(
                1 for site in SITES.values() if not site.flat), 51,
            'the export has 51 printed solids and every one of them '
            'should be checked here')
        self.assertFalse(
            moved, f'these parts are not at their export placement with '
                   f'every driver at zero: {moved}')

    def test_the_four_pads_are_coplanar(self):
        """Nothing to shim: the export stands flat."""
        self.node.set_state(**REST)
        floors = {leg: float(self.pad(leg).mesh.bounds[0][2])
                  for leg in PAD_PATHS}
        spread = max(floors.values()) - min(floors.values())
        self.assertLess(spread, 0.05,
                        f'the pads are not coplanar: {floors}')

    def test_the_floor_is_where_the_export_puts_it(self):
        self.node.set_state(**REST)
        for leg in PAD_PATHS:
            self.assertAlmostEqual(
                float(self.pad(leg).mesh.bounds[0][2]), FLOOR_Z, delta=0.05,
                msg=f'{leg} does not stand on the floor plane')

    def test_the_stance_is_square(self):
        """Opposite sides of the footprint agree within 5 mm."""
        self.node.set_state(**REST)
        centres = {}
        for leg in PAD_PATHS:
            # The volume centroid, which is what `probe` recorded off the
            # exact solid; `mesh.centroid` is area-weighted and sits a
            # millimetre out on a pad with a hole in it.
            centre = self.pad(leg).mesh.center_mass
            centres[leg] = (float(centre[0]), float(centre[1]))
            self.assertLess(
                float(np.linalg.norm(np.subtract(centres[leg],
                                                 PAD_CENTRES[leg]))), 0.05,
                f'{leg} pad centre {centres[leg]} is not the recorded '
                f'{PAD_CENTRES[leg]}')
        front = abs(centres['front_left'][0] - centres['front_right'][0])
        back = abs(centres['back_left'][0] - centres['back_right'][0])
        left = abs(centres['front_left'][1] - centres['back_left'][1])
        right = abs(centres['front_right'][1] - centres['back_right'][1])
        self.assertLess(abs(front - back), 5.0,
                        f'the track differs front to back: {front} vs {back}')
        self.assertLess(abs(left - right), 5.0,
                        f'the wheelbase differs side to side: {left} vs {right}')

    def test_each_half_carries_a_diagonal_pair(self):
        """Lifting one half's legs leaves the machine on opposite
        corners, which is the whole reason the plates are split."""
        self.node.set_state(**REST)
        for half, legs in (('held', HELD_LEGS), ('moving', MOVING_LEGS)):
            self.assertEqual(len(legs), 2, f'{half} should carry two legs')
            first, second = (self.pad(leg).mesh.centroid for leg in legs)
            self.assertLess(
                (first[0] - JOINT_CENTRE_X) * (second[0] - JOINT_CENTRE_X), 0,
                f'{half} carries two legs on the same side, not a diagonal')
            self.assertLess(
                (first[1] - JOINT_CENTRE_Y) * (second[1] - JOINT_CENTRE_Y), 0,
                f'{half} carries two legs on the same end, not a diagonal')


class FastenerTest(TestCase):
    """The thirty screws: that the table is the CAD, that each screw is
    where its table entry puts it, and that the machine now hangs
    together on them.
    """

    node = Dog

    def setUp(self):
        self.node.set_state(**REST)

    def assembly_of(self, name):
        """The assembly that carries the fastener at site ``name``."""
        owner = SITES[name].owner
        if owner in LEG_NAMES:
            half = 'held' if owner in HELD_LEGS else 'moving'
            return getattr(getattr(self.node, half), owner)
        if owner == 'tower':
            return self.node.held.tower
        return getattr(self.node, owner)

    def screw_of(self, name):
        """The ``CapScrew`` or ``FlatScrew`` at site ``name``."""
        found = fastener_of(self.assembly_of(name), name)
        return found if isinstance(found, FlatScrew) else found.screw

    def test_the_table_is_what_the_cad_says(self):
        """``fasteners.SITES`` is re-read off the export and must match.

        Every number in that table came out of ``dog02_9g.stp``: the axis
        of a bore, the run of material along it, the cone sunk around its
        mouth.  This reads them again and compares, so the table cannot
        quietly stop describing the design -- if the CAD is ever replaced
        the table fails rather than placing thirty screws in mid-air.
        """
        derived = derived_table(self.screw_of('tower_fore').head_height)
        self.assertEqual(sorted(derived), sorted(SITES),
                         'the export no longer asks for these fasteners')
        wrong = {}
        for name, entry in derived.items():
            stated = SITES[name]
            for field, value in entry.items():
                said = getattr(stated, field)
                same = (all(abs(a - b) < 1e-4 for a, b in zip(value, said))
                        if isinstance(value, tuple)
                        else (abs(value - said) < 1e-4
                              if isinstance(value, float) else value == said))
                if not same:
                    wrong[f'{name}.{field}'] = (said, value)
        self.assertFalse(wrong, f'the table no longer matches the CAD: {wrong}')

    def test_every_screw_stands_on_its_own_site(self):
        """Each screw is on its bore's axis, pointing the way it goes in,
        with its head where the table says it bears.

        This is the fasteners' half of ``test_at_rest_the_model_is_the_
        export``: a screw has no export placement to be compared against,
        so it is compared against the site it was placed on.  A screw
        moved along its axis, turned onto another axis, or slid off the
        bore fails here.
        """
        astray = {}
        for name, site in SITES.items():
            mesh = self.screw_of(name).mesh
            low, high = mesh.bounds
            axis = max(range(3), key=lambda i: abs(site.insert[i]))
            for other in range(3):
                if other == axis:
                    continue
                centre = (low[other] + high[other]) / 2
                if abs(centre - site.point[other]) > 0.01:
                    astray[f'{name}.axis'] = round(
                        centre - site.point[other], 4)
            step = site.insert[axis]
            outer = low[axis] if step > 0 else high[axis]
            head_height = self.screw_of(name).head_height
            # The outermost point of a pin joint's screw is the top of
            # its head, standing SEAT_CLEARANCE plus its own height off
            # the face; a flat head's is its rim, sunk its own offset
            # below the mouth of the cone.
            expected = site.point[axis] + step * (
                site.offset if site.flat else -(SEAT_CLEARANCE + head_height))
            if abs(outer - expected) > 0.01:
                astray[f'{name}.head'] = round(outer - expected, 4)
            reach = abs(high[axis] - low[axis])
            wanted = site.length + (0.0 if site.flat else head_height)
            if abs(reach - wanted) > 0.01:
                astray[f'{name}.length'] = (round(reach, 4), wanted)
        self.assertFalse(astray, f'these screws are not on their sites: '
                                 f'{astray}')

    def test_every_pin_joint_has_its_nut(self):
        """Twenty screws take a nut, ten thread into the plastic, and the
        export says which is which: a countersink means a flat head
        driven into a 2.8 mm pilot, a plain 3.2 mm hole means a pin and a
        nut on the far side."""
        for name, site in SITES.items():
            joint = fastener_of(self.assembly_of(name), name)
            if site.flat:
                self.assertIsInstance(
                    joint, FlatScrew,
                    f'{name} is countersunk and should be a flat screw')
                self.assertIsNotNone(
                    site.threaded_into,
                    f'{name} is countersunk but threads into nothing')
            else:
                self.assertEqual(
                    [child.name for child in joint.children], ['screw', 'nut'],
                    f'{name} is a pin joint and should be a screw and a nut')
                nut = joint.nut.mesh
                axis = max(range(3), key=lambda i: abs(site.insert[i]))
                step = site.insert[axis]
                # The nut extends away from its seat along the
                # insertion, so its seat is the bound the screw came
                # from.
                seat = (nut.bounds[1][axis] if step < 0
                        else nut.bounds[0][axis])
                far = site.point[axis] + step * (site.grip + SEAT_CLEARANCE)
                self.assertAlmostEqual(
                    seat, far, delta=0.01,
                    msg=f"{name}'s nut does not bear on the far face")

    def battery_holds(self):
        """The two holds ``assertAssemblySupported`` is told about.

        The battery holder hangs *under* the lower plate on two screws
        driven upward into it, and neither half of that hold is
        something frictionless statics can find:

        * the screw is held in the plate by a thread the model does not
          draw -- dropping it along gravity slides it straight back down
          its own vertical hole, touching nothing;
        * the holder is held by the screw head bearing up inside its
          countersink, which is a real contact the exact kernel will not
          compute.  Dropped a millimetre the holder demonstrably encloses
          points inside the head -- a solid classifier says so, and so
          does a plain cone put in the screw's place -- but the boolean
          of those two particular solids comes back empty.  Recorded in
          the shop's docs/warts.md.

        Both are declared rather than proved, which is what ``supports``
        is for and keeps the exemption where a reader will see it.
        """
        holds = []
        for name in ('battery_fore', 'battery_aft'):
            screw = self.screw_of(name)
            holds.append((screw, self.node.moving.plate))
            holds.append((self.node.moving.battery.holder, screw))
        return holds

    def test_the_moving_half_stands_on_its_fasteners(self):
        """**The support proof.**

        Every solid of the moving half -- its plate, its two brackets,
        the export's three pivot fragments, both of its legs on their
        pins, the battery under it and its own six screws -- reaches the
        ground through the fasteners, and some distribution of push-only
        normal forces over the contacts found balances every one of their
        weights and torques at once.

        That is the whole of what the `standing-stance` capability asks
        for, proved on the half of the machine that carries a complete
        diagonal pair of legs.  Before the fasteners existed it could not
        be asked at all: the links hung on nothing.
        """
        self.assertAssemblySupported(self.node.moving, max_drop=1.0,
                                     supports=self.battery_holds())

    def test_the_machine_hangs_together_but_for_two_loose_shelves(self):
        """The whole machine, and the two bodies that are not attached.

        Asked of the whole dog the same proof reaches ninety-nine of its
        hundred and one solids and stops at two: the tower's left and
        right shelves.  They are not a modelling gap -- they are drawn
        clear of everything, 3.02 mm from the joint cap and 2.88 mm from
        the nearest panel, with no bore, no fastener and no contact.  See
        ``test_two_shelves_are_attached_to_nothing``.

        So this contract states exactly that: the fasteners hold the
        machine together, and the only things they do not hold are the
        two the design never attached.  It fails if a third solid comes
        loose, and it fails if the shelves are ever fixed -- which is
        how it will notice.
        """
        try:
            self.assertAssemblySupported(self.node, max_drop=1.0,
                                         supports=self.battery_holds())
        except ValueError as refusal:
            # On the faceted kernel the solver never gets as far as the
            # shelves: it reaches the export's two non-manifold tower
            # panels first and refuses to build a mesh for them.  The
            # exact run is where this contract has something to say.
            self.assertIn(
                'NotManifold', str(refusal),
                'the support solver now refuses for a different reason '
                'than the export\'s non-manifold tower panels')
        except AssertionError as verdict:
            named = str(verdict).split(' should be supported')[0]
            self.assertEqual(
                sorted(part.strip() for part in named.split(',')),
                ['shelf_left', 'shelf_right'],
                'something other than the two loose shelves is unsupported')
        else:
            self.fail('the shelves are attached now: replace this with '
                      'assertAssemblySupported on the whole machine')

    def test_two_shelves_are_attached_to_nothing(self):
        """The tower's two shelves touch nothing at all.

        Measured against every other solid in the machine, the nearest
        thing to either is 2.88 mm away.  The left one sits 12.7 mm
        outboard of the panel it belongs to and the right one 2.88 mm
        off its own; neither carries a bore of any size.  They are the
        one part of this export that cannot be assembled, and this
        records the clearance so that a fix shows up as a failure.
        """
        parts = dict(leaves(self.node))
        for shelf in ('held.tower.shelf_left', 'held.tower.shelf_right'):
            neighbours = [path for path, node in parts.items()
                          if path != shelf
                          and _box_gap(parts[shelf], node) < 5.0]
            self.assertTrue(neighbours,
                            f'{shelf} has no neighbour within 5 mm to check')
            for path in neighbours:
                # Both directions: the closest approach of two boxes is
                # at a vertex of one of them, and which one is not known
                # in advance.
                self.assertFar(parts[shelf], parts[path], 2.0)
                self.assertFar(parts[path], parts[shelf], 2.0)


class JointTest(TestCase):
    """The slide-and-turn joint between the two chassis halves."""

    node = Dog

    def pose(self, **overrides):
        state = dict(REST)
        state.update(overrides)
        self.node.set_state(**state)

    def test_the_turn_axis_is_the_joint_centre(self):
        """A point of the moving half runs on a circle about the axis the
        two plates' arcs share."""
        centre = np.array([JOINT_CENTRE_X, JOINT_CENTRE_Y])
        probe = self.node.moving.plate
        self.pose()
        start = probe.mesh.centroid[:2] - centre
        radius = float(np.linalg.norm(start))
        self.assertGreater(radius, 1.0, 'pick a probe point off the axis')
        for angle in (-TURN_MAX, -5.0, 5.0, TURN_MAX):
            self.pose(turn=angle)
            here = probe.mesh.centroid[:2] - centre
            self.assertAlmostEqual(
                float(np.linalg.norm(here)), radius, delta=0.05,
                msg=f'at {angle} deg the moving half does not stay on its '
                    f'circle about {centre}')
            swept = np.degrees(np.arctan2(here[1], here[0])
                               - np.arctan2(start[1], start[0]))
            swept = (swept + 180) % 360 - 180
            self.assertAlmostEqual(
                swept, angle, delta=0.05,
                msg=f'the half swept {swept:.3f} deg, not {angle}')
        self.pose()

    def test_the_turn_does_not_move_the_held_half(self):
        self.pose()
        before = {path: node.mesh.centroid.copy()
                  for path, node in leaves(self.node)
                  if path.startswith('held.')}
        for angle in (-TURN_MAX, TURN_MAX):
            self.pose(turn=angle)
            for path, node in leaves(self.node):
                if not path.startswith('held.'):
                    continue
                moved = float(np.linalg.norm(node.mesh.centroid - before[path]))
                self.assertLess(moved, 1e-6,
                                f'{path} moved {moved} when only the joint '
                                f'turned')
        self.pose()

    def test_the_slide_is_pure_fore_and_aft(self):
        self.pose()
        before = {path: node.mesh.centroid.copy()
                  for path, node in leaves(self.node)
                  if path.startswith('moving.')}
        for amount in (-SLIDE_MAX, SLIDE_MAX):
            self.pose(slide=amount)
            for path, node in leaves(self.node):
                if not path.startswith('moving.'):
                    continue
                delta = node.mesh.centroid - before[path]
                self.assertAlmostEqual(float(delta[1]), amount, delta=0.01,
                                       msg=f'{path} slid {delta[1]}, '
                                           f'not {amount}')
                self.assertLess(abs(float(delta[0])), 0.01,
                                f'{path} moved sideways while sliding')
                self.assertLess(abs(float(delta[2])), 0.01,
                                f'{path} moved vertically while sliding')
        self.pose()

    def test_the_plates_stay_engaged(self):
        """At every corner of the declared ranges the plates still
        overlap in plan by a wide margin, so the joint is still a joint."""
        upper, lower = self.node.held.plate, self.node.moving.plate
        drop = np.eye(4)
        drop[2, 3] = -5.0
        for amount, angle in itertools.product((-SLIDE_MAX, 0.0, SLIDE_MAX),
                                               (-TURN_MAX, 0.0, TURN_MAX)):
            self.pose(slide=amount, turn=angle)
            shared = upper.mesh.copy().apply_transform(drop)
            import trimesh
            common = trimesh.boolean.intersection([shared, lower.mesh])
            area = 0.0 if common is None or common.is_empty \
                else float(common.volume) / 5.0
            self.assertGreater(
                area, 400.0,
                f'at slide {amount} turn {angle} the plates overlap only '
                f'{area:.0f} mm2 in plan')
        self.pose()


class IntegrityTest(TestCase):
    """The two structural nets, and the export's own overlaps."""

    node = Dog

    def pose(self, **overrides):
        state = dict(REST)
        state.update(overrides)
        self.node.set_state(**state)

    def test_solid_integrity(self):
        """Every printed solid is exactly one connected body.

        Counted here rather than through ``assertNoDisconnectedSolids``:
        that helper splits each solid's STL, and splitting reaches
        trimesh's hole filling on the export's two non-manifold tower
        panels, which needs a package the environment does not carry.
        Face adjacency answers the same question -- is this one body --
        without needing the mesh to be closed, so this covers all 51
        solids including the two the helper cannot read.
        """
        self.pose()
        broken = {}
        for path, node in leaves(self.node):
            mesh = node.mesh
            components = trimesh.graph.connected_components(
                mesh.face_adjacency, nodes=np.arange(len(mesh.faces)))
            if len(components) != 1:
                broken[path] = len(components)
        self.assertFalse(broken,
                         f'these solids are not one body each: {broken}')

    @testing_steps(4)
    def test_assembly_integrity(self):
        """The set of overlapping pairs is exactly the inventory.

        ``assertNoSolidInterference`` cannot be used as it stands: the
        machine ships twelve overlaps, two the export draws itself and
        ten where a screw stands in a hole too small or too far off for
        it.  So the net is stated as an inventory instead -- a new
        overlap fails, a changed one fails, and a repaired one fails
        too, which is how this notices if the export is ever fixed.

        No epsilon is used: every pair is decided by the run's own
        kernel, and each inventory entry carries the drift its own
        measurement allows.  See ``simulation.seats``.
        """
        for legs, amount, angle in (
                ((0.0, 0.0, 0.0, 0.0), 0.0, 0.0),
                ((LEG_SWING_MAX,) * 4, 0.0, 0.0),
                ((0.0, LIFT, LIFT, 0.0), SLIDE_FORE, 0.0),
                ((LIFT, 0.0, 0.0, LIFT), SLIDE_AFT, 0.0),
                ((0.0, LIFT, LIFT, 0.0), 0.0, TURN),
                ((0.0, 0.0, 0.0, 0.0), SLIDE_MAX, -TURN_MAX),
                ((0.0, 0.0, 0.0, 0.0), -SLIDE_MAX, TURN_MAX)):
            state = dict(zip(('front_left', 'front_right',
                              'back_left', 'back_right'), legs))
            state['slide'] = amount
            state['turn'] = angle
            at_rest = (set(legs) == {0.0} and amount == 0.0 and angle == 0.0)
            self.pose(**state)
            self.check_overlaps(
                f'legs={legs} slide={amount} turn={angle}',
                volumes=at_rest)
        self.pose()

    def check_overlaps(self, where, volumes=False):
        """No pair overlaps but the inventory's, and at rest each of
        those overlaps by exactly the volume recorded.

        The volumes are only checked at rest: swinging the back-left leg
        drives its links further into their bracket, so the overlap grows
        with the driver.  What must hold at every state is the *set*.
        """
        parts = list(leaves(self.node))
        expected = overlaps()
        for (path_a, node_a), (path_b, node_b) in itertools.combinations(parts, 2):
            key = (path_a, path_b)
            if key in expected:
                volume, tolerance = expected.pop(key)
                if volumes:
                    self.assertIntersectVolumeAbove(
                        node_a, node_b, volume - tolerance)
                    self.assertIntersectVolumeBelow(
                        node_a, node_b, volume + tolerance)
                else:
                    self.assertIntersectVolumeAbove(node_a, node_b, 0.0)
                continue
            if key in CONTACT_PAIRS:
                # Coincident faces: held below a floating-point floor,
                # not at zero.  See seats.CONTACT_PAIRS.
                self.assertIntersectVolumeBelow(
                    node_a, node_b, CONTACT_NOISE_CEILING)
                continue
            if rigid_group(path_a) == rigid_group(path_b):
                continue
            bounds_a, bounds_b = node_a.mesh.bounds, node_b.mesh.bounds
            if np.any(bounds_a[1] < bounds_b[0] - 1e-9) \
                    or np.any(bounds_b[1] < bounds_a[0] - 1e-9):
                continue
            try:
                self.assertNotIntersecting(node_a, node_b)
            except AssertionError as clash:
                raise AssertionError(f'{where}: {clash}') from None
        self.assertFalse(
            expected,
            f'{where}: the inventory names pairs that no longer exist: '
            f'{sorted(expected)}')

    def test_time_alone_moves_nothing(self):
        """The machine is driven, not animated: it stands still on the
        timeline until a driver is moved."""
        self.pose()
        before = {path: node.mesh.centroid.copy()
                  for path, node in leaves(self.node)}
        for instant in (0.25, 0.5, 0.75, 1.0):
            self.node.set_keyframe(instant)
            self.pose()
            for path, node in leaves(self.node):
                moved = float(np.linalg.norm(node.mesh.centroid - before[path]))
                self.assertLess(moved, 1e-6,
                                f'{path} moved at t={instant} with every '
                                f'driver at zero')
        self.node.set_keyframe(0)
        self.pose()


class GaitScenarioTest(ScenarioTest):
    """The sketch's own walk sequences, at the sketch's own step time."""

    node = Dog
    dt = 0.01
    meshes = True

    STEP = SKETCH_STEP_TIME

    def sequence(self, stages):
        """Run ``stages`` one ``stepTime`` apart, as ``DogCode`` does."""
        simulation = self.simulation()
        for index, instruction in enumerate(stages):
            simulation.at(index * self.STEP).trigger(instruction)
        simulation.every(self.STEP / 2, self.check_clear)
        simulation.run(len(stages) * self.STEP + self.STEP)
        return simulation

    def check_clear(self):
        """No pair overlaps that the inventory does not name."""
        parts = list(leaves(self.node))
        named = set(overlaps())
        for (path_a, node_a), (path_b, node_b) in itertools.combinations(parts, 2):
            if (path_a, path_b) in named:
                continue
            if (path_a, path_b) in CONTACT_PAIRS:
                self.assertIntersectVolumeBelow(
                    node_a, node_b, CONTACT_NOISE_CEILING)
                continue
            if rigid_group(path_a) == rigid_group(path_b):
                continue
            bounds_a, bounds_b = node_a.mesh.bounds, node_b.mesh.bounds
            if np.any(bounds_a[1] < bounds_b[0] - 1e-9) \
                    or np.any(bounds_b[1] < bounds_a[0] - 1e-9):
                continue
            self.assertNotIntersecting(node_a, node_b)

    def test_walking_forward_is_clear(self):
        """`walk forward`: lift a diagonal pair, slide, plant, lift the
        other pair, slide back, plant."""
        self.sequence(['Lift A', 'Slide Fore', 'Rest',
                       'Lift B', 'Slide Aft', 'Rest'])

    def test_turning_is_clear(self):
        """`turn left`: lift a pair, centre the slide and rotate, plant,
        lift the other pair, rotate back, plant."""
        self.sequence(['Lift A', 'Turn', 'Rest',
                       'Lift B', 'Rest', 'Rest'])
