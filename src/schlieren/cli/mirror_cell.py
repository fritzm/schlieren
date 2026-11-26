"""Show or render the mirror cell model, or write the base-plate and mirror-plate layouts."""

import argparse
from pathlib import Path

from schlieren.cli._common import (
    add_figure_option,
    add_show_option,
    render,
    show,
    with_suffix_name,
    write_text,
)
from schlieren.parts.mirror_cell import (
    MirrorCellParameters,
    adjuster_section,
    build_mirror_cell_assembly,
    mass_properties,
)
from schlieren.parts.mirror_cell_drawing import (
    base_plate_drawing_svg,
    mirror_plate_drawing_svg,
    stationary_plate_drawing_svg,
)
from schlieren.standards import INCH

DEFAULT_FIGURE = Path("docs/design/figures/mirror-cell.png")
DEFAULT_DRAWING = Path("docs/design/figures/mirror-cell-base-plate.svg")
MIRROR_PLATE_DRAWING_NAME = "mirror-cell-mirror-plate.svg"  # Beside the base-plate drawing.
STATIONARY_PLATE_DRAWING_NAME = "mirror-cell-stationary-plate.svg"  # Likewise.
FIGURE_VIEW_DIRECTION = (-0.8, -1.0, 0.6)  # From the front (mirror side), left and above.
ADJUSTER_VIEW_DIRECTION = (-1.0, 0.45, 0.35)  # From the cut face, behind and above: the adjuster stack.
ADJUSTER_STATION = "top"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    add_show_option(parser)
    add_figure_option(
        parser,
        DEFAULT_FIGURE,
        "the front view, plus the adjuster section with an -adjuster suffix",
    )
    parser.add_argument(
        "--drawing",
        type=Path,
        nargs="?",
        const=DEFAULT_DRAWING,
        help=f"Write the base-plate drilling layout (default path: {DEFAULT_DRAWING}) and the mirror-plate "
        "and stationary-plate layouts beside it",
    )
    args = parser.parse_args()
    p = MirrorCellParameters()
    if args.drawing:
        write_text(args.drawing, base_plate_drawing_svg(p))
        write_text(
            args.drawing.with_name(MIRROR_PLATE_DRAWING_NAME),
            mirror_plate_drawing_svg(p),
        )
        write_text(
            args.drawing.with_name(STATIONARY_PLATE_DRAWING_NAME),
            stationary_plate_drawing_svg(p),
        )
    cell = build_mirror_cell_assembly(p)
    props = mass_properties(cell, p)
    print(f"Estimated mass: {props.mass:.0f} g")
    print(
        "Center of gravity relative to the quick-release plate center: "
        f"{props.forward_offset / INCH:+.2f} in forward, {props.lateral_offset / INCH:+.2f} in right"
    )
    print(
        f"Tip torque about the quick-release plate center: {props.tip_torque:+.2f} N·m (nose-down positive)"
    )
    if args.figure:
        render(cell, args.figure, FIGURE_VIEW_DIRECTION)
        render(
            adjuster_section(cell, p, ADJUSTER_STATION),
            with_suffix_name(args.figure, "-adjuster"),
            ADJUSTER_VIEW_DIRECTION,
        )
    if args.show:
        show(cell)


if __name__ == "__main__":
    main()
