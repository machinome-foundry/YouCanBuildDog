"""The machine's contracts.

Everything the model claims is checked here, against the export's own
geometry and against the meshes the model builds.  The leg contracts live
in ``leg_contracts.py`` and are loaded from here, because a leg is only
buildable as part of the machine that binds its port.
"""

import itertools

import numpy as np
import trimesh

from solid_node.simulation import ScenarioTest
from solid_node.test import TestCase, testing_steps

from .dog import LIFT, SLIDE_AFT, SLIDE_FORE, TURN, Dog
from .layout import (FLOOR_Z, JOINT_CENTRE_X, JOINT_CENTRE_Y, HELD_LEGS,
                     LEG_SWING_MAX, MOVING_LEGS, PAD_CENTRES, SKETCH_STEP_TIME,
                     SLIDE_MAX, TURN_MAX)
from .leg_contracts import LegContracts
from .seats import (CONTACT_NOISE_CEILING, CONTACT_PAIRS,
                    SEATED_PAIRS, VOLUME_TOLERANCE)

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
        """With every driver at zero, no part has moved at all.

        The derived part files are already in the export's assembled
        frame, so a part's built artifact *is* its rest pose.  This
        compares every solid's placed mesh against its own artifact and
        requires them to coincide -- which is the layer's central claim:
        at rest this model is the export, part for part, and every
        millimetre of motion comes from a driver.

        It is the contract that catches a rest-pose displacement, which
        every differential measurement in this suite is blind to: a
        constant offset applied to all four legs cancels out of a stance,
        a chord and a rise alike.
        """
        self.node.set_state(**REST)
        moved = {}
        for path, node in leaves(self.node):
            resting = trimesh.load(node.stl_file, process=False)
            drift = float(np.max(np.abs(node.mesh.bounds - resting.bounds)))
            if drift > 0.001:
                moved[path] = round(drift, 4)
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

    def test_the_machine_cannot_be_proved_to_stand(self):
        """**The machine's support is NOT proved, and this records why.**

        ``assertAssemblySupported`` is the contract the `standing-stance`
        capability asks for, and it cannot pass, for a reason that is
        about the design rather than about this layer: **the export draws
        no fasteners.**  Every joint in the machine is a bore with no pin
        in it -- the links hang on the brackets, the lower legs hang on
        the links, and the plates hang on each other through holes that
        hold nothing.  The load path is in M3 hardware the builder buys,
        and none of it is in the CAD.  So the solver is right: as drawn,
        nothing above the feet is supported by anything.

        This test therefore records the boundary rather than asserting a
        pass it cannot honestly get: the feet *are* grounded, and the
        break is exactly at the first pin joint above them.  Modelling
        the hardware is a later slice, and until then the machine's
        support is an open question, not a satisfied requirement.

        On the faceted kernel the solver does not get that far -- it
        refuses the export's two non-manifold tower panels first -- so
        both refusals are accepted here, and each is checked for the
        reason it gives.
        """
        self.node.set_state(**REST)
        try:
            self.assertAssemblySupported(self.node, max_drop=1.0)
        except AssertionError as verdict:
            unsupported = str(verdict)
            self.assertIn('no support path reaches a grounded solid',
                          unsupported,
                          'the support solver now fails for a different '
                          'reason than the missing fasteners')
            named = unsupported.split(' should be supported')[0]
            self.assertNotIn(
                'foot_pad', named,
                'the foot pads should still be the grounded solids')
            self.assertNotIn(
                'cheek', named,
                'the lower-leg cheeks should still reach the ground')
            self.assertIn(
                'short_link', named,
                'the break should be at the first pin joint above the feet')
        except ValueError as refusal:
            self.assertIn(
                'NotManifold', str(refusal),
                'the support solver now refuses for a different reason '
                'than the export\'s non-manifold tower panels')
        else:
            self.fail('the assembly is now supported: has the export '
                      'gained its fasteners? Replace this with the real '
                      'support contract.')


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
        export ships two overlaps of its own, both the back-left leg's
        links inside their own bracket.  So the net is stated as an
        inventory instead -- a new overlap fails, a changed one fails,
        and a repaired one fails too, which is how this notices if the
        export is ever fixed.

        No epsilon is used: every pair is decided exactly, both members
        being ``StepNode``s.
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
        expected = dict(SEATED_PAIRS)
        for (path_a, node_a), (path_b, node_b) in itertools.combinations(parts, 2):
            key = (path_a, path_b)
            if key in expected:
                volume = expected.pop(key)
                if volumes:
                    self.assertIntersectVolumeAbove(
                        node_a, node_b, volume - VOLUME_TOLERANCE)
                    self.assertIntersectVolumeBelow(
                        node_a, node_b, volume + VOLUME_TOLERANCE)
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
        named = set(SEATED_PAIRS)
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
