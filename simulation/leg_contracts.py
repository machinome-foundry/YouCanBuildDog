"""Contracts for the parallelogram legs.

A leg cannot be built on its own -- its ``swing`` port is bound by the
chassis half that carries it -- so these run against the whole machine,
and ``test_dog.py`` is what mixes them into a test case.

The anchor for every dimensional claim is the export itself, read through
``simulation.tools.probe``: the tests measure the pivot bores out of the
STEP and check the model against those, not against the constants the
model was built from.
"""

import numpy as np

from .layout import (KNEE_BORE_RADII, LEG_PIVOTS, LEG_SWING_MAX, LINK_LENGTH,
                     LINK_SPANS, PIN_REGISTRATION, PIVOT_OFFSET)
from .tools import probe

#: ``leg -> (short link product, long link product, lower leg product)``
#: as the export names them.
LEG_PRODUCTS = {
    'front_left': ('Uleg01', 'Uleg01 (1)', 'Lleg'),
    'front_right': ('Uleg01 (5)', 'Uleg01 (1) (1)', 'Lleg (1) (3)'),
    'back_left': ('Uleg01 (3)', 'Uleg01 (2)', 'Lleg (1) (3) (1)'),
    'back_right': ('Uleg03', 'Uleg01 (4)', 'Lleg (2)'),
}

#: Where each leg hangs in the tree.
LEG_PATHS = {
    'front_left': ('held', 'front_left'),
    'front_right': ('moving', 'front_right'),
    'back_left': ('moving', 'back_left'),
    'back_right': ('held', 'back_right'),
}

REST = dict(front_left=0.0, front_right=0.0, back_left=0.0,
            back_right=0.0, slide=0.0, turn=0.0)


def link_bores(leg, which):
    """The chassis and knee bores of one of a leg's two links.

    The chassis bore is the one at the pivot the leg swings about, so it
    is selected by position rather than by radius: the back-left short
    link carries a duplicate 1.40 mm bore 0.10 mm off its real one, which
    is the export debris this layer also carries as a part.
    """
    short_pivot, long_pivot = LEG_PIVOTS[leg]
    pivot = short_pivot if which == 'short' else long_pivot
    product = LEG_PRODUCTS[leg][0 if which == 'short' else 1]
    bores = probe.pivot_bores(product)
    chassis = min(bores, key=lambda b: np.hypot(b[0] - pivot[0],
                                                b[1] - pivot[1]))
    knee = min(bores, key=lambda b: -np.hypot(b[0] - chassis[0],
                                              b[1] - chassis[1]))
    return chassis, knee


class LegContracts:
    """The parallelogram, measured off the export and off the model.

    A mixin rather than a ``TestCase``: the runner collects the test
    classes a companion module *defines*, not the ones it imports, so
    ``test_dog.py`` mixes this into a ``TestCase`` of its own.
    """

    def leg(self, name):
        half, attribute = LEG_PATHS[name]
        return getattr(getattr(self.node, half), attribute)

    def pose(self, **overrides):
        state = dict(REST)
        state.update(overrides)
        self.node.set_state(**state)

    # -- the design, read out of the export ----------------------------

    def test_each_leg_is_a_parallelogram(self):
        """A leg's two links span the same vector, so the lower leg is
        carried on a parallelogram and cannot rotate."""
        for leg in LEG_PRODUCTS:
            short = np.subtract(*reversed(link_bores(leg, 'short')))
            long = np.subtract(*reversed(link_bores(leg, 'long')))
            self.assertLess(
                float(np.linalg.norm(short - long)), 0.05,
                f'{leg}: the two links do not span the same vector '
                f'(short {short}, long {long})')
            angle = np.degrees(np.arctan2(short[1], short[0])
                               - np.arctan2(long[1], long[0]))
            self.assertLess(abs(float(angle)), 0.1,
                            f'{leg}: the two links are not parallel')

    def test_measured_spans_are_the_recorded_ones(self):
        """The span each leg is modelled with is the span its bores say.

        Three legs measure the design's round 40 mm.  The back-left leg
        measures 39.9239 -- it is a different part -- and is modelled at
        its own size rather than at its siblings'.
        """
        for leg, recorded in LINK_SPANS.items():
            for which in ('short', 'long'):
                chassis, knee = link_bores(leg, which)
                measured = (knee[0] - chassis[0], knee[1] - chassis[1])
                self.assertLess(
                    float(np.linalg.norm(np.subtract(measured, recorded))),
                    0.002,
                    f'{leg} {which} link spans {measured}, '
                    f'recorded {recorded}')

    def test_three_legs_hit_the_design_length_and_one_does_not(self):
        """The back-left leg is 0.076 mm shorter than the other three."""
        lengths = {leg: float(np.hypot(*span))
                   for leg, span in LINK_SPANS.items()}
        for leg in ('front_left', 'front_right', 'back_right'):
            self.assertAlmostEqual(lengths[leg], LINK_LENGTH, delta=0.001,
                                   msg=f'{leg} should span {LINK_LENGTH}')
        self.assertLess(lengths['back_left'], LINK_LENGTH - 0.05,
                        'the back-left leg is no longer the short one; '
                        'has the export been fixed?')

    def test_knee_bores_are_the_recorded_radii(self):
        """The back-left knee is drilled 1.40 where the others are 1.60,
        so one pin cannot serve all four legs."""
        for leg, radius in KNEE_BORE_RADII.items():
            _chassis, knee = link_bores(leg, 'long')
            product = LEG_PRODUCTS[leg][1]
            at_radius = probe.pivot_bores(product, radius=radius)
            self.assertIn(
                knee, at_radius,
                f'{leg}: the knee bore is not {radius} mm as recorded')

    def test_pin_registration_is_the_recorded_one(self):
        """Where a link's knee bore misses its lower leg's own bore.

        Three legs register exactly; the back-right leg is 0.1048 mm out,
        which is the export's error and is held here so it cannot drift.
        """
        for leg, recorded in PIN_REGISTRATION.items():
            _chassis, knee = link_bores(leg, 'short')
            lower = probe.pivot_bores(LEG_PRODUCTS[leg][2])[0]
            measured = (knee[0] - lower[0], knee[1] - lower[1])
            self.assertLess(
                float(np.linalg.norm(np.subtract(measured, recorded))), 0.002,
                f'{leg}: pin registration {measured}, recorded {recorded}')

    def test_pivot_offsets_match_between_chassis_and_knee(self):
        """The parallelogram's short side is the same at both ends."""
        for leg in LEG_PRODUCTS:
            short_chassis, short_knee = link_bores(leg, 'short')
            long_chassis, long_knee = link_bores(leg, 'long')
            at_chassis = np.subtract(long_chassis, short_chassis)
            at_knee = np.subtract(long_knee, short_knee)
            self.assertLess(float(np.linalg.norm(at_chassis - at_knee)), 0.05,
                            f'{leg}: chassis offset {at_chassis} does not '
                            f'match knee offset {at_knee}')
            self.assertLess(
                float(np.linalg.norm(at_chassis - np.array(PIVOT_OFFSET))),
                0.05, f'{leg}: chassis offset {at_chassis} is not the '
                      f'recorded {PIVOT_OFFSET}')

    # -- the model, measured on the meshes ------------------------------

    def test_the_foot_pad_never_rotates(self):
        """Its axis-aligned extents are the same at every angle, which a
        pad that tipped could not manage."""
        for leg in LEG_PRODUCTS:
            pad = self.leg(leg).foot_pad
            self.pose()
            rest = pad.mesh.extents.copy()
            for angle in (4.0, 9.0, 13.0, LEG_SWING_MAX):
                self.pose(**{leg: angle})
                moved = pad.mesh.extents
                self.assertLess(
                    float(np.max(np.abs(moved - rest))), 0.01,
                    f'{leg}: the foot pad changed shape in the world at '
                    f'{angle} deg, so it rotated')
        self.pose()

    def test_the_foot_travels_on_its_own_link_circle(self):
        """The pad's centroid moves by the chord of the link circle,
        ``2 * span * sin(angle / 2)`` -- arithmetic the test does itself
        from the span the bores measured."""
        for leg, span in LINK_SPANS.items():
            radius = float(np.hypot(*span))
            pad = self.leg(leg).foot_pad
            self.pose()
            start = pad.mesh.centroid.copy()
            for angle in (4.0, 9.0, 13.0, LEG_SWING_MAX):
                self.pose(**{leg: angle})
                travelled = float(np.linalg.norm(pad.mesh.centroid - start))
                expected = 2 * radius * np.sin(np.radians(angle) / 2)
                self.assertAlmostEqual(
                    travelled, expected, delta=0.02,
                    msg=f'{leg} at {angle} deg: the foot travelled '
                        f'{travelled:.3f}, the link circle says {expected:.3f}')
        self.pose()

    def test_the_foot_lifts_off_the_floor(self):
        """It rises monotonically, and by at least 8 mm at full swing."""
        for leg in LEG_PRODUCTS:
            pad = self.leg(leg).foot_pad
            heights = []
            for angle in (0.0, 4.0, 9.0, 13.0, LEG_SWING_MAX):
                self.pose(**{leg: angle})
                heights.append(float(pad.mesh.bounds[0][2]))
            for lower, higher in zip(heights, heights[1:]):
                self.assertGreater(higher, lower + 0.5,
                                   f'{leg} does not rise monotonically: '
                                   f'{heights}')
            self.assertGreater(heights[-1] - heights[0], 8.0,
                               f'{leg} lifts only {heights[-1] - heights[0]:.2f} '
                               f'mm at {LEG_SWING_MAX} deg')
        self.pose()

    def test_each_link_turns_about_its_own_chassis_pivot(self):
        """Every vertex keeps its distance to the pivot the leg is
        declared to swing about.  A link turned about anything else --
        the wrong pivot, the origin, its own centroid -- would not."""
        for leg in LEG_PRODUCTS:
            short_pivot, long_pivot = LEG_PIVOTS[leg]
            for name, pivot in (('short_link', short_pivot),
                                ('long_link_inner', long_pivot),
                                ('long_link_outer', long_pivot)):
                link = getattr(self.leg(leg), name)
                self.pose()
                rest = np.sort(self._radii(link.mesh.vertices, pivot))
                for angle in (9.0, LEG_SWING_MAX):
                    self.pose(**{leg: angle})
                    moved = np.sort(self._radii(link.mesh.vertices, pivot))
                    self.assertLess(
                        float(np.max(np.abs(moved - rest))), 0.01,
                        f'{leg}.{name} at {angle} deg does not turn about '
                        f'its declared pivot {pivot}')
        self.pose()

    @staticmethod
    def _radii(vertices, pivot):
        """Distance of each vertex from the X-parallel axis through
        ``pivot``."""
        return np.hypot(vertices[:, 1] - pivot[0], vertices[:, 2] - pivot[1])
