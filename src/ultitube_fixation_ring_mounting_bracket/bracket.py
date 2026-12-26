import math

import cadquery as cq


class MeasuredOnAquaComputerBracket:
    SHEET_THICKNESS = 1.5
    WIDTH = 13.0
    RADIATOR_HOLE_DIAMETER = 4.0
    RADIATOR_HOLE_EDGE_TO_END = 5.5
    RING_HOLE_DIAMETER = 3.0


class EstimatedFromAquaComputerProductPhoto:
    RADIATOR_HOLE_TO_BEND = 5.0
    END_CHAMFER_ALONG_LENGTH = 5.5
    END_CHAMFER_ACROSS_WIDTH = 2.5


class FanMountingHoleSpacing:
    SIZE_140 = 124.5


class JlccncBendingOuterRadius:
    THICKNESS_1_5 = 2.75


SHEET_THICKNESS = MeasuredOnAquaComputerBracket.SHEET_THICKNESS
WIDTH = MeasuredOnAquaComputerBracket.WIDTH
OUTER_BEND_RADIUS = JlccncBendingOuterRadius.THICKNESS_1_5
BEND_INNER_RADIUS = OUTER_BEND_RADIUS - SHEET_THICKNESS

OVERALL_HEIGHT = 29.0
BEND_ANGLE = math.radians(55.0)
RING_HOLE_OFFSET_X = -25.0
RING_HOLE_OFFSET_Y = 37.0
BEND_TO_LEG_CORNER = 1.5
LEG_CORNER_RADIUS = 1.5

RADIATOR_HOLE_PITCH = FanMountingHoleSpacing.SIZE_140
RADIATOR_HOLE_DIAMETER = MeasuredOnAquaComputerBracket.RADIATOR_HOLE_DIAMETER
RING_HOLE_DIAMETER = MeasuredOnAquaComputerBracket.RING_HOLE_DIAMETER
BRIDGE_RISE = OVERALL_HEIGHT - SHEET_THICKNESS

END_CHAMFER_ALONG_LENGTH = (
    EstimatedFromAquaComputerProductPhoto.END_CHAMFER_ALONG_LENGTH
)
END_CHAMFER_ACROSS_WIDTH = (
    EstimatedFromAquaComputerProductPhoto.END_CHAMFER_ACROSS_WIDTH
)

HOLE_TO_END = (
    RADIATOR_HOLE_DIAMETER / 2 + MeasuredOnAquaComputerBracket.RADIATOR_HOLE_EDGE_TO_END
)
RADIATOR_HOLE_X = RADIATOR_HOLE_PITCH / 2
HALF_LENGTH = RADIATOR_HOLE_X + HOLE_TO_END
TAB_BEND_X = (
    RADIATOR_HOLE_X - EstimatedFromAquaComputerProductPhoto.RADIATOR_HOLE_TO_BEND
)
BRIDGE_BEND_X = TAB_BEND_X - BRIDGE_RISE / math.tan(BEND_ANGLE)
BEND_TOP_SHIFT = SHEET_THICKNESS * math.tan(BEND_ANGLE / 2)
OUTER_BEND_REACH_ALONG_LEG_X = (
    OUTER_BEND_RADIUS * math.tan(BEND_ANGLE / 2) * math.cos(BEND_ANGLE)
)
LEG_SKEW_LOW_X = TAB_BEND_X - OUTER_BEND_REACH_ALONG_LEG_X - BEND_TO_LEG_CORNER
LEG_SKEW_HIGH_X = (
    BRIDGE_BEND_X + BEND_TOP_SHIFT + OUTER_BEND_REACH_ALONG_LEG_X + BEND_TO_LEG_CORNER
)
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


def vertex_at(wire: cq.Wire, point: cq.Vector) -> cq.Vertex:
    return min(wire.Vertices(), key=lambda v: (v.Center() - point).Length)


def mirrored(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    return [(-x, z) for x, z in reversed(points)]


def side_profile() -> cq.Wire:
    t = SHEET_THICKNESS
    end_x = HALF_LENGTH + TRIM_ALLOWANCE
    tab_bend_underside = (TAB_BEND_X, 0.0)
    bridge_bend_underside = (BRIDGE_BEND_X, BRIDGE_RISE)
    tab_bend_top = (TAB_BEND_X + BEND_TOP_SHIFT, t)
    bridge_bend_top = (BRIDGE_BEND_X + BEND_TOP_SHIFT, BRIDGE_RISE + t)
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
                corner = cq.Vector(x_sign * x, 0, z)
                wire = wire.fillet2D(radius, [vertex_at(wire, corner)])
    return wire


def bent_strip() -> cq.Workplane:
    face = cq.Face.makeFromWires(side_profile())
    low_y = -WIDTH / 2 - TRIM_ALLOWANCE
    high_y = RING_HOLE_OFFSET_Y + WIDTH / 2 + TRIM_ALLOWANCE
    strip = cq.Solid.extrudeLinear(face, cq.Vector(0, high_y - low_y, 0)).translate(
        cq.Vector(0, low_y, 0)
    )
    return cq.Workplane("XY").newObject([strip])


def chamfered_end(end: float) -> list[tuple[float, float]]:
    half_width = WIDTH / 2
    return [
        (end - END_CHAMFER_ALONG_LENGTH, half_width),
        (end, half_width - END_CHAMFER_ACROSS_WIDTH),
        (end, -(half_width - END_CHAMFER_ACROSS_WIDTH)),
        (end - END_CHAMFER_ALONG_LENGTH, -half_width),
    ]


def plan_outline() -> cq.Workplane:
    half_width = WIDTH / 2
    leg_corners = [
        (LEG_SKEW_HIGH_X, RING_HOLE_OFFSET_Y + half_width),
        (LEG_SKEW_LOW_X, half_width),
        (LEG_SKEW_LOW_X, -half_width),
        (LEG_SKEW_HIGH_X, RING_HOLE_OFFSET_Y - half_width),
    ]
    plus_x_half = leg_corners[:2] + chamfered_end(HALF_LENGTH) + leg_corners[2:]
    outline = plus_x_half + [(-x, y) for x, y in reversed(plus_x_half)]
    wire = cq.Wire.makePolygon([cq.Vector(x, y, 0) for x, y in outline], close=True)
    for x, y in leg_corners:
        for x_sign in (1, -1):
            corner = cq.Vector(x_sign * x, y, 0)
            wire = wire.fillet2D(LEG_CORNER_RADIUS, [vertex_at(wire, corner)])
    height = BRIDGE_RISE + SHEET_THICKNESS + 2 * TRIM_ALLOWANCE
    plan = cq.Solid.extrudeLinear(
        cq.Face.makeFromWires(wire), cq.Vector(0, 0, height)
    ).translate(cq.Vector(0, 0, -TRIM_ALLOWANCE))
    return cq.Workplane("XY").newObject([plan])


def ultitube_fixation_ring_mounting_bracket() -> cq.Shape:
    """Bracket that carries an ULTITUBE fixation ring beside a row of 140 mm fan mounting holes.

    The two tabs carry clearance holes on the 140 mm fan mounting hole spacing, and the bridge, which runs parallel to the row of radiator holes on its +Y side, carries the hole for the screw of the fixation ring.
    The legs between the tabs and the bridge are skewed in their own planes, so that all four bend lines are parallel to the Y axis.
    The underside of the tabs is z = 0, and the radiator holes are on the X axis at equal distances from the origin.
    """
    body = bent_strip().intersect(plan_outline())
    for x in (-RADIATOR_HOLE_X, RADIATOR_HOLE_X):
        body = body.cut(z_hole(RADIATOR_HOLE_DIAMETER, x, 0, 0, SHEET_THICKNESS))
    body = body.cut(
        z_hole(
            RING_HOLE_DIAMETER,
            RING_HOLE_OFFSET_X,
            RING_HOLE_OFFSET_Y,
            BRIDGE_RISE,
            BRIDGE_RISE + SHEET_THICKNESS,
        )
    )
    return body.findSolid()
