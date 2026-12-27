import math

import cadquery as cq


class MeasuredOnAquaComputerBracket:
    SHEET_THICKNESS = 1.5
    WIDTH = 13.0
    RADIATOR_HOLE_DIAMETER = 4.0
    RADIATOR_HOLE_EDGE_TO_END = 5.5
    RING_HOLE_DIAMETER = 3.0


class EstimatedFromAquaComputerProductPhoto:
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
RADIATOR_HOLE_EDGE_TO_BEND = 2.0
BEND_TO_LEG_CORNER = 1.5
LEG_CORNER_RADIUS = 1.5

RADIATOR_HOLE_PITCH = FanMountingHoleSpacing.SIZE_140
HOLE_ALLOWANCE = 0.5
RADIATOR_HOLE_DIAMETER = (
    MeasuredOnAquaComputerBracket.RADIATOR_HOLE_DIAMETER + HOLE_ALLOWANCE
)
RING_HOLE_DIAMETER = MeasuredOnAquaComputerBracket.RING_HOLE_DIAMETER + HOLE_ALLOWANCE
BRIDGE_RISE = OVERALL_HEIGHT - SHEET_THICKNESS

END_CHAMFER_ALONG_LENGTH = (
    EstimatedFromAquaComputerProductPhoto.END_CHAMFER_ALONG_LENGTH
)
END_CHAMFER_ACROSS_WIDTH = (
    EstimatedFromAquaComputerProductPhoto.END_CHAMFER_ACROSS_WIDTH
)

HOLE_TO_END = (
    MeasuredOnAquaComputerBracket.RADIATOR_HOLE_DIAMETER / 2
    + MeasuredOnAquaComputerBracket.RADIATOR_HOLE_EDGE_TO_END
)
RADIATOR_HOLE_X = RADIATOR_HOLE_PITCH / 2
HALF_LENGTH = RADIATOR_HOLE_X + HOLE_TO_END

OUTER_BEND_TANGENT = OUTER_BEND_RADIUS * math.tan(BEND_ANGLE / 2)
INNER_BEND_TANGENT = BEND_INNER_RADIUS * math.tan(BEND_ANGLE / 2)
TAB_FLAT_START_X = (
    RADIATOR_HOLE_X - RADIATOR_HOLE_DIAMETER / 2 - RADIATOR_HOLE_EDGE_TO_BEND
)
TAB_BEND_X = TAB_FLAT_START_X - OUTER_BEND_TANGENT
BRIDGE_BEND_X = TAB_BEND_X - BRIDGE_RISE / math.tan(BEND_ANGLE)
BRIDGE_FLAT_END_X = BRIDGE_BEND_X - INNER_BEND_TANGENT
LEG_FLAT_LENGTH = (
    BRIDGE_RISE / math.sin(BEND_ANGLE) - OUTER_BEND_TANGENT - INNER_BEND_TANGENT
)

Y_AXIS = cq.Vector(0, 1, 0)
UP = cq.Vector(0, 0, 1)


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


def flat(
    outline: list[cq.Vector], rounded_corners: list[cq.Vector], normal: cq.Vector
) -> cq.Solid:
    wire = cq.Wire.makePolygon(outline, close=True)
    for corner in rounded_corners:
        wire = wire.fillet2D(LEG_CORNER_RADIUS, [vertex_at(wire, corner)])
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(wire), normal * SHEET_THICKNESS)


def bend(flat_end_x: float, underside_z: float, y: float, axis_z: float) -> cq.Solid:
    half_width = WIDTH / 2
    cross_section = cq.Wire.makePolygon(
        [
            cq.Vector(flat_end_x, y - half_width, underside_z),
            cq.Vector(flat_end_x, y + half_width, underside_z),
            cq.Vector(flat_end_x, y + half_width, underside_z + SHEET_THICKNESS),
            cq.Vector(flat_end_x, y - half_width, underside_z + SHEET_THICKNESS),
        ],
        close=True,
    )
    axis_start = cq.Vector(flat_end_x, 0, axis_z)
    return cq.Solid.revolve(
        cross_section, [], math.degrees(BEND_ANGLE), axis_start, axis_start + Y_AXIS
    )


def chamfered_end(end: float) -> list[tuple[float, float]]:
    half_width = WIDTH / 2
    return [
        (end - END_CHAMFER_ALONG_LENGTH, half_width),
        (end, half_width - END_CHAMFER_ACROSS_WIDTH),
        (end, -(half_width - END_CHAMFER_ACROSS_WIDTH)),
        (end - END_CHAMFER_ALONG_LENGTH, -half_width),
    ]


def tab() -> cq.Solid:
    half_width = WIDTH / 2
    outline = (
        [(TAB_FLAT_START_X, half_width)]
        + chamfered_end(HALF_LENGTH)
        + [(TAB_FLAT_START_X, -half_width)]
    )
    return flat([cq.Vector(x, y, 0) for x, y in outline], [], UP)


def leg() -> cq.Solid:
    half_width = WIDTH / 2
    start = cq.Vector(
        TAB_FLAT_START_X - OUTER_BEND_RADIUS * math.sin(BEND_ANGLE),
        0,
        OUTER_BEND_RADIUS * (1 - math.cos(BEND_ANGLE)),
    )
    along = cq.Vector(-math.cos(BEND_ANGLE), 0, math.sin(BEND_ANGLE))
    normal = cq.Vector(math.sin(BEND_ANGLE), 0, math.cos(BEND_ANGLE))
    skew_start = BEND_TO_LEG_CORNER
    skew_end = LEG_FLAT_LENGTH - BEND_TO_LEG_CORNER
    corners = [
        (skew_start, -half_width),
        (skew_end, RING_HOLE_OFFSET_Y - half_width),
        (skew_end, RING_HOLE_OFFSET_Y + half_width),
        (skew_start, half_width),
    ]
    outline = (
        [(0.0, -half_width)]
        + corners[:2]
        + [
            (LEG_FLAT_LENGTH, RING_HOLE_OFFSET_Y - half_width),
            (LEG_FLAT_LENGTH, RING_HOLE_OFFSET_Y + half_width),
        ]
        + corners[2:]
        + [(0.0, half_width)]
    )
    return flat(
        [start + along * distance + Y_AXIS * y for distance, y in outline],
        [start + along * distance + Y_AXIS * y for distance, y in corners],
        normal,
    )


def bridge() -> cq.Solid:
    low_y = RING_HOLE_OFFSET_Y - WIDTH / 2
    high_y = RING_HOLE_OFFSET_Y + WIDTH / 2
    outline = [
        (BRIDGE_FLAT_END_X, low_y),
        (BRIDGE_FLAT_END_X, high_y),
        (-BRIDGE_FLAT_END_X, high_y),
        (-BRIDGE_FLAT_END_X, low_y),
    ]
    return flat([cq.Vector(x, y, BRIDGE_RISE) for x, y in outline], [], UP)


def plus_x_side() -> cq.Workplane:
    tab_bend = bend(TAB_FLAT_START_X, 0.0, 0.0, OUTER_BEND_RADIUS)
    bridge_bend = bend(
        BRIDGE_FLAT_END_X,
        BRIDGE_RISE,
        RING_HOLE_OFFSET_Y,
        BRIDGE_RISE - BEND_INNER_RADIUS,
    )
    return (
        cq.Workplane("XY")
        .newObject([tab()])
        .union(tab_bend)
        .union(leg())
        .union(bridge_bend)
    )


def ultitube_fixation_ring_mounting_bracket() -> cq.Shape:
    """Bracket that carries an ULTITUBE fixation ring beside a row of 140 mm fan mounting holes.

    The two tabs carry clearance holes on the 140 mm fan mounting hole spacing, and the bridge, which runs parallel to the row of radiator holes on its +Y side, carries the hole for the screw of the fixation ring.
    The legs between the tabs and the bridge are skewed in their own planes, so that all four bend lines are parallel to the Y axis.
    Every cut edge is square to the face of the sheet, as on a part that is cut flat and then bent.
    The underside of the tabs is z = 0, and the radiator holes are on the X axis at equal distances from the origin.
    """
    side = plus_x_side()
    body = (
        cq.Workplane("XY")
        .newObject([bridge()])
        .union(side)
        .union(side.mirror("YZ"))
        .clean()
    )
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
