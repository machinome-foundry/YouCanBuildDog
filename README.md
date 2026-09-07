You Can Build this robot dog!

YouTube video: https://www.youtube.com/watch?v=2eKb_2N0SBI

---

## Simulation

`simulation/` is a [solid-node](https://pypi.org/project/solid-node/)
model of the dog: the 9g CAD read into the machine it makes, driven by
the six servos `DogCode.ino` drives, with contracts that prove the
assembly. It sits *on top of* `CAD/` and `DogCode/` and edits neither.

### Running it

```sh
pip install "solid-node[viewer]"
solid build                          # build and publish the model
solid test simulation/parts.py       # build all 51 parts
solid test simulation/dog.py         # the contracts (exact kernel)
solid test simulation/dog.py --faceted   # the same, faster, for the loop
solid develop                        # drive it in a browser
solid snapshot -o dog.png --autocenter --viewall
```

`leg.py` and `chassis.py` carry no companion of their own: a leg's swing
port is bound by the chassis half above it and a half's by the machine,
so neither is buildable alone and both are tested through
`simulation/dog.py`, whose companion holds every contract.

The first build derives one single-product STEP per solid from
`CAD/dog02_9g.stp` into `simulation/parts/`, which is ignored by Git: it
is a build product of a file the repository already carries. Run
`python -m simulation.tools.split_step --force` to redo it.

### The controls

Six drivers, one per servo:

| driver | what it does | range |
| --- | --- | --- |
| `front_left`, `front_right`, `back_left`, `back_right` | swings that leg, positive lifting the foot | 0 to 17° |
| `slide` | moves the two chassis halves fore and aft against each other | ±16 mm |
| `turn` | rotates them against each other about the joint centre | ±11° |

Zero on every driver is the CAD's own pose, standing on all four pads.
The machine does not move on the timeline: it moves when you move a
driver.

Six instructions replay the sketch's own poses — `Rest`, `Lift A`,
`Lift B`, `Slide Fore`, `Slide Aft`, `Turn` — each taking the sketch's
200 ms `stepTime`. `walk forward` is `Lift A`, `Slide Fore`, `Rest`,
`Lift B`, `Slide Aft`, `Rest`; a turn swaps the slide for the rotation.
Both sequences are run as scenario tests.

### How it is built

Ground up, if you want to read it in order:

1. `simulation/tools/split_step.py` — the CAD, one solid per file.
2. `simulation/parts.py` — 51 nodes, one per printed piece, named for
   what each is on the machine.
3. `simulation/layout.py` — every number measured off the CAD.
4. `simulation/leg.py` — the parallelogram leg.
5. `simulation/chassis.py` — the two halves and what each carries.
6. `simulation/dog.py` — the machine, its drivers and its instructions.

`docs/measurements.md` holds the readings; the design record is
`openspec/changes/simulate-the-dog/`.

### What the model found in the design

Simulating a design is the first time anyone asks it every question at
once, and `dog02_9g` answers some of them badly. None of this is fixed
here — the layer models the CAD as it is:

- **The back-left leg is a stale copy.** Its links span 39.9239 mm where
  the other three span 40.0000, its knee bores are 1.40 mm where theirs
  are 1.60 — an M3 pin that fits any other leg will not enter this one —
  its short link carries a duplicate bore 0.10 mm off the real one, and
  both its links sit *inside* the bracket they hang on, sharing 17.3 and
  9.3 mm³ with it. That interference is what limits the machine: the
  other three legs swing 60° freely, this one fouls the chassis at 18°.
- **No fasteners are drawn anywhere.** Every joint is a bore with nothing
  in it, so the CAD has no load path at all: run under gravity, nothing
  above the feet is supported by anything. The hardware is real and the
  builder buys it, but the model cannot prove the machine stands until
  it is drawn.
- **Nothing has running clearance.** The two chassis plates that slide on
  each other, the cap that retains them, and four links on their pivots
  are all drawn touching at exactly 0.000000 mm. A printed machine needs
  a gap at each. The four legs are not even alike here: two touch their
  brackets, one has a gap, one interpenetrates.
- **Two panels of the electronics tower are non-manifold** at every
  tessellation, so their volume changes with precision — an open shell,
  not a solid.
- **The export's parts are not printed pieces.** 20 products hold 51
  solids, three of them share the name `COMPOUND`, four stray fragments
  of 0.1–1.5 mm³ sit on pivot bosses, and two of the four toe blocks are
  filed under a chassis product rather than under the leg they sit on.
- **The sketch's own comments contradict each other** about which servo
  drives which leg: `setup()` and the offset block disagree, and the walk
  sequences disagree with both. What is unambiguous — and what the CAD
  confirms — is that `servo1`/`servo2` drive one diagonal pair and
  `servo3`/`servo4` the other, one pair per chassis half.

Only `dog02_9g` is modelled. `dog02_large` exports each whole leg as one
product of eight solids, so its hip cannot be articulated without cutting
the geometry, which this layer does not do.
