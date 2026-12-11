"""Mirror cell: three plywood plates, three Kozak fine-adjustment stations, the mirror.

The stationary plate (1/2 in) and the base plate (1/2 in) are joined by two angle brackets; the 3/4 in mirror
plate, a truncated hexagon with a Ø8-1/8 in aperture, carries the mirror and is tilted against the stationary
plate by three adjusters 120° apart. At each station a Kozak TB250-80-625 bushing is bonded in the mirror
plate with its flange on the mirror-facing face, and a Kozak TS250-80-2500 screw threads through it, through a
compression spring captured between two seat washers, and through the oversize hole in the stationary plate.
Its KB250-80 knob bears on a McMaster 91131A028 spherical washer pair whose female half sits in a shallow
socket in the rear face of the stationary plate, so the spring holds the knob against the washer.

The plates, with their holes, counterbores, and sockets, are modeled in detail, as are the Kozak parts, the
spherical washers, the brackets, and the bracket fasteners (vendor models; the screw and locknut models are
the unthreaded variants). Each bracket is flush with a side edge of the plates and takes four button-head
screws, heads on the bracket, with a washer and locknut behind the plywood; the plywood holes match the Ø8.33
mm bracket holes. The mirror is an envelope: Ø203 mm, f=1600 mm, edge thickness measured, its back flush with
the plate's rear face. The springs are plain helices, an illustration with an approximate turn count, and
the seat washers are catalog envelopes. The safety retainers (provisional), three on each face of the mirror
plate near the vertices without an adjuster, are kidney-bean PLA tabs standing on screw bosses, with felt
floating a set clearance off the glass they overhang; the screws are envelopes. The CAMVATE sliding plate under the base is a rough model: its
dovetail section from caliper measurements, its length, thickness, through slot, and rear V-notch from the
seller's dimensioned image. Its screw hardware is removed in this application. Its four M4 screws are
envelopes (catalog head and shank sizes) in countersunk base holes and tapped plate holes drawn at the nominal
thread. Not drawn: the plate's pads, the RTV pad phasing (arbitrary: 0°, 60°, ...), the transport sandwich (not yet
designed), and the 1/8 in alignment guide holes (drilled out by the final
5/16 in hole).

Coordinates: origin at the middle of the base's front edge, on its top surface. +x is right looking along +y,
+y runs from the front edge toward the rear of the base (the mirror looks toward -y), and z is up. The three
adjuster axes are parallel to y.
"""

from dataclasses import dataclass
from math import cos, degrees, pi, radians, sin, sqrt
from typing import NamedTuple, cast

from build123d import (
    Compound,
    Face,
    Helix,
    Location,
    Part,
    Plane,
    Polygon,
    Pos,
    Rot,
    Shape,
    Solid,
    Sphere,
    Vector,
    Wire,
    chamfer,
    extrude,
)

from schlieren.cad import (
    CUT_OVERRUN,
    along_y,
    assembly,
    box_between,
    centered_box,
    centered_cylinder,
    fused,
    intersect,
    labeled,
    leaves,
    mass_and_center,
    y_cylinder,
    z_cone,
    z_cylinder,
)
from schlieren.palette import (
    BLACK_OXIDE,
    BRACKET_ALUMINUM,
    BUSHING_BRASS,
    FELT,
    HARDWARE_GRAY,
    KNOB_SILVER,
    MIRROR_GLASS,
    NYLON,
    PLYWOOD,
    PRINTED_BLACK_PLA,
    QR_PLATE_DARK,
    RTV,
    STAINLESS,
    STEEL,
)
from schlieren.standards import INCH
from schlieren.vendor_cad import (
    KOZAK_KB250_BORE_BOTTOM_X,
    KOZAK_KB250_CENTER_FROM_OPEN,
    KOZAK_KB250_LENGTH,
    KOZAK_KB250_OPEN_X,
    KOZAK_KB250_VOLUME,
    KOZAK_TB250_FLANGE_THICKNESS,
    KOZAK_TB250_LENGTH,
    KOZAK_TS250_BALL_RADIUS,
    KOZAK_TS250_END_X,
    MCMASTER_8681N11_HOLE_DIAMETER,
    MCMASTER_8681N11_HOLE_OFFSETS,
    MCMASTER_8681N11_THICKNESS,
    MCMASTER_8681N11_WIDTH,
    MCMASTER_91131A028_FEMALE_DIAMETER,
    MCMASTER_91131A028_HEIGHT,
    MCMASTER_91555A101_HEAD_DIAMETER,
    MCMASTER_91555A101_HEAD_HEIGHT,
    MCMASTER_91555A101_LENGTH,
    MCMASTER_96659A134_THICKNESS,
    kozak_kb250_80,
    kozak_tb250_80_625,
    kozak_ts250_80_2500,
    mcmaster_8681n11,
    mcmaster_90099a030,
    mcmaster_91131a028,
    mcmaster_91555a101,
    mcmaster_96659a134,
    mcmaster_98164a527,
)

BRACKETS = {"left": -1, "right": 1}  # Side of the cell, by sign of x.
QR_SIDES = {"left": -1, "right": 1}  # By sign of x.
QR_STATIONS = ("front", "rear")

# Knob seat: the screw's end bottoms in the knob's Ø6.35 bore. Distance from the ball tip to the knob's open
# face, along the screw.
KNOB_FACE_FROM_TIP = (
    KOZAK_TS250_BALL_RADIUS + KOZAK_TS250_END_X - (KOZAK_KB250_OPEN_X - KOZAK_KB250_BORE_BOTTOM_X)
)
STATIONS = {"top": 90.0, "left": 210.0, "right": 330.0}  # Adjuster axes, degrees counterclockwise from +x.


@dataclass(frozen=True)
class MirrorCellParameters:
    # Plates.
    plate_width: float = 11.5 * INCH
    stationary_plate_height: float = 11.0 * INCH
    stationary_plate_thickness: float = 0.5 * INCH
    base_depth: float = (
        7.0 * INCH
    )  # Trimmed from the rear of an 11.0 in blank to just cover the sliding plate.
    base_thickness: float = 0.5 * INCH
    stationary_plate_rear_from_front: float = (
        4.0 * INCH
    )  # Rear face of the stationary plate, aft of the base front edge.
    mirror_plate_thickness: float = 0.713 * INCH  # Measured on the 3/4 in panel (19.05 mm nominal).
    plate_gap: float = 0.5 * INCH  # Wood face to wood face at the neutral mirror position.
    hex_vertex_diameter: float = 11.0 * INCH  # Before the lower vertex is clipped.
    adjuster_radius: float = 4.75 * INCH
    aperture_diameter: float = 8.125 * INCH
    base_clearance: float = 0.375 * INCH  # Trimmed lower edge of the mirror plate above the base top.

    # Holes and sockets.
    bushing_bore: float = 8.0
    stationary_hole_diameter: float = 5 / 16 * INCH
    seat_counterbore_diameter: float = 5 / 8 * INCH  # Forstner cutter.
    seat_counterbore_depth: float = 1 / 32 * INCH
    # Close free fit: 1/2 in Forstner, lightly dressed with a file; a nominal allowance.
    socket_diametral_clearance: float = 0.2
    socket_depth: float = 1 / 16 * INCH

    # Springs and seat washers (McMaster 2022N186, 98017A199 catalog values).
    spring_od: float = 0.5 * INCH
    spring_id: float = 0.424 * INCH
    # Visualization only: the catalog gives no coil count. 4.3 turns is the 13 lbf/in rate worked back through
    # the music-wire shear modulus (about 2.3 active coils) plus two closed end coils.
    spring_coils: float = 4.3
    seat_washer_od: float = 0.625 * INCH
    seat_washer_id: float = 0.390 * INCH
    seat_washer_thickness: float = 0.032 * INCH  # Middle of the 0.028-0.036 in range.

    # Bracket screws pass through the Ø8.33 mm bracket holes; the plywood holes are made the same size.
    bracket_hole_diameter: float = MCMASTER_8681N11_HOLE_DIAMETER

    # CAMVATE sliding plate, roughly: the seller's dimensioned image gives the length, 12 mm thickness,
    # and a through slot between the two end camera-screw positions 140 mm apart, and a V-notch in one end;
    # the dovetail section is caliper-measured. Its screw hardware is removed, and its pads and M4 holes are
    # not modeled. Provisional: the notch end (here the rear).
    qr_plate_length: float = 7.0 * INCH
    qr_plate_thickness: float = 12.0
    # Caliper measurements of the dovetail section, approximate: the narrow neck against the base, then a
    # flare out to the full width at the bottom.
    qr_neck_width: float = 1.709 * INCH
    qr_neck_depth: float = 0.162 * INCH
    qr_base_width: float = 1.960 * INCH
    qr_slot_width: float = 6.0
    qr_slot_length: float = 140.0  # Center to center of the slot's rounded ends.
    qr_notch_width: float = 10.0
    qr_notch_depth: float = 4.0

    # Plate screws: McMaster 92125A196, M4 × 0.7 × 18 mm, 90° flat-head screws (catalog head Ø8 mm), two
    # stations 1.875 in from the nearer plate end and ±0.500 in from the centerline. Provisional: the base's
    # Ø4.5 mm clearance hole, the 0.2 mm the head sits below the surface, and the depth of the tapped holes
    # (drawn at the nominal Ø4 mm thread, not the 3.3 mm tap drill).
    qr_screw_inset: float = 1.875 * INCH
    qr_screw_x: float = 0.5 * INCH
    qr_screw_diameter: float = 4.0
    qr_screw_head_diameter: float = 8.0
    qr_screw_length: float = 18.0  # Overall, under the head's top face.
    qr_clearance_hole: float = 4.5
    qr_head_recess: float = 0.2
    qr_tapped_hole_depth: float = 8.0

    # Mirror (Skyoptikst D203F1600).
    mirror_diameter: float = 203.0
    mirror_focal_length: float = 1600.0
    mirror_edge_thickness: float = 0.705 * INCH  # Measured.
    rtv_pad_count: int = 6
    rtv_pad_length: float = 18.0  # Circumferential.
    rtv_pad_depth: float = 7.0  # Axial.

    # Safety retainers (provisional): kidney-bean PLA tabs, three on each face of the mirror plate, each an
    # annular sector about the mirror axis with round ends, overhanging the glass by a fixed amount. A tab
    # stands on two printed bosses around its #6 wood screws; the bosses pass through holes in the felt pad
    # stuck to the tab's underside and bear on the plywood, so the screws clamp PLA to wood and the felt floats
    # a set clearance off the plate face plane, and so off the glass. The screw heads sit in counterbores in
    # the bosses. On each face the tabs are 120° apart near the vertices without an adjuster; the front set is
    # clocked one way and the rear set the other by a quarter of a tab's screw pitch, so the screws from the
    # two faces interleave evenly.
    retainer_vertex_angles: tuple[float, ...] = (30.0, 150.0, 270.0)  # Degrees counterclockwise from +x.
    retainer_overhang: float = 3.0  # Of the tab's inner edge past the centered glass edge, radially.
    retainer_outer_radius: float = 118.0  # From the mirror axis; inside the 120.98 mm hexagon flat.
    retainer_end_spacing: float = 25.0  # Between the end-circle centers, along the center line.
    retainer_thickness: float = 2.0  # PLA, of the tab's body over the felt.
    retainer_chamfer: float = (
        0.5  # On the tab's front perimeter edge; softens it where it overhangs the glass.
    )
    retainer_felt_thickness: float = 1 / 16 * INCH  # McMaster 8334K15.
    # Of the felt's face from the plate face plane, axially: the felt-to-glass gap where the glass face is flush.
    retainer_felt_clearance: float = 1.0
    retainer_boss_diameter: float = 10.0
    retainer_felt_hole_diametral_clearance: float = 0.5  # Felt hole about the boss.
    retainer_screw_radius: float = 111.0  # Middle of the ring between the aperture and the hexagon flats.
    retainer_screw_spacing: float = 20.0  # Between the two screws of a tab, along the screw circle.
    retainer_screw_diameter: float = 0.138 * INCH  # #6, drawn at the nominal thread (the pilot is 1/16 in).
    retainer_pilot_overrun: float = 1.0  # Pilot depth past the screw's tip.
    retainer_clearance_hole: float = 3.7  # Through the tab: the #6 shank plus 0.2 mm.
    retainer_head_counterbore_diametral_clearance: float = 0.5
    retainer_head_recess: float = 0.2  # Of the screw head's top below the tab's outer face.

    def bracket_center_x(self, side: int) -> float:
        """x of a bracket, flush with the side edge of the plates."""
        return side * (self.plate_width / 2 - MCMASTER_8681N11_WIDTH / 2)

    def upright_hole_z(self) -> list[float]:
        """Heights above the base top of the bracket's upright-leg holes, which go through the stationary
        plate."""
        return list(MCMASTER_8681N11_HOLE_OFFSETS)

    def base_hole_y(self) -> list[float]:
        """y of the bracket's base-leg holes, which go through the base plate."""
        return [self.stationary_plate_front_y - offset for offset in MCMASTER_8681N11_HOLE_OFFSETS]

    def qr_screw_positions(self) -> dict[tuple[str, str], tuple[float, float]]:
        """(x, y) of the four plate screws, by (station, side)."""
        ys = {"front": self.qr_screw_inset, "rear": self.qr_plate_length - self.qr_screw_inset}
        return {
            (station, side): (sign * self.qr_screw_x, ys[station])
            for station in QR_STATIONS
            for side, sign in QR_SIDES.items()
        }

    @property
    def qr_countersink_diameter(self) -> float:
        """At the top surface: a 90° countersink that seats the head's top face 0.2 mm below it."""
        return self.qr_screw_head_diameter + 2 * self.qr_head_recess

    @property
    def hex_circumradius(self) -> float:
        return self.hex_vertex_diameter / 2

    @property
    def apothem(self) -> float:
        return self.hex_circumradius * cos(pi / 6)

    @property
    def mirror_center_z(self) -> float:
        return self.base_clearance + self.apothem

    @property
    def stationary_plate_rear_y(self) -> float:
        return self.stationary_plate_rear_from_front

    @property
    def stationary_plate_front_y(self) -> float:
        return self.stationary_plate_rear_y - self.stationary_plate_thickness

    @property
    def mirror_plate_rear_y(self) -> float:
        return self.stationary_plate_front_y - self.plate_gap

    @property
    def mirror_plate_front_y(self) -> float:
        return self.mirror_plate_rear_y - self.mirror_plate_thickness

    @property
    def mirror_sag(self) -> float:
        r = self.mirror_diameter / 2
        radius = 2 * self.mirror_focal_length
        return radius - sqrt(radius**2 - r**2)

    @property
    def mirror_front_y(self) -> float:
        """The mirror's back is flush with the rear face of the plate: both rest on the bench during the RTV
        cure."""
        return self.mirror_plate_rear_y - self.mirror_edge_thickness

    @property
    def rtv_gap(self) -> float:
        return (self.aperture_diameter - self.mirror_diameter) / 2

    @property
    def socket_diameter(self) -> float:
        return MCMASTER_91131A028_FEMALE_DIAMETER + self.socket_diametral_clearance

    @property
    def washer_back_y(self) -> float:
        """Flat back of the female washer half, on the socket floor."""
        return self.stationary_plate_rear_y - self.socket_depth

    @property
    def washer_front_y(self) -> float:
        """Flat face of the male washer half, which the knob bears on."""
        return self.washer_back_y + MCMASTER_91131A028_HEIGHT

    @property
    def screw_tip_y(self) -> float:
        return self.washer_front_y - KNOB_FACE_FROM_TIP

    @property
    def spring_wire_diameter(self) -> float:
        return (self.spring_od - self.spring_id) / 2

    @property
    def spring_length(self) -> float:
        """Between the seat washers, which stand slightly proud of their counterbores."""
        proud = self.seat_washer_thickness - self.seat_counterbore_depth
        return self.plate_gap - 2 * proud

    @property
    def retainer_inner_radius(self) -> float:
        return self.mirror_diameter / 2 - self.retainer_overhang

    @property
    def retainer_end_radius(self) -> float:
        """Radius of the tab's round ends: half its radial width."""
        return (self.retainer_outer_radius - self.retainer_inner_radius) / 2

    @property
    def retainer_center_radius(self) -> float:
        return (self.retainer_outer_radius + self.retainer_inner_radius) / 2

    @property
    def front_recess(self) -> float:
        """Of the glass's front edge behind the plate's front face (its back is flush with the rear face)."""
        return self.mirror_front_y - self.mirror_plate_front_y

    @property
    def retainer_standoff(self) -> float:
        """Height of the bosses: from the plate face to the underside of the tab's body, where the felt is."""
        return self.retainer_felt_clearance + self.retainer_felt_thickness

    @property
    def retainer_height(self) -> float:
        """Of the tab's outer face from the plate face."""
        return self.retainer_standoff + self.retainer_thickness

    @property
    def retainer_head_counterbore_depth(self) -> float:
        return MCMASTER_91555A101_HEAD_HEIGHT + self.retainer_head_recess

    @property
    def retainer_screw_seat(self) -> float:
        """Of the screw heads' seat, the counterbore floor, from the plate face."""
        return self.retainer_height - self.retainer_head_counterbore_depth

    @property
    def retainer_screw_hole_depth(self) -> float:
        """Pilot depth in the plate: the screw's reach into the wood plus an overrun."""
        return MCMASTER_91555A101_LENGTH - self.retainer_screw_seat + self.retainer_pilot_overrun

    @property
    def front_retainer_glass_gap(self) -> float:
        """Axial gap from a front tab's felt to the glass edge."""
        return self.retainer_felt_clearance + self.front_recess

    @property
    def rear_retainer_glass_gap(self) -> float:
        """Axial gap from a rear tab's felt to the glass's back, flush with the plate's rear face."""
        return self.retainer_felt_clearance

    @property
    def retainer_clocking(self) -> float:
        """Degrees each face's tabs turn off the vertices, opposite ways: a quarter of a tab's screw pitch."""
        return degrees(self.retainer_screw_spacing / self.retainer_screw_radius) / 4

    @property
    def front_retainer_angles(self) -> tuple[float, ...]:
        return tuple(a - self.retainer_clocking for a in self.retainer_vertex_angles)

    @property
    def rear_retainer_angles(self) -> tuple[float, ...]:
        return tuple(a + self.retainer_clocking for a in self.retainer_vertex_angles)

    @property
    def rear_retainer_clearance(self) -> float:
        """From a rear tab's outer face to the stationary plate, at the neutral mirror position."""
        return self.plate_gap - self.retainer_height

    def retainer_screw_points(self, angle: float) -> list[tuple[float, float]]:
        """(x, z) of a retainer's two screws, relative to the mirror axis, for a tab at angle degrees."""
        half = self.retainer_screw_spacing / 2 / self.retainer_screw_radius
        return [
            (
                self.retainer_screw_radius * cos(radians(angle) + sign * half),
                self.retainer_screw_radius * sin(radians(angle) + sign * half),
            )
            for sign in (-1, 1)
        ]

    def station_center(self, name: str) -> tuple[float, float]:
        """(x, z) of an adjuster axis."""
        angle = radians(STATIONS[name])
        return self.adjuster_radius * cos(angle), self.mirror_center_z + self.adjuster_radius * sin(angle)

    def validate(self) -> None:
        checks = (
            (self.mirror_plate_front_y > 0, "The mirror plate must be aft of the base front edge"),
            (self.stationary_plate_rear_y < self.base_depth, "The stationary plate must end inside the base"),
            (self.qr_plate_length <= self.base_depth, "The quick-release plate must fit under the base"),
            (
                self.mirror_center_z + self.hex_circumradius < self.stationary_plate_height,
                "The mirror plate must stay below the top of the stationary plate",
            ),
            (self.aperture_diameter > self.mirror_diameter, "The aperture must be larger than the mirror"),
            (
                self.mirror_edge_thickness <= self.mirror_plate_thickness,
                "The mirror's edge must not be thicker than the mirror plate",
            ),
            (
                self.seat_counterbore_depth < self.seat_washer_thickness,
                "The spring-seat washer must stand proud of its counterbore",
            ),
            (self.seat_washer_id > self.bushing_bore, "The seat washer must clear the bushing bore"),
            (
                self.socket_depth < self.stationary_plate_thickness - self.seat_counterbore_depth,
                "The washer socket must leave the stationary plate a floor",
            ),
            (
                min(self.front_retainer_glass_gap, self.rear_retainer_glass_gap) > 0,
                "The retainer felt must stand off the glass",
            ),
            (
                self.retainer_head_counterbore_depth < self.retainer_thickness + self.retainer_standoff,
                "The screw-head counterbore must leave the boss a floor",
            ),
            (
                self.retainer_outer_radius < self.apothem,
                "The retainers must stay inside the hexagon flats",
            ),
            (
                self.retainer_screw_hole_depth < self.mirror_plate_thickness,
                "The retainer screws must not break through the far face of the mirror plate",
            ),
            (
                self.mirror_plate_thickness >= KOZAK_TB250_LENGTH,
                "The bushing must fit within the mirror plate's thickness",
            ),
        )
        for ok, message in checks:
            if not ok:
                raise ValueError(message)


def mirror_plate_outline(p: MirrorCellParameters) -> list[tuple[float, float]]:
    """(x, z) vertices of the truncated hexagon, about the mirror center; one vertex up, the lower one
    clipped."""
    radius, apothem = p.hex_circumradius, p.apothem
    side = apothem  # x of the vertical flats.
    upper, lower = radius / 2, -radius / 2  # z of the side vertices.
    # The two lower flats run from (±side, lower) toward the bottom vertex (0, -radius); clip at z=-apothem.
    chord = side * (radius - apothem) / (radius - radius / 2)
    return [
        (0.0, radius),
        (side, upper),
        (side, lower),
        (chord, -apothem),
        (-chord, -apothem),
        (-side, lower),
        (-side, upper),
    ]


def _plate(outline: list[tuple[float, float]], thickness: float, rear_y: float) -> Part:
    """Extrusion of an (x, z) outline, from rear_y forward (toward -y) by thickness."""
    face = Polygon(*outline, align=None).face()
    if face.normal_at().Z < 0:  # The extrusion goes along the normal, which follows the winding.
        face = -face
    prism = extrude(face, amount=thickness)
    return Pos(0, rear_y, 0) * (Rot(X=90) * prism)


def build_mirror_plate(p: MirrorCellParameters | None = None) -> Compound:
    p = p or MirrorCellParameters()
    cz = p.mirror_center_z
    outline = [(x, z + cz) for x, z in mirror_plate_outline(p)]
    plate = _plate(outline, p.mirror_plate_thickness, p.mirror_plate_rear_y)
    plate -= y_cylinder(
        p.aperture_diameter,
        0,
        cz,
        p.mirror_plate_front_y - 1,
        p.mirror_plate_front_y + p.mirror_plate_thickness + 1,
    )
    for name in STATIONS:
        x, z = p.station_center(name)
        plate -= y_cylinder(
            p.bushing_bore,
            x,
            z,
            p.mirror_plate_front_y - 1,
            p.mirror_plate_front_y + p.mirror_plate_thickness + 1,
        )
        # Spring seat registration counterbore in the rear face.
        plate -= y_cylinder(
            p.seat_counterbore_diameter,
            x,
            z,
            p.mirror_plate_rear_y - p.seat_counterbore_depth,
            p.mirror_plate_rear_y + 1,
        )
    for angle in p.front_retainer_angles:
        for x, z in p.retainer_screw_points(angle):
            plate -= y_cylinder(
                p.retainer_screw_diameter,
                x,
                z + cz,
                p.mirror_plate_front_y - CUT_OVERRUN,
                p.mirror_plate_front_y + p.retainer_screw_hole_depth,
            )
    for angle in p.rear_retainer_angles:
        for x, z in p.retainer_screw_points(angle):
            plate -= y_cylinder(
                p.retainer_screw_diameter,
                x,
                z + cz,
                p.mirror_plate_rear_y - p.retainer_screw_hole_depth,
                p.mirror_plate_rear_y + CUT_OVERRUN,
            )
    return plate


def build_stationary_plate(p: MirrorCellParameters | None = None) -> Compound:
    """The stationary plate: spring-seat counterbores in the front face, spherical-washer sockets in the
    rear."""
    p = p or MirrorCellParameters()
    half = p.plate_width / 2
    outline = [
        (-half, 0.0),
        (half, 0.0),
        (half, p.stationary_plate_height),
        (-half, p.stationary_plate_height),
    ]
    plate = _plate(outline, p.stationary_plate_thickness, p.stationary_plate_rear_y)
    for name in STATIONS:
        x, z = p.station_center(name)
        plate -= y_cylinder(
            p.stationary_hole_diameter,
            x,
            z,
            p.stationary_plate_front_y - 1,
            p.stationary_plate_front_y + p.stationary_plate_thickness + 1,
        )
        plate -= y_cylinder(
            p.seat_counterbore_diameter,
            x,
            z,
            p.stationary_plate_front_y - 1,
            p.stationary_plate_front_y + p.seat_counterbore_depth,
        )
        plate -= y_cylinder(
            p.socket_diameter, x, z, p.washer_back_y, p.washer_back_y + p.socket_depth + CUT_OVERRUN
        )
    for side in BRACKETS.values():
        for z in p.upright_hole_z():
            plate -= y_cylinder(
                p.bracket_hole_diameter,
                p.bracket_center_x(side),
                z,
                p.stationary_plate_front_y - 1,
                p.stationary_plate_front_y + p.stationary_plate_thickness + 1,
            )
    return plate


def build_base_plate(p: MirrorCellParameters | None = None) -> Compound:
    """The base plate, with the four bracket-screw holes and the four countersunk quick-release screw
    holes."""
    p = p or MirrorCellParameters()
    plate = box_between(-p.plate_width / 2, p.plate_width / 2, 0, p.base_depth, -p.base_thickness, 0)
    for side in BRACKETS.values():
        for y in p.base_hole_y():
            plate -= z_cylinder(
                p.bracket_hole_diameter,
                p.bracket_center_x(side),
                y,
                -p.base_thickness - CUT_OVERRUN,
                CUT_OVERRUN,
            )
    hole_radius, top_radius = p.qr_clearance_hole / 2, p.qr_countersink_diameter / 2
    depth = top_radius - hole_radius  # Of the 90° countersink.
    for x, y in p.qr_screw_positions().values():
        plate -= z_cylinder(2 * hole_radius, x, y, -p.base_thickness - CUT_OVERRUN, CUT_OVERRUN)
        # A 90° cone, carried 1 mm above the surface so the cut is clean.
        plate -= z_cone(2 * hole_radius, 2 * top_radius + 2 * CUT_OVERRUN, x, y, -depth, CUT_OVERRUN)
    return plate


def build_qr_screw(p: MirrorCellParameters | None = None) -> Shape:
    """Envelope of an M4 × 18 mm 90° flat-head screw: axis +z, head top face at z=0, shank toward -z."""
    p = p or MirrorCellParameters()
    head_radius, shank_radius = p.qr_screw_head_diameter / 2, p.qr_screw_diameter / 2
    head_depth = head_radius - shank_radius  # The 90° cone down to the shank.
    head = z_cone(2 * shank_radius, 2 * head_radius, 0, 0, -head_depth, 0)
    shank = z_cylinder(2 * shank_radius, 0, 0, -p.qr_screw_length, -head_depth)
    return head + shank


def quick_release_outline(p: MirrorCellParameters) -> list[tuple[float, float]]:
    """(x, z) of the plate's dovetail section: a narrow neck against the base underside, flaring to full
    width."""
    top = -p.base_thickness
    neck, flare, bottom = p.qr_neck_width / 2, p.qr_base_width / 2, top - p.qr_plate_thickness
    shoulder = top - p.qr_neck_depth
    return [(-neck, top), (neck, top), (neck, shoulder), (flare, bottom), (-flare, bottom), (-neck, shoulder)]


def build_quick_release_plate(p: MirrorCellParameters | None = None) -> Compound:
    """The sliding plate under the base: its camera face (slot side) against the underside, front end flush
    with the base's front edge, V-notch at the rear end."""
    p = p or MirrorCellParameters()
    thickness = p.qr_plate_thickness
    center_z = -p.base_thickness - thickness / 2
    plate = _plate(quick_release_outline(p), p.qr_plate_length, p.qr_plate_length)
    slot = centered_box(p.qr_slot_width, p.qr_slot_length, thickness + 2)
    for end in (-1, 1):
        slot += centered_cylinder(p.qr_slot_width, thickness + 2 * CUT_OVERRUN, y=end * p.qr_slot_length / 2)
    plate -= Pos(0, p.qr_plate_length / 2, center_z) * slot
    half = p.qr_notch_width / 2
    notch = Polygon(
        (-half, p.qr_plate_length + CUT_OVERRUN),
        (half, p.qr_plate_length + CUT_OVERRUN),
        (0, p.qr_plate_length - p.qr_notch_depth),
        align=None,
    ).face()
    if notch.normal_at().Z < 0:
        notch = -notch
    plate -= Pos(0, 0, center_z - thickness / 2 - CUT_OVERRUN) * extrude(
        notch, amount=thickness + 2 * CUT_OVERRUN
    )
    top = -p.base_thickness
    for x, y in p.qr_screw_positions().values():  # Tapped holes, drawn at the nominal thread diameter.
        plate -= z_cylinder(p.qr_screw_diameter, x, y, top - p.qr_tapped_hole_depth, top + CUT_OVERRUN)
    return plate


def build_mirror(p: MirrorCellParameters | None = None) -> Compound:
    """Concave front toward -y, back flush with the rear face of the mirror plate."""
    p = p or MirrorCellParameters()
    front = p.mirror_front_y
    blank = y_cylinder(p.mirror_diameter, 0, p.mirror_center_z, front, front + p.mirror_edge_thickness)
    radius = 2 * p.mirror_focal_length
    center = (0, front + p.mirror_sag - radius, p.mirror_center_z)
    return blank - Pos(*center) * Sphere(radius)


def build_rtv_pad(p: MirrorCellParameters, index: int) -> Compound:
    """One pad in the radial gap between mirror edge and aperture, at 360°/count × index from +x."""
    mirror_mid = p.mirror_front_y + p.mirror_edge_thickness / 2  # Pads are centered on the mirror's edge.
    mid_radius = (p.mirror_diameter + p.aperture_diameter) / 4
    # Built about the z axis, then stood on the y axis. The pad is the part of the gap annulus within reach of
    # a block of the pad's length, so its ends follow the mirror edge and the aperture wall.
    depth = p.rtv_pad_depth
    annulus = centered_cylinder(p.aperture_diameter, depth) - centered_cylinder(
        p.mirror_diameter, depth + 2 * CUT_OVERRUN
    )
    reach = Rot(Z=360.0 / p.rtv_pad_count * index) * centered_box(
        p.rtv_gap + 2, p.rtv_pad_length, depth, x=mid_radius
    )
    return Pos(0, mirror_mid, p.mirror_center_z) * Rot(X=90) * (annulus & reach)


def _retainer_outline(p: MirrorCellParameters, height: float, z0: float) -> Compound:
    """The kidney-bean outline, centered on +x about the mirror axis, from z0 up by height, in the frame in
    which the retainer is placed (+z toward the front of the cell, local x, y = cell x, z)."""
    inner, outer = p.retainer_inner_radius, p.retainer_outer_radius
    center, end = p.retainer_center_radius, p.retainer_end_radius
    half = p.retainer_end_spacing / 2 / center  # Angle of the end-circle centers.
    ring = z_cylinder(2 * outer, 0, 0, z0, z0 + height) - z_cylinder(
        2 * inner, 0, 0, z0 - CUT_OVERRUN, z0 + height + CUT_OVERRUN
    )
    reach = 2 * outer
    wedge = Polygon(
        (0.0, 0.0),
        (reach * cos(half), -reach * sin(half)),
        (reach * cos(half), reach * sin(half)),
        align=None,
    ).face()
    if wedge.normal_at().Z < 0:
        wedge = -wedge
    tab = intersect(ring, Pos(0, 0, z0) * extrude(wedge, amount=height))
    for sign in (-1, 1):
        tab = fused(tab, z_cylinder(2 * end, center * cos(half), sign * center * sin(half), z0, z0 + height))
    return tab


def _retainer_holes(
    p: MirrorCellParameters, shape: Compound, diameter: float, z0: float, z1: float
) -> Compound:
    for x, z in p.retainer_screw_points(0.0):
        shape -= z_cylinder(diameter, x, z, z0, z1)
    return shape


def build_retainer(p: MirrorCellParameters | None = None) -> Compound:
    """One PLA tab, centered on +x about the mirror axis, its bosses' feet at z=0 on the plate face and +z away
    from the plate: the body from the standoff up, its outer perimeter edge chamfered, a counterbore for each
    screw head in its outer face."""
    p = p or MirrorCellParameters()
    body = _retainer_outline(p, p.retainer_thickness, p.retainer_standoff)
    for x, y in p.retainer_screw_points(0.0):  # The bosses run up into the body, short of its outer face.
        body = fused(body, z_cylinder(p.retainer_boss_diameter, x, y, 0.0, p.retainer_standoff + CUT_OVERRUN))
    outer = [e for e in body.edges() if abs(e.center().Z - p.retainer_height) < 1e-6]
    tab = cast(Compound, chamfer(outer, p.retainer_chamfer))
    tab = _retainer_holes(p, tab, p.retainer_clearance_hole, -CUT_OVERRUN, p.retainer_height + CUT_OVERRUN)
    counterbore = MCMASTER_91555A101_HEAD_DIAMETER + p.retainer_head_counterbore_diametral_clearance
    return _retainer_holes(p, tab, counterbore, p.retainer_screw_seat, p.retainer_height + CUT_OVERRUN)


def build_retainer_felt(p: MirrorCellParameters | None = None) -> Compound:
    """The adhesive felt stuck under one tab's body, the tab's outline with holes for the bosses: in the tab's
    frame, from the felt clearance up to the standoff."""
    p = p or MirrorCellParameters()
    felt = _retainer_outline(p, p.retainer_felt_thickness, p.retainer_felt_clearance)
    hole = p.retainer_boss_diameter + p.retainer_felt_hole_diametral_clearance
    return _retainer_holes(p, felt, hole, -CUT_OVERRUN, p.retainer_standoff + CUT_OVERRUN)


def build_spring(p: MirrorCellParameters, x: float, y0: float, z: float) -> Part:
    """A plain helix of round wire, axis +y from y0 at (x, z), as long as the spring is when installed.

    An illustration: the turn count is approximate and the ends are not closed and ground.
    """
    wire = p.spring_wire_diameter
    height = p.spring_length - wire  # Length of the wire's centerline.
    path = Helix(pitch=height / p.spring_coils, height=height, radius=(p.spring_od - wire) / 2)
    section = Face(Wire.make_circle(wire / 2, Plane(origin=path.start_point(), z_dir=path.tangent_at(0))))
    coil = Part([Solid.sweep(section, path=path, is_frenet=True)])
    return along_y((x, y0, z)) * (Pos(0, 0, wire / 2) * coil)


def _tube(x: float, y0: float, z: float, outer: float, inner: float, length: float) -> Compound:
    return y_cylinder(outer, x, z, y0, y0 + length) - y_cylinder(
        inner, x, z, y0 - CUT_OVERRUN, y0 + length + CUT_OVERRUN
    )


def _bracket_fasteners(p: MirrorCellParameters, name: str, side: int) -> list[Part]:
    """Screws, washers, and locknuts for one bracket: heads on the bracket, nuts on the far side of the
    plywood.

    The upright leg's screws point toward +y through the stationary plate, the base leg's toward -z through
    the base.
    """
    screw, washer = mcmaster_98164a527(), mcmaster_96659a134()
    nut, insert = mcmaster_90099a030()
    x = p.bracket_center_x(side)
    washer_t = MCMASTER_96659A134_THICKNESS
    upright_face = p.stationary_plate_front_y - MCMASTER_8681N11_THICKNESS  # Front face of the upright leg.
    base_face = MCMASTER_8681N11_THICKNESS  # Top face of the base leg.
    stacks = []  # (label, screw seat, washer seat, nut seat), each a Location.
    for i, z in enumerate(p.upright_hole_z(), 1):
        along = Rot(X=90)  # Frame +z -> -y: head toward the front, shank toward +y.
        back = Rot(X=-90)  # Frame +z -> +y: away from the plate's rear face.
        stacks.append(
            (
                f"{name} upright {i}",
                Location((x, upright_face, z)) * along,
                Location((x, p.stationary_plate_rear_y, z)) * back,
                Location((x, p.stationary_plate_rear_y + washer_t, z)) * back,
            )
        )
    for i, y in enumerate(p.base_hole_y(), 1):
        below = Rot(X=180)  # Frame +z -> -z: away from the underside of the base.
        stacks.append(
            (
                f"{name} base {i}",
                Location((x, y, base_face)),
                Location((x, y, -p.base_thickness)) * below,
                Location((x, y, -p.base_thickness - washer_t)) * below,
            )
        )
    parts = []
    for label, screw_loc, washer_loc, nut_loc in stacks:
        parts += [
            labeled(screw, f"Bracket screw {label}", STEEL, screw_loc),
            labeled(washer, f"Bracket washer {label}", BLACK_OXIDE, washer_loc),
            labeled(nut, f"Locknut {label}", STEEL, nut_loc),
            labeled(insert, f"Locknut insert {label}", NYLON, nut_loc),
        ]
    return parts


RETAINER_FACES = ("front", "rear")


def retainer_frame(p: MirrorCellParameters, face: str, angle: float) -> Location:
    """Placement of a tab built by `build_retainer` (+z away from the plate, centered on +x) on the given face
    of the mirror plate, centered at angle degrees counterclockwise from +x seen from the front."""
    center = (0, p.mirror_center_z)
    if face == "front":  # Local +z -> -y, local y -> +z.
        return Location((center[0], p.mirror_plate_front_y, center[1])) * Rot(X=90) * Rot(Z=angle)
    # Local +z -> +y, local y -> -z: the angle runs the other way, and the tab is symmetric about its center
    # line.
    return Location((center[0], p.mirror_plate_rear_y, center[1])) * Rot(X=-90) * Rot(Z=-angle)


def _retainer_parts(p: MirrorCellParameters) -> list[Part]:
    """The felt, tab, and two screws of each safety retainer, on both faces of the mirror plate."""
    tab, felt, screw = build_retainer(p), build_retainer_felt(p), mcmaster_91555a101()
    parts = []
    for face, angles in zip(RETAINER_FACES, (p.front_retainer_angles, p.rear_retainer_angles), strict=True):
        for i, angle in enumerate(angles, 1):
            frame = retainer_frame(p, face, angle)
            parts.append(labeled(felt, f"Retainer felt {face} {i}", FELT, frame))
            parts.append(labeled(tab, f"Retainer {face} {i}", PRINTED_BLACK_PLA, frame))
            for j, (x, y) in enumerate(p.retainer_screw_points(0.0), 1):
                seat = frame * Location((x, y, p.retainer_screw_seat))
                parts.append(labeled(screw, f"Retainer screw {face} {i}.{j}", BLACK_OXIDE, seat))
    return parts


KNOB_LABEL = "Knob "  # Followed by the station name.


def knob_location(p: MirrorCellParameters, station: str) -> Location:
    """Where the knob model (`kozak_kb250_80`, open end at its origin) sits at an adjuster station."""
    x, z = p.station_center(station)
    return Location((x, p.washer_front_y, z))


def knob_center(p: MirrorCellParameters, station: str) -> Vector:
    """The knob's center of mass at an adjuster station, from the value precomputed for the model."""
    return (knob_location(p, station) * Pos(0, KOZAK_KB250_CENTER_FROM_OPEN, 0)).position


def build_mirror_cell_assembly(p: MirrorCellParameters | None = None) -> Compound:
    p = p or MirrorCellParameters()
    p.validate()
    children = [
        labeled(build_base_plate(p), "Base plate", PLYWOOD),
        labeled(build_stationary_plate(p), "Stationary plate", PLYWOOD),
        labeled(build_mirror_plate(p), "Mirror plate", PLYWOOD),
        labeled(build_mirror(p), "Mirror", MIRROR_GLASS),
        labeled(build_quick_release_plate(p), "Quick-release plate", QR_PLATE_DARK),
    ]
    bracket = mcmaster_8681n11()
    for name, side in BRACKETS.items():
        # Flush with the side edge of the plates; the base leg points forward and the upright leg rises on the
        # stationary plate's front face.
        loc = Location((p.bracket_center_x(side), p.stationary_plate_front_y, 0)) * Rot(Z=180)
        children.append(labeled(bracket, f"Bracket {name}", BRACKET_ALUMINUM, loc))
        children += _bracket_fasteners(p, name, side)
    for i in range(p.rtv_pad_count):
        children.append(labeled(build_rtv_pad(p, i), f"RTV pad {i + 1}", RTV))
    children += _retainer_parts(p)
    qr_screw = build_qr_screw(p)
    for (station, side), (x, y) in p.qr_screw_positions().items():
        loc = Location((x, y, -p.qr_head_recess))
        children.append(labeled(qr_screw, f"Quick-release screw {station} {side}", STAINLESS, loc))

    screw, ball = kozak_ts250_80_2500()
    bushing, knob = kozak_tb250_80_625(), kozak_kb250_80()
    female, male = mcmaster_91131a028()
    seat_y = {
        "mirror": (p.mirror_plate_rear_y - p.seat_counterbore_depth, "Spring seat washer (mirror plate)"),
        "stationary": (
            p.stationary_plate_front_y - p.seat_washer_thickness + p.seat_counterbore_depth,
            "Spring seat washer (stationary plate)",
        ),
    }
    for name in STATIONS:
        x, z = p.station_center(name)
        children += [
            labeled(screw, f"Adjuster screw {name}", STEEL, Location((x, p.screw_tip_y, z))),
            labeled(ball, f"Adjuster ball {name}", STEEL, Location((x, p.screw_tip_y, z))),
            labeled(
                bushing,
                f"Bushing {name}",
                BUSHING_BRASS,
                Location((x, p.mirror_plate_front_y - KOZAK_TB250_FLANGE_THICKNESS, z)),
            ),
            labeled(knob, f"{KNOB_LABEL}{name}", KNOB_SILVER, knob_location(p, name)),
            labeled(
                female, f"Spherical washer, female {name}", BLACK_OXIDE, Location((x, p.washer_back_y, z))
            ),
            labeled(male, f"Spherical washer, male {name}", BLACK_OXIDE, Location((x, p.washer_back_y, z))),
        ]
        spring_y0 = p.mirror_plate_rear_y + (p.seat_washer_thickness - p.seat_counterbore_depth)
        spring = build_spring(p, x, spring_y0, z)
        children.append(labeled(spring, f"Compression spring {name}", HARDWARE_GRAY))
        for y0, label in seat_y.values():
            washer = _tube(x, y0, z, p.seat_washer_od, p.seat_washer_id, p.seat_washer_thickness)
            children.append(labeled(washer, f"{label} {name}", HARDWARE_GRAY))
    return assembly("Mirror cell", children)


ADJUSTER_SECTION_RADIUS = 22.0  # Half-width of the zoomed adjuster section about the axis, mm.
ADJUSTER_SECTION_FRONT_MARGIN = 4.0  # Kept ahead of the screw's ball tip, mm.
ADJUSTER_SECTION_REAR_MARGIN = 4.0  # Kept behind the knob's outer end, mm.
ADJUSTER_HARDWARE_LABELS = (
    "Adjuster screw",
    "Adjuster ball",
    "Bushing",
    "Knob",
    "Spherical washer",
    "Compression spring",
    "Spring seat washer",
)
SECTIONED_LABELS = ("Base plate", "Stationary plate", "Mirror plate", "Mirror")


def adjuster_section(cell: Compound, p: MirrorCellParameters, name: str) -> Compound:
    """Exposition view of one adjuster station: its hardware whole, seen through cut-away plywood and mirror.

    The station's hardware is kept entire. The plates and mirror are cut along the vertical plane through the
    axis, dropping the -x half, and to a box about the station, which exposes the hardware where it passes
    through them. Everything else is omitted.
    """
    x, z = p.station_center(name)
    y0 = p.screw_tip_y - ADJUSTER_SECTION_FRONT_MARGIN
    y1 = p.washer_front_y + KOZAK_KB250_LENGTH + ADJUSTER_SECTION_REAR_MARGIN
    r = ADJUSTER_SECTION_RADIUS
    keep = centered_box(r, y1 - y0, 2 * r, x + r / 2, (y0 + y1) / 2, z)
    kept = []
    for leaf in leaves(cell):
        if leaf.label.endswith(f" {name}") and leaf.label.startswith(ADJUSTER_HARDWARE_LABELS):
            kept.append(leaf)
        elif leaf.label in SECTIONED_LABELS:
            piece = intersect(leaf, keep)
            if piece.solids():
                kept.append(labeled(piece, leaf.label, leaf.color))
    return assembly(f"Adjuster section {name}", kept)


# Mass estimate. Densities in g/cm³ by label prefix (the longest matching prefix wins); every leaf of the
# assembly must match one.
PLYWOOD_DENSITY = 0.485  # Calibrated on the measured 318 g of the 11.5 × 7.0 × 1/2 in base plate.
STANDARD_GRAVITY = 9.80665  # m/s², for the tip torque.
MIRROR_MASS = 1560.0  # g, measured; the mirror's glass and its envelope's volume are not known well.
DENSITIES = {
    "Base plate": PLYWOOD_DENSITY,
    "Stationary plate": PLYWOOD_DENSITY,
    "Mirror plate": PLYWOOD_DENSITY,
    "Quick-release plate": 2.70,  # Aluminum.
    "Retainer felt": 0.26,  # Assumed, F1 wool felt.
    "Retainer screw": 7.85,  # McMaster 91555A101, black-oxide steel.
    "Retainer": 1.24,  # PLA.
    "Bracket screw": 8.00,  # McMaster 98164A527, 316 stainless.
    "Bracket washer": 7.93,  # McMaster 96659A134, 18-8 stainless.
    "Bracket": 2.70,  # McMaster 8681N11, 6061 aluminum.
    "Locknut insert": 1.14,  # Nylon.
    "Locknut": 7.93,  # McMaster 90099A030, 18-8 stainless.
    "RTV pad": 1.04,  # Silicone.
    "Quick-release screw": 7.93,  # McMaster 92125A196, 18-8 stainless.
    "Adjuster screw": 7.93,  # Kozak TS250-80-2500, 303 stainless (sibling TS250-80-2000-AA's listing).
    "Adjuster ball": 7.81,  # 52100 steel (same listing).
    "Bushing": 8.50,  # Kozak TB250-80-625, brass (material assumed from sibling TB250-80-313).
    "Knob": 7.93,  # Kozak KB250-80, 303 stainless.
    "Spherical washer": 7.85,  # McMaster 91131A028, black-oxide steel.
    "Compression spring": 7.85,  # McMaster 2022N186, spring steel (assumed).
    "Spring seat washer": 7.93,  # McMaster 98017A199, 18-8 stainless.
}
MEASURED_MASSES = {"Mirror": MIRROR_MASS}  # g, by exact label.


class MassProperties(NamedTuple):
    """Mass in g and center of mass in cell coordinates in mm, and the center's offset from the geometric
    center of the quick-release plate (in plan) in mm: lateral positive right (+x), fore/aft positive
    forward (-y). The tip torque is the weight's moment about the plate's center, in N·m: the pitch load on
    the tripod head's leveling base, positive nose-down (the mirror side forward of the center)."""

    mass: float
    center: tuple[float, float, float]
    lateral_offset: float
    forward_offset: float
    tip_torque: float


def part_mass(part: Compound) -> float:
    """Mass of one leaf of the assembly, in g: measured where known, otherwise volume times density (a
    knob's volume precomputed for its model)."""
    if part.label in MEASURED_MASSES:
        return MEASURED_MASSES[part.label]
    prefixes = [prefix for prefix in DENSITIES if part.label.startswith(prefix)]
    if not prefixes:
        raise ValueError(f"No density for assembly part {part.label!r}")
    volume = KOZAK_KB250_VOLUME if part.label.startswith(KNOB_LABEL) else part.volume
    return volume / 1000 * DENSITIES[max(prefixes, key=len)]


def mass_properties(cell: Compound, p: MirrorCellParameters | None = None) -> MassProperties:
    """Mass and center of mass of the whole mirror-cell assembly, from CAD volumes and handbook densities
    (plywood calibrated on a measured plate, the mirror measured), and where it sits relative to the
    quick-release plate's center. The tripod balance depends on the plan offsets. The weight is vertical,
    so its moment about the plate center depends only on the fore/aft offset, not on the height of the
    center of gravity or of the axis.

    The knobs are point masses with the volume and center precomputed for their vendor model: integrating
    its knurl takes seconds and moves the result by nothing measurable."""
    p = p or MirrorCellParameters()

    def mass_point(part: Compound) -> Compound | Vector:
        if part.label.startswith(KNOB_LABEL):
            return knob_center(p, part.label.removeprefix(KNOB_LABEL))
        return part

    mass, c = mass_and_center((mass_point(part), part_mass(part)) for part in leaves(cell))
    forward_offset = p.qr_plate_length / 2 - c.Y
    tip_torque = mass / 1000 * STANDARD_GRAVITY * forward_offset / 1000
    return MassProperties(mass, (c.X, c.Y, c.Z), c.X, forward_offset, tip_torque)
