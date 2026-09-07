"""The overlaps the machine has, and why each one is there.

Two rigid bodies cannot share volume, so a model of a real machine should
have none.  This one has twelve, in two families, and not one of them is
the model's doing.

**Two are drawn that way.**  The back-left leg's two links are drawn
*inside* the bracket they hang on: see ``SEATED_PAIRS``.

**Ten are a screw standing in a hole too small or too far off for it.**
Every fastener in ``simulation.fasteners`` is a real M3 in the hole the
export drilled for it, and on two of the four legs that hole is wrong:
see ``PIN_BITES``.

Either way the contract is an inventory rather than an epsilon.  The test
asks that the set of overlapping pairs is exactly these twelve at every
state it sweeps, and that at rest each one's volume is what was measured.
A new overlap fails, a changed one fails, and so does a repaired one --
which is the point: if the export is ever fixed upstream, this notices.

Six of the twelve are the back-left leg, which is a stale copy
throughout: its links span 39.9239 mm where the other three span
40.0000, its knees are bored 1.40 where theirs are 1.60, and its short
link carries a duplicate bore 0.10 mm off the real one.  Every one of its
defects shows up here as a volume.

Volumes are exact, in mm3, at rest.  Away from rest they grow: swinging
the back-left leg to its 17 degree limit drives its short link 18.13 mm3
into its bracket and the outer long link 10.55, which is why only the
rest state pins a number.
"""

#: ``(path, path): volume`` for the two pairs of printed solids the
#: export itself draws overlapping, as dotted paths from the root: the
#: back-left leg's two links, inside their own bracket.
SEATED_PAIRS = {
    ('moving.back_left_bracket', 'moving.back_left.short_link'): 17.28173,
    ('moving.back_left_bracket', 'moving.back_left.long_link_outer'): 9.30991,
}

#: Where a screw stands inside a part it passes through, in mm3 at rest.
#:
#: An M3 shank is 3.0 mm and the bore drilled for it 3.2, so a pin fits
#: every joint of this machine with a tenth of a millimetre to spare --
#: except on two legs, and each fails differently:
#:
#: * **the back-left leg** is bored 2.8 mm at both knees, 0.4 mm too
#:   small, so all three of its knee screws stand 4.56 mm3 inside their
#:   own links.  A builder cannot assemble this leg without reaming the
#:   four bores out to 3.2, and that is the plainest statement yet of
#:   what "stale copy" means for this leg;
#: * **the back-right leg** is bored correctly but *placed* 0.105 mm off
#:   its own lower leg, so a pin true to the lower leg shaves the links.
#:   The two 0.015 mm3 slivers are that 0.105 mm, measured; the 0.926 mm3
#:   one is the inner link's duplicate bore, which sits 0.10 mm from the
#:   real one and catches the pin along its whole length.
#:
#: The four remaining bites are the export's pivot *fragments* -- the
#: 1.5 mm3 slivers it leaves coincident with three brackets and one short
#: link, each drilled 2.8 where the part it duplicates is drilled 3.2.
#: They are artefacts, not parts, and the pin goes through them because
#: it goes through what they duplicate.
PIN_BITES = {
    # the back-left leg: bored 2.8 where it needs 3.2
    ('moving.back_left.short_link',
     'moving.back_left.back_left_knee_short.screw'): 4.55531,
    ('moving.back_left.long_link_inner',
     'moving.back_left.back_left_knee_long.screw'): 4.55531,
    ('moving.back_left.long_link_outer',
     'moving.back_left.back_left_knee_long.screw'): 4.55531,
    # the back-right leg: bored right, placed 0.105 mm off
    ('held.back_right.short_link',
     'held.back_right.back_right_knee_short.screw'): 0.01510,
    ('held.back_right.long_link_outer',
     'held.back_right.back_right_knee_long.screw'): 0.01519,
    ('held.back_right.long_link_inner',
     'held.back_right.back_right_knee_long.screw'): 0.92605,
    # the export's four pivot fragments
    ('moving.front_right_pivot_sliver',
     'moving.front_right_short_pivot.screw'): 1.46692,
    ('moving.front_right_lower_pivot_sliver',
     'moving.front_right_long_pivot.screw'): 1.44670,
    ('moving.back_left_pivot_sliver',
     'moving.back_left_long_pivot.screw'): 0.11916,
    ('moving.back_left.short_link_sliver',
     'moving.back_left_short_pivot.screw'): 1.46692,
}

#: How far a bite may drift before the contract complains.
#:
#: A bite is a sliver between two cylinders a tenth of a millimetre
#: apart, and that is the one measurement the two kernels genuinely
#: disagree about: the exact kernel reads the arc, the faceted one reads
#: the chord of a bore tessellated at 0.5.  Measured across all ten, the
#: disagreement is at most 6.5% of the volume and never more than
#: 0.051 mm3, so a floor of 0.06 and a slope of 0.12 covers every one
#: with room to spare -- and still refuses a bite that grows or shrinks
#: by a fifth, which is what a changed bore or a moved part would do.
BITE_TOLERANCE = 0.06
BITE_RELATIVE = 0.12


def bite_tolerance(volume):
    """How far this bite may drift."""
    return max(BITE_TOLERANCE, BITE_RELATIVE * volume)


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
