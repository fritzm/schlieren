"""Drilling and layout drawings of the mirror-cell plywood plates.

The base-plate drawing is described first; the mirror-plate layout follows it (see
`mirror_plate_drawing_svg`).

Drilling layout drawing of the mirror-cell base plate.

A plan view from above as an SVG (one user unit is 1 mm), cropped to the plate, for the design document. The
plate is plywood laid out and drilled in inches, so the hole positions are dimensioned in decimal inches as
ordinates in the cell frame: x from the plate centerline and y from the front edge. Holes are noted by
region (the quick-release plate screws, each bracket's bolts) rather than one by one.

The sheet is drawn with the front edge at the bottom, so +y runs up the sheet toward the rear and +x to the
right, as seen from above. The footprints of the sliding plate, the stationary plate, and the brackets are
drawn dashed as an aid to checking the layout.
"""

from decimal import ROUND_HALF_UP, Decimal
from math import cos, radians, sin
from xml.sax.saxutils import escape

from schlieren.parts.frame_drawing import (
    CENTER_MARK,
    FONT_SIZE,
    ORDINATE_GAP,
    SMALL_FONT_SIZE,
    STYLE,
    TEXT_GAP,
)
from schlieren.parts.mirror_cell import BRACKETS, STATIONS, MirrorCellParameters, mirror_plate_outline
from schlieren.standards import INCH
from schlieren.vendor_cad import MCMASTER_8681N11_WIDTH

SIDE_MARGIN = 16.0  # Beside the plate: room for the y figures.
TOP_MARGIN = ORDINATE_GAP + 4.0  # Above the plate: the centerline's end.
BOTTOM_MARGIN = ORDINATE_GAP + TEXT_GAP + 40.0  # Below the plate: the rotated x figures.
STATIONARY_SIDE_MARGIN = 42.0  # Beside the stationary plate: room for the z figures, in decimals.
LINE_PITCH = 5.5  # Between the lines of a region note.
THOUSANDTH = Decimal("0.001")  # Resolution of an inch figure.
# The standard close-fit drill for 5/16 in bolts.
BRACKET_BOLT_NOTE = "Ø0.328 in (21/64 drill)"


def inch_figure(value: float, signed: bool = False) -> str:
    """A length in millimeters as decimal inches to the thousandth, such as 1.875 (drawing practice).

    Halves round up, so 4-1/16 in shows as 4.063, not the binary float's 4.062.
    """
    inches = Decimal(repr(round(value / INCH, 9))).quantize(THOUSANDTH, ROUND_HALF_UP)
    if not inches:
        inches = abs(inches)  # No "-0.000".
    return f"{inches:+}" if signed and inches else f"{inches}"


def base_plate_holes(p: MirrorCellParameters) -> dict[str, tuple[float, float, float]]:
    """name -> (x from the centerline, y from the front edge, diameter), for every hole in the base plate."""
    holes = {}
    for (station, side), (x, y) in p.qr_screw_positions().items():
        holes[f"QR {station} {side}"] = (x, y, p.qr_clearance_hole)
    for side, sign in BRACKETS.items():
        for i, y in enumerate(p.base_hole_y(), 1):
            holes[f"bracket {side} {i}"] = (p.bracket_center_x(sign), y, p.bracket_hole_diameter)
    return holes


def base_plate_drawing_svg(p: MirrorCellParameters | None = None) -> str:
    """The dimensioned drilling layout of the base plate, in decimal inches, as SVG text."""
    p = p or MirrorCellParameters()
    p.validate()
    width, depth = p.plate_width, p.base_depth
    page_width = width + 2 * SIDE_MARGIN
    page_height = TOP_MARGIN + depth + BOTTOM_MARGIN
    left = SIDE_MARGIN  # Sheet x of the plate's left edge.
    center = left + width / 2
    top = TOP_MARGIN  # Sheet y of the plate's rear edge.
    bottom = top + depth  # Sheet y of the front edge.
    right = left + width
    holes = base_plate_holes(p)
    out: list[str] = []

    def sx(x: float) -> float:
        return center + x

    def sy(y: float) -> float:
        return bottom - y

    def line(x1: float, y1: float, x2: float, y2: float, css: str) -> None:
        out.append(f'<line class="{css}" x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}"/>')

    def text(
        x: float, y: float, content: str, anchor: str = "middle", size: float = FONT_SIZE, turn=0
    ) -> None:
        rotate = f' transform="rotate({turn} {x:.3f} {y:.3f})"' if turn else ""
        out.append(
            f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}"{rotate}>'
            f"{escape(content)}</text>"
        )

    def footprint(
        x0: float, x1: float, y0: float, y1: float, label: str, label_x: float, label_y: float
    ) -> None:
        out.append(
            f'<rect class="hidden" x="{sx(x0):.3f}" y="{sy(y1):.3f}" width="{x1 - x0:.3f}" '
            f'height="{y1 - y0:.3f}"/>'
        )
        text(sx(label_x), sy(label_y), label, size=SMALL_FONT_SIZE)

    def note(x: float, y: float, lines: list[str]) -> None:
        """A region note centered on x, its first line's baseline y from the front edge."""
        for i, content in enumerate(lines):
            text(sx(x), sy(y) + i * LINE_PITCH, content, size=SMALL_FONT_SIZE)

    def x_ordinate(x: float, from_y: float) -> None:
        """Extension line from the hole down past the front edge, with its figure."""
        line(sx(x), sy(from_y), sx(x), bottom + ORDINATE_GAP, "extension")
        text(
            sx(x) + FONT_SIZE * 0.35,
            bottom + ORDINATE_GAP + TEXT_GAP,
            inch_figure(x, signed=True),
            "end",
            turn=-90,
        )

    def y_ordinate(y: float, from_x: float) -> None:
        """Extension line from the hole out past the nearer side edge, with its figure."""
        on_left = from_x <= 0
        end = left - ORDINATE_GAP if on_left else right + ORDINATE_GAP
        line(sx(from_x), sy(y), end, sy(y), "extension")
        figure_x = end - TEXT_GAP if on_left else end + TEXT_GAP
        text(figure_x, sy(y) + FONT_SIZE * 0.35, inch_figure(y), "end" if on_left else "start")

    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_width:.1f}mm" height="{page_height:.1f}mm" '
        f'viewBox="0 0 {page_width:.1f} {page_height:.1f}">'
    )
    out.append(f"<style>{STYLE}</style>")
    out.append(f'<rect width="{page_width:.1f}" height="{page_height:.1f}" fill="#fff"/>')

    out.append(f'<rect class="outline" x="{left}" y="{top}" width="{width:.3f}" height="{depth:.3f}"/>')
    text(sx(width / 2 - 2), sy(depth - 2) + SMALL_FONT_SIZE, "rear edge", "end", SMALL_FONT_SIZE)
    text(sx(width / 2 - 2), sy(2), "front edge", "end", SMALL_FONT_SIZE)

    # Dashed footprints, as an aid to checking the layout.
    qr_half = p.qr_base_width / 2
    footprint(-qr_half, qr_half, 0.0, p.qr_plate_length, "QR plate (underside)", 0.0, p.qr_plate_length - 12)
    fixed_front, fixed_rear = p.stationary_plate_front_y, p.stationary_plate_rear_y
    footprint(
        -width / 2,
        width / 2,
        fixed_front,
        fixed_rear,
        "stationary plate",
        0.0,
        (fixed_front + fixed_rear) / 2 - SMALL_FONT_SIZE / 3,  # Centered in the footprint.
    )
    for sign in BRACKETS.values():
        x = p.bracket_center_x(sign)
        half = MCMASTER_8681N11_WIDTH / 2
        footprint(
            x - half,
            x + half,
            fixed_front - 3.0 * INCH,
            fixed_front,
            "bracket",
            x,
            fixed_front - 3.0 * INCH + 5,
        )

    line(center, top - ORDINATE_GAP, center, bottom + ORDINATE_GAP, "centerline")
    text(center + FONT_SIZE * 0.35, bottom + ORDINATE_GAP + TEXT_GAP, "0 CL", "end", turn=-90)

    for edge in (-width / 2, width / 2):
        x_ordinate(edge, 0.0)
    for edge in (0.0, depth):
        y_ordinate(edge, -width / 2)

    done_x: set[float] = set()
    for x, y, _ in holes.values():
        if round(x, 3) not in done_x:  # One extension line per column of holes.
            x_ordinate(x, min(hy for hx, hy, _ in holes.values() if round(hx, 3) == round(x, 3)))
            done_x.add(round(x, 3))
        y_ordinate(y, x)

    for name, (x, y, diameter) in holes.items():
        if name.startswith("QR"):
            out.append(
                f'<circle class="hidden" cx="{sx(x):.3f}" cy="{sy(y):.3f}" '
                f'r="{p.qr_countersink_diameter / 2:.3f}"/>'
            )
        out.append(
            f'<circle class="hole" data-hole="{escape(name)}" cx="{sx(x):.3f}" cy="{sy(y):.3f}" '
            f'r="{diameter / 2:.3f}"/>'
        )
        line(sx(x) - CENTER_MARK, sy(y), sx(x) + CENTER_MARK, sy(y), "mark")
        line(sx(x), sy(y) - CENTER_MARK, sx(x), sy(y) + CENTER_MARK, "mark")

    # Notes by region: the quick-release screws above their front pair, each bracket's bolts between its holes
    # and clear of the dimension lines.
    qr_front_y = min(y for name, (_, y, _) in holes.items() if name.startswith("QR"))
    note(
        0.0,
        qr_front_y + 4 * LINE_PITCH,
        [
            "QR plate holes",
            f"4 × Ø{p.qr_clearance_hole:g} mm thru",
            f"90° csk Ø{p.qr_countersink_diameter:g} mm",
        ],
    )
    bracket_ys = p.base_hole_y()
    bracket_note_y = (
        qr_front_y + max(bracket_ys)
    ) / 2 + LINE_PITCH / 3  # Midway between the dimension lines.
    for side, sign in BRACKETS.items():
        note(
            p.bracket_center_x(sign),
            bracket_note_y,
            [f"{side} bracket holes", f"2 × {BRACKET_BOLT_NOTE} thru"],
        )

    out.append("</svg>")
    return "\n".join(out) + "\n"


def stationary_plate_holes(p: MirrorCellParameters) -> dict[str, tuple[float, float, float]]:
    """name -> (x from the centerline, z above the plate's bottom edge, diameter), for every through hole in
    the stationary plate."""
    holes = {}
    for name in STATIONS:
        x, z = p.station_center(name)
        holes[f"{name} adjuster"] = (x, z, p.stationary_hole_diameter)
    for side, sign in BRACKETS.items():
        for i, z in enumerate(p.upright_hole_z(), 1):
            holes[f"bracket {side} {i}"] = (p.bracket_center_x(sign), z, p.bracket_hole_diameter)
    return holes


def stationary_plate_drawing_svg(p: MirrorCellParameters | None = None) -> str:
    """The dimensioned drilling layout of the stationary plate, in decimal inches, as SVG text.

    Seen from the front (the mirror side), full scale, one user unit 1 mm, cropped to the plate. Hole
    positions are ordinates in the plate frame: x from the plate centerline and z up from its bottom edge,
    which sits on the base top. The spring-seat counterbores are in the front face, so they are drawn solid;
    the spherical-washer sockets are in the rear face and dashed, as are the bracket upright legs on the
    front face.
    """
    p = p or MirrorCellParameters()
    p.validate()
    width, height = p.plate_width, p.stationary_plate_height
    page_width = width + 2 * STATIONARY_SIDE_MARGIN
    page_height = TOP_MARGIN + height + BOTTOM_MARGIN
    left = STATIONARY_SIDE_MARGIN
    center = left + width / 2
    top = TOP_MARGIN
    bottom = top + height
    right = left + width
    holes = stationary_plate_holes(p)
    out: list[str] = []

    def sx(x: float) -> float:
        return center + x

    def sy(z: float) -> float:
        return bottom - z

    def line(x1: float, y1: float, x2: float, y2: float, css: str) -> None:
        out.append(f'<line class="{css}" x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}"/>')

    def text(
        x: float, y: float, content: str, anchor: str = "middle", size: float = FONT_SIZE, turn=0
    ) -> None:
        rotate = f' transform="rotate({turn} {x:.3f} {y:.3f})"' if turn else ""
        out.append(
            f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}"{rotate}>'
            f"{escape(content)}</text>"
        )

    def note(x: float, z: float, lines: list[str]) -> None:
        """A region note centered on x, its first line's baseline z above the bottom edge."""
        for i, content in enumerate(lines):
            text(sx(x), sy(z) + i * LINE_PITCH, content, size=SMALL_FONT_SIZE)

    def x_ordinate(x: float, from_z: float) -> None:
        """Extension line from the hole down past the bottom edge, with its figure."""
        line(sx(x), sy(from_z), sx(x), bottom + ORDINATE_GAP, "extension")
        text(
            sx(x) + FONT_SIZE * 0.35,
            bottom + ORDINATE_GAP + TEXT_GAP,
            inch_figure(x, signed=True),
            "end",
            turn=-90,
        )

    def z_ordinate(z: float, from_x: float) -> None:
        """Extension line from the hole out past the nearer side edge, with its figure."""
        on_left = from_x <= 0
        end = left - ORDINATE_GAP if on_left else right + ORDINATE_GAP
        line(sx(from_x), sy(z), end, sy(z), "extension")
        figure_x = end - TEXT_GAP if on_left else end + TEXT_GAP
        text(figure_x, sy(z) + FONT_SIZE * 0.35, inch_figure(z), "end" if on_left else "start")

    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_width:.1f}mm" height="{page_height:.1f}mm" '
        f'viewBox="0 0 {page_width:.1f} {page_height:.1f}">'
    )
    out.append(f"<style>{STYLE}</style>")
    out.append(f'<rect width="{page_width:.1f}" height="{page_height:.1f}" fill="#fff"/>')
    out.append(f'<rect class="outline" x="{left}" y="{top}" width="{width:.3f}" height="{height:.3f}"/>')
    text(sx(width / 2 - 2), sy(2), "bottom edge", "end", SMALL_FONT_SIZE)

    # Bracket upright legs on the front face, as an aid to checking the layout.
    leg = MCMASTER_8681N11_WIDTH / 2
    for side, sign in BRACKETS.items():
        x = p.bracket_center_x(sign)
        leg_height = 3.0 * INCH
        out.append(
            f'<rect class="hidden" x="{sx(x - leg):.3f}" y="{sy(leg_height):.3f}" width="{2 * leg:.3f}" '
            f'height="{leg_height:.3f}"/>'
        )
        text(sx(x), sy(leg_height) - 2, f"{side} bracket", size=SMALL_FONT_SIZE)

    line(center, top - ORDINATE_GAP, center, bottom + ORDINATE_GAP, "centerline")
    text(center + FONT_SIZE * 0.35, bottom + ORDINATE_GAP + TEXT_GAP, "0 CL", "end", turn=-90)
    for edge in (-width / 2, width / 2):
        x_ordinate(edge, 0.0)
    for edge in (0.0, height):
        z_ordinate(edge, -width / 2)

    done_x: set[float] = {0.0}  # The centerline is already labeled.
    for x, z, _ in holes.values():
        if round(x, 3) not in done_x:  # One extension line per column of holes.
            x_ordinate(x, min(hz for hx, hz, _ in holes.values() if round(hx, 3) == round(x, 3)))
            done_x.add(round(x, 3))
        z_ordinate(z, x)

    for name, (x, z, diameter) in holes.items():
        if name.endswith("adjuster"):
            out.append(
                f'<circle class="hole" cx="{sx(x):.3f}" cy="{sy(z):.3f}" '
                f'r="{p.seat_counterbore_diameter / 2:.3f}" style="stroke-width: 0.2"/>'
            )
            out.append(  # The rear socket is smaller than the counterbore, so it is drawn over it.
                f'<circle class="hidden" cx="{sx(x):.3f}" cy="{sy(z):.3f}" r="{p.socket_diameter / 2:.3f}"/>'
            )
        out.append(
            f'<circle class="hole" data-hole="{escape(name)}" cx="{sx(x):.3f}" cy="{sy(z):.3f}" '
            f'r="{diameter / 2:.3f}"/>'
        )
        line(sx(x) - CENTER_MARK, sy(z), sx(x) + CENTER_MARK, sy(z), "mark")
        line(sx(x), sy(z) - CENTER_MARK, sx(x), sy(z) + CENTER_MARK, "mark")

    # Notes by region: the adjuster stations just beneath the top station, each bracket's holes between its pair.
    note(
        0.0,
        p.station_center("top")[1] - p.seat_counterbore_diameter / 2 - 1.5 * LINE_PITCH,
        [
            "Adjuster stations (3)",
            f"Ø{inch_figure(p.stationary_hole_diameter)} in thru",
            f"front: Ø{inch_figure(p.seat_counterbore_diameter)} in × "
            f"{inch_figure(p.seat_counterbore_depth)} in deep",
            f"rear (dashed): Ø{inch_figure(0.5 * INCH)} in × {inch_figure(p.socket_depth)} in deep, "
            "CA conditioned, filed to fit",
        ],
    )
    bracket_zs = p.upright_hole_z()
    for side, sign in BRACKETS.items():
        note(
            p.bracket_center_x(sign),
            sum(bracket_zs) / 2 - LINE_PITCH / 3,
            [f"{side} bracket holes", f"2 × {BRACKET_BOLT_NOTE} thru"],
        )

    out.append("</svg>")
    return "\n".join(out) + "\n"


MIRROR_PLATE_MARGIN = 10.0  # Around the plate and its diagonals.
MIRROR_NOTE_ANGLE = 300.0  # Where the mirror note sits (degrees counterclockwise from +x).
MIRROR_PLATE_TOP = MIRROR_PLATE_MARGIN + ORDINATE_GAP  # Sheet y of the plate's top vertex.


def mirror_plate_drawing_svg(p: MirrorCellParameters | None = None) -> str:
    """The dimensioned layout of the mirror plate, seen from the front (mirror side), as SVG text.

    Full scale, one user unit 1 mm, cropped to the plate. Dimensions are radial, in decimal inches, from
    the mirror center along the six corner diagonals, the way the plate is marked out. The hexagon the plate is cut from,
    the circle through the adjuster axes, the mirror and the spring-seat counterbores (in the rear face) are
    dashed.
    """
    p = p or MirrorCellParameters()
    p.validate()
    outline = mirror_plate_outline(p)
    radius, apothem = p.hex_circumradius, p.apothem
    top = MIRROR_PLATE_TOP
    page_width = 2 * apothem + 2 * MIRROR_PLATE_MARGIN
    center_x = page_width / 2
    center_y = top + radius  # Sheet y of the mirror center.
    page_height = center_y + radius + ORDINATE_GAP + MIRROR_PLATE_MARGIN
    out: list[str] = []

    def sx(x: float) -> float:
        return center_x + x

    def sy(z: float) -> float:
        return center_y - z

    def line(x1: float, y1: float, x2: float, y2: float, css: str) -> None:
        out.append(f'<line class="{css}" x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}"/>')

    def text(
        x: float, y: float, content: str, anchor: str = "middle", size: float = FONT_SIZE, turn=0
    ) -> None:
        rotate = f' transform="rotate({turn} {x:.3f} {y:.3f})"' if turn else ""
        out.append(
            f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}"{rotate}>'
            f"{escape(content)}</text>"
        )

    def circle(css: str, x: float, z: float, diameter: float, name: str = "") -> None:
        tag = f' data-hole="{escape(name)}"' if name else ""
        out.append(f'<circle class="{css}"{tag} cx="{sx(x):.3f}" cy="{sy(z):.3f}" r="{diameter / 2:.3f}"/>')

    def cross(x: float, z: float) -> None:
        line(sx(x) - CENTER_MARK, sy(z), sx(x) + CENTER_MARK, sy(z), "mark")
        line(sx(x), sy(z) - CENTER_MARK, sx(x), sy(z) + CENTER_MARK, "mark")

    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_width:.1f}mm" '
        f'height="{page_height:.1f}mm" '
        f'viewBox="0 0 {page_width:.1f} {page_height:.1f}">'
    )
    out.append(f"<style>{STYLE}</style>")
    out.append(f'<rect width="{page_width:.1f}" height="{page_height:.1f}" fill="#fff"/>')

    # Construction: the full hexagon, including the clipped tip, and the circle through the adjuster axes.
    hexagon = [(0, radius), (apothem, radius / 2), (apothem, -radius / 2), (0, -radius)]
    hexagon += [(-apothem, -radius / 2), (-apothem, radius / 2)]
    points = " ".join(f"{sx(x):.3f},{sy(z):.3f}" for x, z in hexagon)
    out.append(f'<polygon class="hidden" points="{points}"/>')
    circle("hidden", 0.0, 0.0, 2 * p.adjuster_radius)

    points = " ".join(f"{sx(x):.3f},{sy(z):.3f}" for x, z in outline)
    out.append(f'<polygon class="outline" points="{points}"/>')
    circle("hole", 0.0, 0.0, p.aperture_diameter, "aperture")
    circle("hidden", 0.0, 0.0, p.mirror_diameter)
    # The mirror note runs along the inside of its circle, in the clear sector between two diagonals.
    note_radius = p.mirror_diameter / 2 - 2.5
    x, y = (
        sx(note_radius * cos(radians(MIRROR_NOTE_ANGLE))),
        sy(note_radius * sin(radians(MIRROR_NOTE_ANGLE))),
    )
    note = f"Ø{p.mirror_diameter:g} mm mirror (dashed)"
    text(x, y, note, size=SMALL_FONT_SIZE, turn=270 - MIRROR_NOTE_ANGLE)
    cross(0.0, 0.0)

    stations = {name: p.station_center(name) for name in STATIONS}
    for name, (x, z_abs) in stations.items():
        z = z_abs - p.mirror_center_z  # From the mirror center.
        circle("hidden", x, z, p.seat_counterbore_diameter)
        circle("hole", x, z, p.bushing_bore, f"{name} adjuster")
        cross(x, z)
        text(sx(x), sy(z) - p.seat_counterbore_diameter / 2 - 2, f"{name} adjuster", size=SMALL_FONT_SIZE)

    # The layout is marked radially: the six corner diagonals from the center, then distances along them.
    def polar(angle: float, distance: float) -> tuple[float, float]:
        """Sheet point at a distance from the mirror center along a diagonal (degrees counterclockwise from
        +x)."""
        return sx(distance * cos(radians(angle))), sy(distance * sin(radians(angle)))

    def radial(angle: float, distance: float, label: str) -> None:
        """Dimension from the center to a distance along a diagonal: end ticks and a label along the line."""
        x0, y0 = polar(angle, 0.0)
        x1, y1 = polar(angle, distance)
        nx, ny = -sin(radians(angle)), -cos(radians(angle))  # Perpendicular to the diagonal, on the sheet.
        for tx, ty in ((x0, y0), (x1, y1)):
            line(tx - nx * 3, ty + ny * 3, tx + nx * 3, ty - ny * 3, "mark")
        turn = -angle % 360
        if 90 < turn <= 270:
            turn -= 180  # Keep the label upright.
        above = 1.5  # Offset from the line, toward the top of the text.
        text(
            (x0 + x1) / 2 + above * sin(radians(turn)),
            (y0 + y1) / 2 - above * cos(radians(turn)),
            label,
            turn=turn,
        )

    corner_angles = [STATIONS[name] for name in STATIONS] + [30.0, 150.0, 270.0]
    for angle in corner_angles:
        line(*polar(angle, 0.0), *polar(angle, radius + ORDINATE_GAP), "centerline")
    for angle in STATIONS.values():
        radial(angle, p.adjuster_radius, inch_figure(p.adjuster_radius))
    radial(30.0, p.aperture_diameter / 2, f"{inch_figure(p.aperture_diameter / 2)} aperture radius")
    radial(150.0, radius, f"{inch_figure(radius)} to corner")
    radial(270.0, apothem, f"{inch_figure(apothem)} to trimmed edge")
    # That end tick lies along the edge, so the target also gets a slanted one, like the aperture radius's.
    x, y = polar(270.0, apothem)
    dx, dy = 3 * cos(radians(60)), 3 * sin(radians(60))
    line(x - dx, y + dy, x + dx, y - dy, "mark")

    out.append("</svg>")
    return "\n".join(out) + "\n"
