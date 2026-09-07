"""The probe the layout was measured with.

Everything in ``simulation/layout.py`` came out of this file: the pivot
bores, the joint arcs, the floor.  It reads the upstream export directly,
so a contract can check the model against the *design* rather than
against the constants the model was built from.

Nothing here builds a node or writes a file.
"""

import numpy as np
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.gp import gp_Trsf
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS

from solid_node.node.adapters.step import cached_document

from .split_step import SOURCE_PATH, _world_matrices

#: The pivot bores of every leg link and lower leg, except the back-left
#: leg's, are this radius.  The back-left links are drilled 1.40 at the
#: knee: see `layout.KNEE_BORE_RADII`.
PIVOT_BORE_RADIUS = 1.60

#: Both radii any leg pivot is drilled to.
PIVOT_BORE_RADII = (1.60, 1.40)


def _products():
    document = cached_document(SOURCE_PATH)
    return document, [document.products[e] for e in document.order]


def placed_shape(product_name, occurrence=0):
    """One product's shape, carried into the export's assembled frame."""
    document, products = _products()
    matrices = _world_matrices()
    seen = 0
    for index, product in enumerate(products):
        if product.name != product_name or product.kind != 'part':
            continue
        if seen == occurrence:
            return _transform(document.shape_tool.GetShape_s(product.label),
                              matrices[index])
        seen += 1
    raise KeyError(f'no part product named {product_name!r}')


def _transform(shape, matrix):
    transform = gp_Trsf()
    transform.SetValues(*[matrix[row][column]
                          for row in range(3) for column in range(4)])
    return BRepBuilderAPI_Transform(shape, transform, True).Shape()


def pivot_bores(product_name, radius=PIVOT_BORE_RADII, tolerance=1e-4):
    """The distinct ``(y, z)`` centres of one part's X-axis pivot bores.

    Every joint in this machine turns about an axis parallel to +X, so a
    pivot is fully described by where it sits in the YZ plane.  Returned
    highest first, which is the order a leg's pivots run from the chassis
    down to the foot.
    """
    shape = placed_shape(product_name)
    centres = set()
    explorer = TopExp_Explorer(shape, TopAbs_FACE)
    while explorer.More():
        surface = BRepAdaptor_Surface(TopoDS.Face_s(explorer.Current()))
        if surface.GetType() == GeomAbs_Cylinder:
            cylinder = surface.Cylinder()
            axis = cylinder.Axis()
            direction = axis.Direction()
            wanted = (radius,) if isinstance(radius, float) else radius
            if (abs(abs(direction.X()) - 1.0) < 1e-6
                    and any(abs(cylinder.Radius() - r) < tolerance
                            for r in wanted)):
                location = axis.Location()
                centres.add((round(location.Y(), 4), round(location.Z(), 4)))
        explorer.Next()
    return sorted(centres, key=lambda c: -c[1])


def span(bores):
    """``(dy, dz)`` from the first bore to the last."""
    (first_y, first_z), (last_y, last_z) = bores[0], bores[-1]
    return last_y - first_y, last_z - first_z


def length(vector):
    return float(np.hypot(*vector))
