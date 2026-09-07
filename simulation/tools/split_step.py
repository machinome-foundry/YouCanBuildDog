"""Derive one single-product STEP file per solid from the upstream export.

The upstream ``CAD/dog02_9g.stp`` cannot be loaded part-by-part as it
stands, for two independent reasons:

* An upstream *product* is a bag of loose solids rather than one printed
  piece.  ``Uleg01 (1)`` is two identical plates 6 mm apart, ``Lleg`` is
  two cheeks plus a foot pad plus two blocks, ``battery v1`` is a cell
  inside its holder.  Loading a product as one node puts several printed
  pieces behind one artifact, which the framework's connectivity and
  interference contracts are not defined on.

* Three distinct products are all named ``COMPOUND`` -- the two chassis
  halves and the electronics tower -- and ``StepNode.part`` selects by
  name only, so those three cannot be named at all.

This module writes one STEP file per solid into ``simulation/parts/``,
each holding exactly one candidate product, so every node needs no
``part`` and every node is one printed piece.  The original is opened
read-only and is never rewritten.

Each solid is written **in the export's own assembled frame**: the
occurrence's world placement is composed onto it once, here, rather than
restated as a rest placement in every assembly.  A part file therefore
opens exactly where the export puts it on the machine, and an assembly's
``render()`` has nothing to place.

The output directory is ignored by Git: it is a build product of a file
the repository already carries.
"""

import os

import numpy as np
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.gp import gp_Trsf
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool

from solid_node.node.adapters.step import StepAssembly, cached_document

#: The upstream export this layer models, relative to the project root.
SOURCE = os.path.join('CAD', 'dog02_9g.stp')

_HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(_HERE)
PARTS_DIR = os.path.join(_HERE, 'parts')
SOURCE_PATH = os.path.join(PROJECT_ROOT, SOURCE)


def _world_matrices():
    """The world placement of every part product, by document index.

    Occurrences and products are both walked in document order, so a
    product is matched to the first occurrence of its name not yet taken
    -- which is what distinguishes the three products named ``COMPOUND``.
    """
    assembly = StepAssembly(SOURCE_PATH)
    document = cached_document(SOURCE_PATH)
    products = [document.products[entry] for entry in document.order]
    taken = set()
    matrices = {}
    for occurrence in assembly.occurrences:
        candidates = [index for index, product in enumerate(products)
                      if product.name == occurrence.product_name
                      and product.kind == 'part'
                      and index not in taken]
        if not candidates:
            continue
        taken.add(candidates[0])
        matrices[candidates[0]] = np.array(occurrence.world_matrix)
    return matrices


def _placed(shape, matrix):
    """``shape`` carried through the 4x4 ``matrix``."""
    transform = gp_Trsf()
    transform.SetValues(*[matrix[row][column]
                          for row in range(3) for column in range(4)])
    return BRepBuilderAPI_Transform(shape, transform, True).Shape()


def slug(name):
    """The file-name stem for an upstream product name."""
    return ''.join(c if c.isalnum() else '_' for c in name).strip('_')


def solid_names():
    """``[(stem, product_name, solid_index), ...]`` for every solid of the
    source, in document order.

    The stem disambiguates the three products named ``COMPOUND`` by
    appending the occurrence order they are read in, which is stable for a
    given file.
    """
    document = cached_document(SOURCE_PATH)
    seen = {}
    names = []
    for entry in document.order:
        product = document.products[entry]
        if product.kind != 'part':
            continue
        repeat = seen.get(product.name, 0)
        seen[product.name] = repeat + 1
        stem = slug(product.name)
        if repeat:
            stem = f'{stem}__{repeat}'
        shape = document.shape_tool.GetShape_s(product.label)
        explorer = TopExp_Explorer(shape, TopAbs_SOLID)
        index = 0
        while explorer.More():
            names.append((f'{stem}_s{index}', product.name, index))
            index += 1
            explorer.Next()
    return names


def _write_solid(solid, label_name, path):
    document = TDocStd_Document(TCollection_ExtendedString('XmlOcaf'))
    shape_tool = XCAFDoc_DocumentTool.ShapeTool_s(document.Main())
    label = shape_tool.AddShape(solid, False)
    TDataStd_Name.Set_s(label, TCollection_ExtendedString(label_name))
    writer = STEPCAFControl_Writer()
    writer.Transfer(document)
    if writer.Write(path) != IFSelect_RetDone:
        raise RuntimeError(f'could not write {path}')


def ensure_parts(force=False):
    """Split the source into ``simulation/parts/`` if it is not current.

    Returns the list of stems written.  Idempotent: a file newer than the
    source is left alone unless ``force``.
    """
    os.makedirs(PARTS_DIR, exist_ok=True)
    source_mtime = os.path.getmtime(SOURCE_PATH)
    wanted = solid_names()
    stale = []
    for stem, _product, _index in wanted:
        path = os.path.join(PARTS_DIR, stem + '.step')
        if force or not os.path.exists(path) \
                or os.path.getmtime(path) < source_mtime:
            stale.append(stem)
    if not stale:
        return []

    document = cached_document(SOURCE_PATH)
    matrices = _world_matrices()
    written = []
    seen = {}
    for index, entry in enumerate(document.order):
        product = document.products[entry]
        if product.kind != 'part':
            continue
        world = matrices[index]
        repeat = seen.get(product.name, 0)
        seen[product.name] = repeat + 1
        stem = slug(product.name)
        label_name = product.name
        if repeat:
            stem = f'{stem}__{repeat}'
            label_name = f'{product.name}#{repeat}'
        explorer = TopExp_Explorer(
            document.shape_tool.GetShape_s(product.label), TopAbs_SOLID)
        ordinal = 0
        while explorer.More():
            name = f'{stem}_s{ordinal}'
            if name in stale:
                _write_solid(_placed(TopoDS.Solid_s(explorer.Current()), world),
                             f'{label_name} s{ordinal}',
                             os.path.join(PARTS_DIR, name + '.step'))
                written.append(name)
            ordinal += 1
            explorer.Next()
    return written


def part_file(stem):
    """The path of one derived part, ensuring the directory is current."""
    ensure_parts()
    return os.path.join(PARTS_DIR, stem + '.step')


if __name__ == '__main__':
    import sys
    written = ensure_parts(force='--force' in sys.argv)
    print(f'{len(solid_names())} solids; {len(written)} written to {PARTS_DIR}')
    for stem in written:
        print('  ', stem)
