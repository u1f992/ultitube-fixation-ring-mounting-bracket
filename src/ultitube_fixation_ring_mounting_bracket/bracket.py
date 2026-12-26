import math

import cadquery as cq


class MeasuredOnPurchasedBracket:
    SHEET_THICKNESS = 1.5
    WIDTH = 13.0
    OVERALL_HEIGHT = 11.0
    RADIATOR_HOLE_DIAMETER = 4.0
    RADIATOR_HOLE_EDGE_TO_END = 5.5
    RING_HOLE_DIAMETER = 3.0


class EstimatedFromProductPhoto:
    RADIATOR_HOLE_TO_BEND = 5.0
    BEND_ANGLE_DEGREES = 45.0
    END_CHAMFER_ALONG_LENGTH = 5.5
    END_CHAMFER_ACROSS_WIDTH = 2.5


class FanMountingHoleSpacing:
    SIZE_140 = 124.5


class JlccncBendingOuterRadius:
    THICKNESS_1_5 = 2.75


SHEET_THICKNESS = MeasuredOnPurchasedBracket.SHEET_THICKNESS
WIDTH = MeasuredOnPurchasedBracket.WIDTH
OUTER_BEND_RADIUS = JlccncBendingOuterRadius.THICKNESS_1_5
BEND_INNER_RADIUS = OUTER_BEND_RADIUS - SHEET_THICKNESS
BEND_ANGLE = math.radians(EstimatedFromProductPhoto.BEND_ANGLE_DEGREES)

RADIATOR_HOLE_PITCH = FanMountingHoleSpacing.SIZE_140
RADIATOR_HOLE_DIAMETER = MeasuredOnPurchasedBracket.RADIATOR_HOLE_DIAMETER
RING_HOLE_DIAMETER = MeasuredOnPurchasedBracket.RING_HOLE_DIAMETER
BRIDGE_RISE = MeasuredOnPurchasedBracket.OVERALL_HEIGHT - SHEET_THICKNESS

END_CHAMFER_ALONG_LENGTH = EstimatedFromProductPhoto.END_CHAMFER_ALONG_LENGTH
END_CHAMFER_ACROSS_WIDTH = EstimatedFromProductPhoto.END_CHAMFER_ACROSS_WIDTH

RADIATOR_HOLE_X = RADIATOR_HOLE_PITCH / 2
HALF_LENGTH = (
    RADIATOR_HOLE_X
    + RADIATOR_HOLE_DIAMETER / 2
    + MeasuredOnPurchasedBracket.RADIATOR_HOLE_EDGE_TO_END
)
TAB_BEND_X = RADIATOR_HOLE_X - EstimatedFromProductPhoto.RADIATOR_HOLE_TO_BEND
BRIDGE_BEND_X = TAB_BEND_X - BRIDGE_RISE / math.tan(BEND_ANGLE)
TRIM_ALLOWANCE = 1.0


def z_hole(
    diameter: float, x: float, y: float, z_low: float, z_high: float
) -> cq.Workplane:
    return (
        cq.Workplane("XY")
        .circle(diameter / 2)
        .extrude(z_high - z_low + 2)
        .translate((x, y, z_low - 1))
    )


def vertex_at(wire: cq.Wire, x: float, z: float) -> cq.Vertex:
    return min(wire.Vertices(), key=lambda v: math.hypot(v.X - x, v.Z - z))


def mirrored(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(-x, z) for x, z in reversed(points)]


def side_profile() -> cq.Wire:
    t = SHEET_THICKNESS
    end_x = HALF_LENGTH + TRIM_ALLOWANCE
    top_shift = t * math.tan(BEND_ANGLE / 2)
    tab_bend_underside = (TAB_BEND_X, 0.0)
    bridge_bend_underside = (BRIDGE_BEND_X, BRIDGE_RISE)
    tab_bend_top = (TAB_BEND_X + top_shift, t)
    bridge_bend_top = (BRIDGE_BEND_X + top_shift, BRIDGE_RISE + t)
    underside = [bridge_bend_underside, tab_bend_underside, (end_x, 0.0)]
    top = [(end_x, t), tab_bend_top, bridge_bend_top]
    outline = mirrored(underside) + underside + top + mirrored(top)
    wire = cq.Wire.makePolygon([cq.Vector(x, 0, z) for x, z in outline], close=True)
    for radius, corners in (
        (OUTER_BEND_RADIUS, (tab_bend_underside, bridge_bend_top)),
        (BEND_INNER_RADIUS, (tab_bend_top, bridge_bend_underside)),
    ):
        for x, z in corners:
            for x_sign in (1, -1):
                wire = wire.fillet2D(radius, [vertex_at(wire, x_sign * x, z)])
    return wire


def bent_strip() -> cq.Workplane:
    face = cq.Face.makeFromWires(side_profile())
    half_width = WIDTH / 2 + TRIM_ALLOWANCE
    strip = cq.Solid.extrudeLinear(face, cq.Vector(0, 2 * half_width, 0)).translate(
        cq.Vector(0, -half_width, 0)
    )
    return cq.Workplane("XY").newObject([strip])


def plan_outline() -> cq.Workplane:
    half_width = WIDTH / 2
    corner = [
        (HALF_LENGTH - END_CHAMFER_ALONG_LENGTH, half_width),
        (HALF_LENGTH, half_width - END_CHAMFER_ACROSS_WIDTH),
    ]
    end = corner + [(x, -y) for x, y in reversed(corner)]
    outline = end + [(-x, -y) for x, y in end]
    return (
        cq.Workplane("XY")
        .polyline(outline)
        .close()
        .extrude(BRIDGE_RISE + SHEET_THICKNESS + 2 * TRIM_ALLOWANCE)
        .translate((0, 0, -TRIM_ALLOWANCE))
    )


def ultitube_fixation_ring_mounting_bracket() -> cq.Shape:
    """Bracket that carries an ULTITUBE fixation ring across a 140 mm fan mounting position.

    The two tabs carry clearance holes on the 140 mm fan mounting hole spacing, and the bridge between them carries the hole for the screw of the fixation ring.
    The underside of the tabs is z = 0 and the ring hole is on the Z axis.
    X is the long side of the bracket.
    """
    body = bent_strip().intersect(plan_outline())
    for x in (-RADIATOR_HOLE_X, RADIATOR_HOLE_X):
        body = body.cut(z_hole(RADIATOR_HOLE_DIAMETER, x, 0, 0, SHEET_THICKNESS))
    body = body.cut(
        z_hole(RING_HOLE_DIAMETER, 0, 0, BRIDGE_RISE, BRIDGE_RISE + SHEET_THICKNESS)
    )
    return body.findSolid()
