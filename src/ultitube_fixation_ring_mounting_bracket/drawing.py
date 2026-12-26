from collections.abc import Callable
from pathlib import Path

import cadquery as cq
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from .bracket import (
    BRIDGE_RISE,
    RADIATOR_HOLE_DIAMETER,
    RADIATOR_HOLE_PITCH,
    RADIATOR_HOLE_X,
    RING_HOLE_DIAMETER,
    SHEET_THICKNESS,
    TAB_BEND_X,
)

A4_LANDSCAPE_INCHES = (11.69, 8.27)
EDGE_SAMPLES = 48
VIEW_MARGIN = 20.0
SIDE_VIEW_DROP = 50.0
CALLOUT_OFFSET = 14.0
DIMENSION_OFFSET = 22.0
RISE_DIMENSION_X = 20.0

Projection = Callable[[cq.Vector], tuple[float, float]]


def top_view(point: cq.Vector) -> tuple[float, float]:
    return (point.x, point.y)


def side_view(point: cq.Vector) -> tuple[float, float]:
    return (point.x, point.z - SIDE_VIEW_DROP)


def draw_view(axes: Axes, shape: cq.Shape, projection: Projection) -> None:
    parameters = np.linspace(0, 1, EDGE_SAMPLES)
    for edge in shape.Edges():
        points = [projection(p) for p in edge.positions(parameters)]
        axes.plot(
            [h for h, _ in points], [v for _, v in points], color="black", linewidth=0.4
        )


def call_out_hole(axes: Axes, label: str, x: float) -> None:
    axes.annotate(
        label,
        xy=(x, 0),
        xytext=(x + CALLOUT_OFFSET, -CALLOUT_OFFSET),
        ha="center",
        va="center",
        fontsize=8,
        arrowprops={"arrowstyle": "->", "linewidth": 0.6},
    )


def dimension(
    axes: Axes, start: tuple[float, float], end: tuple[float, float], text: str
) -> None:
    axes.annotate(
        "", xy=end, xytext=start, arrowprops={"arrowstyle": "<->", "linewidth": 0.6}
    )
    horizontal = start[1] == end[1]
    axes.text(
        (start[0] + end[0]) / 2,
        (start[1] + end[1]) / 2,
        text,
        ha="center",
        va="bottom" if horizontal else "center",
        rotation=0 if horizontal else 90,
        fontsize=8,
        backgroundcolor="white",
    )


def dimension_radiator_hole_pitch(axes: Axes) -> None:
    y = DIMENSION_OFFSET
    for hole_x in (-RADIATOR_HOLE_X, RADIATOR_HOLE_X):
        axes.plot([hole_x, hole_x], [0, y], color="black", linewidth=0.3)
    dimension(
        axes, (-RADIATOR_HOLE_X, y), (RADIATOR_HOLE_X, y), f"{RADIATOR_HOLE_PITCH:g}"
    )


def dimension_bridge_rise(axes: Axes) -> None:
    tab_underside = side_view(cq.Vector(RISE_DIMENSION_X, 0, 0))
    bridge_underside = side_view(cq.Vector(RISE_DIMENSION_X, 0, BRIDGE_RISE))
    axes.plot(
        [-TAB_BEND_X, TAB_BEND_X],
        [tab_underside[1], tab_underside[1]],
        color="black",
        linewidth=0.3,
    )
    dimension(axes, tab_underside, bridge_underside, f"{BRIDGE_RISE:g}")


def render_drawing(shape: cq.Shape, title: str, path: Path) -> None:
    """Write a PDF drawing of `shape` seen from +Z and from -Y that specifies the hole diameters, the radiator hole pitch, the rise of the bridge and the sheet thickness."""
    bb = shape.BoundingBox()
    figure = Figure(figsize=A4_LANDSCAPE_INCHES)
    axes = figure.add_subplot()
    draw_view(axes, shape, top_view)
    draw_view(axes, shape, side_view)
    call_out_hole(axes, f"2x Ø{RADIATOR_HOLE_DIAMETER:g} THRU", RADIATOR_HOLE_X)
    call_out_hole(axes, f"Ø{RING_HOLE_DIAMETER:g} THRU", 0)
    dimension_radiator_hole_pitch(axes)
    dimension_bridge_rise(axes)
    axes.set_xlim(bb.xmin - VIEW_MARGIN, bb.xmax + VIEW_MARGIN)
    axes.set_ylim(
        bb.zmin - SIDE_VIEW_DROP - VIEW_MARGIN, DIMENSION_OFFSET + VIEW_MARGIN
    )
    axes.set_aspect("equal")
    axes.set_axis_off()
    figure.suptitle(title)
    figure.text(
        0.5,
        0.04,
        f"Dimensions in mm. Sheet thickness {SHEET_THICKNESS:g}.",
        ha="center",
        fontsize=9,
    )
    figure.savefig(path)
