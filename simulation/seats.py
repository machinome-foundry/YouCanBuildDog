"""The overlaps the export already has.

Two rigid bodies cannot share volume, so a model of a real machine should
have none.  This export has two, and they are not the model's doing: the
back-left leg's two links are drawn *inside* the bracket they hang on.
That leg is a stale copy throughout -- its links span 39.9239 mm where
the other three span 40.0000, its knee is bored 1.40 where theirs are
1.60, and its short link carries a duplicate bore 0.10 mm off the real
one.  The interference is of a piece with the rest of it.

The contract is therefore an inventory rather than an epsilon.  The test
asks that the set of overlapping pairs is exactly this set at every state
it sweeps, and that at rest each one's volume is what was measured.  A
new overlap fails, a changed one fails, and so does a repaired one --
which is the point: if the export is ever fixed upstream, this notices.

Volumes are exact -- both members are ``StepNode``s -- in mm3, at rest.
Away from rest they grow: swinging the back-left leg to its 17 degree
limit drives the short link to 18.13 mm3 and the outer long link to
10.55, which is why only the rest state pins a number.
"""

#: ``(path, path): volume`` for every pair of printed solids that shares
#: volume at rest, as dotted paths from the root.
SEATED_PAIRS = {
    ('moving.back_left_bracket', 'moving.back_left.short_link'): 17.28173,
    ('moving.back_left_bracket', 'moving.back_left.long_link_outer'): 9.30991,
}

#: How far a measured overlap may drift before the contract complains.
#:
#: Wide enough to span the two kernels and no wider.  The same pair reads
#: 17.28173 mm3 exact and 17.24780 faceted, and 9.30991 against 9.30610:
#: the faceted answer is the same overlap measured on 0.1 mm tessellation.
#: 0.05 mm3 covers both, which is 0.3% of the smaller overlap -- close
#: enough that a real change to either part moves it straight out of
#: range, and far from an epsilon that could hide an interference.
VOLUME_TOLERANCE = 0.05


#: Pairs the export draws **face to face**, with no clearance at all.
#:
#: Measured at rest, six pairs of parts that move against each other have
#: a minimum surface distance of exactly 0.000000 mm:
#:
#: * the two chassis plates, which are the sliding joint -- the lower
#:   occupies z in [-5, 0] and the upper z in [0, 5], so they share the
#:   plane z = 0 across their whole overlap;
#: * the joint cap on the lower plate's tongue, the other face of that
#:   same joint;
#: * and four leg links lying flat on the brackets they pivot on.
#:
#: A printed machine cannot work like that: a sliding joint and a pivot
#: both need a running clearance, and the drawing gives them none.  That
#: is a finding about the design, recorded in design.md.  Note that the
#: four legs are not even drawn alike in this respect -- the front-left
#: and back-right legs touch their brackets, the front-right leg has a
#: gap, and the back-left leg's links are inside theirs.
#:
#: For the contract it means these pairs' exact booleans are degenerate:
#: coplanar faces answered by floating point, returning 0 at some states
#: and slivers of 1e-16 to 1e-13 mm3 at others, flipping with nothing but
#: the order the transforms composed in.  They are therefore held *below*
#: a floating-point floor rather than at exactly zero.  The floor is not
#: a clearance and is not tuned to hide anything: it is many orders of
#: magnitude below the smallest feature in the machine, and a real
#: interference between parts this size would exceed it by as much again.
CONTACT_PAIRS = {
    ('held.plate', 'moving.plate'),
    ('held.joint_cap', 'moving.plate'),
    ('held.front_left_bracket', 'held.front_left.short_link'),
    ('held.front_left_bracket', 'held.front_left.long_link_inner'),
    ('held.back_right_bracket', 'held.back_right.short_link'),
    ('held.back_right_bracket', 'held.back_right.long_link_outer'),
}

#: The floating-point floor for a coincident-face pair, in mm3.
CONTACT_NOISE_CEILING = 1e-9
