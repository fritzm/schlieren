"""Vendor-supplied CAD models of purchased parts, stored in cad/vendor/ (see the README there).

Models are manufacturer geometry for viewing and clearance checks; committed or measured dimensions in
docs/design/ and the part parameter classes remain authoritative. Each part helper returns the model moved
from the vendor's frame into a documented mounting frame, so callers place it with a translation.
"""

import hashlib
import inspect
import os
import tempfile
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import cast

from build123d import (
    Align,
    Box,
    Compound,
    Cylinder,
    Face,
    Location,
    Pos,
    Rot,
    Solid,
    Vector,
    export_brep,
    import_brep,
    import_step,
)

from schlieren.cad import box_between, intersect
from schlieren.standards import INCH

VENDOR_CAD_DIR = Path(__file__).resolve().parents[2] / "cad" / "vendor"
# Each STEP file's geometry, saved in OpenCascade's own format the first time it is read: reading that back is
# some thirty times faster than parsing the STEP file, and every process (each test module is one) would
# otherwise parse every model it uses. Not versioned; safe to delete.
VENDOR_CACHE_DIR = Path(__file__).resolve().parents[2] / ".cache" / "vendor"

# Vendor-frame features used for placement (Thorlabs drawings are inch-primary).
SM1CP2M_SEAT_Y = 0.110 * INCH  # Flange seat face (thread shoulder) above the knurled back face.
# Thorlabs engraves text a few thousandths of a millimetre into the flat face of some parts; ENGRAVING_DEPTH
# bounds that depth, and a text pocket is under ENGRAVING_MAX_EXTENT across (the bore of a ring is not).
ENGRAVING_DEPTH = 0.001 * INCH
ENGRAVING_MAX_EXTENT = 12.0
SM1RC_M_THICKNESS = 0.400 * INCH
# SM1V05 model: axis +X through (y, z) = SM1V05_AXIS_YZ, sleeve end at x=0; the SM1NT lock ring and the lens
# retaining ring are separate solids, each with its sleeve-end-side face at the x given here.
SM1V05_AXIS_YZ = (0.600 * INCH, 0.600 * INCH)
SM1V05_LOCK_RING_X = 0.195 * INCH
SM1V05_RETAINING_RING_X = 0.950 * INCH
SM1L03_SHOULDER_X = -0.330 * INCH  # External-thread shoulder; thread end at x=-0.450 in, open end at x=0.
# SM1L15 model: axis +X through (y, z) = SM1L15_AXIS_YZ, off the origin; the external-thread shoulder is at
# x=SM1L15_SHOULDER_X, with the 0.125 in thread toward -X and the open end 1.525 in toward +X.
SM1L15_AXIS_YZ = (27.854, 33.711)
SM1L15_SHOULDER_X = -12.761
SM1L15_SHOULDER_TO_OPEN_END = 1.525 * INCH
SM1L15_THREAD_LENGTH = 0.125 * INCH
SM1L15_OUTER_DIAMETER = 1.20 * INCH
# SM1L10 model: axis +X through the origin, open end at x=0 and the 0.12 in external thread toward -X, ending
# at x=-1.15 in. Inside, the SM1 internal thread runs 1.00 in from the open end to an internal lip (a Ø24 mm
# bore) that the lens seats on; the SM1RR retaining ring (the second solid) is flush at the open end.
SM1L10_LENGTH = 1.15 * INCH
SM1L10_THREAD_LENGTH = 0.12 * INCH
SM1L10_SHOULDER_X = -(SM1L10_LENGTH - SM1L10_THREAD_LENGTH)
SM1L10_THREAD_DEPTH = 1.00 * INCH
SM1L10_OUTER_DIAMETER = 1.20 * INCH
SM1L10_THREAD_DIAMETER = 1.035 * INCH  # The external thread's major diameter; the model's is 26.28 mm.
SM1L10_LIP_DIAMETER = 24.0
SM1RR_THICKNESS = 0.08 * INCH
SM1RR_CLEAR_DIAMETER = 22.9  # Drawing; the vendor model's bore is 22.98 mm.
SM1D12_SHOULDER_Z = 0.080 * INCH  # External-thread shoulder above the thread end at z=0.
# The SM1D12's 10 leaves, from the vendor model: they span 0.76 mm before to 1.47 mm past the thread shoulder
# (2.23 mm thick), so their midplane is 0.355 mm past the shoulder, toward the far end. The vendor drawing
# does not locate them.
SM1D12_LEAF_MIDPLANE_FROM_SHOULDER = 0.355
XCRS40_SIDE_Z = -20.0  # Side faces of the XCRS40 base and carriage, on the side away from the micrometer.
VENDOR_CUT_EXTENT = 100.0  # Half-size of a cutter that spans a vendor model.
ACL2520U_A_PLANO_Y = 6.0  # Plano face; convex vertex at y=-6.0.
# FAS100 model: axis along +X through (y, z) = FAS100_AXIS_YZ, knob at -X, ball-tip apex at x=FAS100_TIP_X.
FAS100_AXIS_YZ = (1.583, -2.103)
FAS100_TIP_X = 22.013
# McMaster 92815A202 model: axis +Z through the origin, centered on its height, collar at +Z.
MCMASTER_92815A202_DIAMETER = 20.0
MCMASTER_92815A202_HEIGHT = 5.0
# Its bearing collar, from the model: the first 1.0 mm of the height, Ø11.6 mm; the knurled head is the rest.
MCMASTER_92815A202_COLLAR_DIAMETER = 11.6
MCMASTER_92815A202_COLLAR_HEIGHT = 1.0
# McMaster 8215K2 model: hemisphere on axis +Y through the origin, adhesive face at y=-height/2, apex toward
# +Y.
MCMASTER_8215K2_DIAMETER = 1.25 * INCH
# McMaster 93339A252 model: axis +Z through the origin, hex-socket end at z=11.99 mm, ball apex at z=-13.01
# mm; the Ø3 mm ball is a separate solid centered 1.5 mm inside its apex.
MCMASTER_93339A252_LENGTH = 25.0  # Overall, socket end to ball apex.
MCMASTER_93339A252_DIAMETER = 5.0
MCMASTER_93339A252_BALL_DIAMETER = 3.0
MCMASTER_93339A252_APEX_Z = -13.01
# McMaster 94459A797 model (inch-dimensioned): axis +Y through the origin, flange face at y=0.1525 in, tapered
# pilot end at y=-0.1125 in; Ø5 mm plain bore.
MCMASTER_94459A797_LENGTH = 0.265 * INCH
MCMASTER_94459A797_FLANGE_DIAMETER = 0.312 * INCH
MCMASTER_94459A797_FLANGE_Y = 0.1525 * INCH
MCMASTER_8215K2_HEIGHT = 0.625 * INCH
# Kozak TS250-80-2500 model: axis +X through the origin, ball center at x=0 (Ø3.969 mm ball, so the tip is at
# x=-KOZAK_TS250_BALL_RADIUS), plain Ø6.35 mm body to the end at x=61.516 mm, which has a hex-drive socket
# 2.286 mm deep.
KOZAK_TS250_BALL_RADIUS = 1.984
KOZAK_TS250_LENGTH = 2.5 * INCH
KOZAK_TS250_DIAMETER = 0.25 * INCH
KOZAK_TS250_END_X = 61.516
# Kozak KB250-80 model: axis +X through the origin, knurled Ø12.7 mm body from x=-1.538 to 9.892 mm. The open
# end (x=9.892) takes the screw end: a Ø6.35 bore to x=4.304, then a Ø3.94 pocket (over the hex socket) to
# x=-1.03.
KOZAK_KB250_OPEN_X = 9.892
KOZAK_KB250_BORE_BOTTOM_X = 4.304
KOZAK_KB250_LENGTH = 11.43
KOZAK_KB250_DIAMETER = 0.5 * INCH
# Its volume (mm³) and center of mass (on the axis, from the open end, mm), integrated once from the model:
# the knurl makes each integration take about a second. The center lies on the axis to 1e-6 mm.
KOZAK_KB250_VOLUME = 1017.71
KOZAK_KB250_CENTER_FROM_OPEN = 6.613
# Kozak TB250-80-625 model: axis +X through (y, z) = (94.65, 0) mm, off origin; flange face at x=-60.966 mm.
KOZAK_TB250_AXIS_Y = 94.65
KOZAK_TB250_FLANGE_X = -60.966
KOZAK_TB250_LENGTH = 0.625 * INCH
KOZAK_TB250_FLANGE_DIAMETER = 8.941
KOZAK_TB250_BARREL_DIAMETER = 7.938
KOZAK_TB250_FLANGE_THICKNESS = 0.254
# McMaster 8681N11 model: extrusion axis +X centered on the origin, outer corner at y=z=-3 in / 2, legs toward
# +y and +z.
MCMASTER_8681N11_LEG = 3.0 * INCH
MCMASTER_8681N11_THICKNESS = 0.25 * INCH
MCMASTER_8681N11_WIDTH = 33.274
# McMaster 8681N11 holes: Ø8.332 mm, centered across the leg, 0.75 and 2.25 in from the outer corner on each
# leg.
MCMASTER_8681N11_HOLE_DIAMETER = 8.332
MCMASTER_8681N11_HOLE_OFFSETS = (0.75 * INCH, 2.25 * INCH)
# McMaster 98164A527 model: axis +Z through the origin, bearing face at z=17.463 mm, tip at z=-17.463 mm.
MCMASTER_98164A527_LENGTH = 1.375 * INCH
MCMASTER_98164A527_HEAD_HEIGHT = 4.216
MCMASTER_98164A527_HEAD_DIAMETER = 13.87
MCMASTER_98164A527_HEAD_BASE_Z = 17.463
# McMaster 91555A101 model (#6 × 1/2 in pan-head wood screw, "simplified" STEP: the dropdown offers no "no
# threads" variant): axis +X through the origin, head at -X with its top at x=-8.385 mm and its seat at
# x=-6.302 mm (2.083 mm, 0.082 in), pointed tip at x=6.35 mm.
MCMASTER_91555A101_LENGTH = 0.5 * INCH  # Nominal: under the head.
MCMASTER_91555A101_HEAD_HEIGHT = 0.082 * INCH
MCMASTER_91555A101_HEAD_DIAMETER = 0.27 * INCH
MCMASTER_91555A101_SEAT_X = -6.302
# McMaster 90099A030 model: axis +Y through the origin, y=-5.556 mm at the seating face, nylon insert at +Y.
MCMASTER_90099A030_HEIGHT = 7 / 16 * INCH
# McMaster 96659A134 model: axis +Z through the origin, centered on its 1.664 mm thickness.
MCMASTER_96659A134_THICKNESS = 1.664
MCMASTER_96659A134_DIAMETER = 17.476
# McMaster 92290A228 (M5 × 12) and 92290A242 (M5 × 20) models, no threads: axis +Z through the origin,
# centered on the overall length (the nominal length plus the head), Ø8.5 mm head of 5 mm at +Z, Ø5 mm plain
# shank to -Z.
MCMASTER_92290A_HEAD_HEIGHT = 5.0
MCMASTER_92290A_HEAD_DIAMETER = 8.5
MCMASTER_92290A228_LENGTH = 12.0  # Nominal: under the head.
MCMASTER_92290A242_LENGTH = 20.0
MCMASTER_92290A265_LENGTH = 50.0  # The 92290A265 (M5 × 50) model has the same layout.
# McMaster 91116A350 model: axis +Z through the origin, centered on its 1.2 mm thickness; Ø15 mm OD.
MCMASTER_91116A350_THICKNESS = 1.2
MCMASTER_91116A350_DIAMETER = 15.0
# McMaster 93625A225 model (M5 nyloc nut, no threads): axis +Y through the origin, y from -2.5 to 2.5 mm,
# nylon insert at +Y; 8 mm across flats (along x), 9.11 mm across corners (along z); two solids (nut, insert).
MCMASTER_93625A225_HEIGHT = 5.0
# McMaster 93475A240 model: axis +Z through the origin, centered on its 1 mm thickness; Ø10 mm OD, Ø5.3 mm ID.
# A stand-in for ordinary M5 flat washers: the part itself is not in the BOM.
MCMASTER_93475A240_THICKNESS = 1.0
MCMASTER_93475A240_DIAMETER = 10.0
# Thorlabs DG10-600 model (ground-glass diffuser): a surface model (an open shell, no solid), axis +Z through
# the origin, centered on its thickness. Both edges carry a 0.2 mm × 45° bevel in the model (flat faces Ø25.0
# mm inside the Ø25.4 mm cylinder); the drawing does not dimension it. The two faces are not distinguished.
THORLABS_DG10_DIAMETER = 25.4
THORLABS_DG10_THICKNESS = 2.0
THORLABS_DG10_BEVEL = 0.2
LA1433_A_DIAMETER = 25.4
# The vendor model's 0.12 in; the drawing gives 3.1 ± 0.1 mm. With R77.3 it keeps the drawing's 2.0 mm edge
# thickness, and the object-side principal plane (thickness over the index) at the catalog 2.0 mm.
LA1433_A_CENTER_THICKNESS = 3.05
LA1433_A_RADIUS = 77.26  # Convex face, from the vendor model (drawing: R77.3).
# McMaster 91292A114 model (M3 × 12, no threads): axis +Z through the origin, centered on its 15 mm overall
# length (12 mm under the head plus the head), Ø5.5 mm head of 3 mm at +Z, Ø3 mm plain shank to -Z.
MCMASTER_91292A114_LENGTH = 12.0  # Nominal: under the head.
MCMASTER_91292A114_HEAD_HEIGHT = 3.0
# McMaster 91292A111 model (M3 × 6, no threads): the 91292A114 layout, centered on its 9 mm overall length.
MCMASTER_91292A111_LENGTH = 6.0  # Nominal: under the head.
MCMASTER_91292A111_HEAD_HEIGHT = 3.0
MCMASTER_91292A111_HEAD_DIAMETER = 5.5
# McMaster 91292A113 model (M3 × 10, no threads): the 91292A114 layout, centered on its 13 mm overall length.
MCMASTER_91292A113_LENGTH = 10.0  # Nominal: under the head.
MCMASTER_91292A113_HEAD_HEIGHT = 3.0
MCMASTER_91292A113_HEAD_DIAMETER = 5.5
# McMaster 92095A453 model (M2 × 6 button head, no threads): axis +Z through the origin, Ø2 mm plain shank
# from z=-3.0 mm to the head's bearing face at z=3.0 mm, Ø3.5 mm button head of 1.3 mm above it.
MCMASTER_92095A453_LENGTH = 6.0  # Nominal: under the head.
MCMASTER_92095A453_HEAD_HEIGHT = 1.3
MCMASTER_92095A453_HEAD_DIAMETER = 3.5
# McMaster 91545A410 model (M2 nylon washer): axis +Z through the origin, centered on its 0.4 mm thickness;
# Ø5.0 mm OD, Ø2.2 mm ID.
MCMASTER_91545A410_THICKNESS = 0.4
MCMASTER_91545A410_DIAMETER = 5.0
# McMaster 96990A132 (1.6 mm ID, Ø4), 96990A147 (2.5 mm ID, Ø5), and 96990A139 (2.0 mm ID, Ø5) metric
# press-fit drill bushings, 6 mm long: axis +Z through the origin, centered on the length, with the internal
# chamfer on the +Z end (the drill-entry end) and the press-in lead taper on the same end.
MCMASTER_96990A132_DIAMETER = 4.0
MCMASTER_96990A132_BORE = 1.6
MCMASTER_96990A147_DIAMETER = 5.0
MCMASTER_96990A147_BORE = 2.5
MCMASTER_96990A139_DIAMETER = 5.0
MCMASTER_96990A139_BORE = 2.0
MCMASTER_969_LENGTH = 6.0  # All three bushings.
# McMaster 97171A310 model (M3 × 0.5 brass flanged heat-set insert, no threads): axis +Y through the origin,
# the flange (underside at y=2.87 mm, face at 3.40 mm) toward +Y, the 5.74 mm knurled body toward -Y to
# y=-2.87 mm; 6.27 mm overall. The catalog gives Ø5.5 × 0.53 mm for the flange and 5.7 mm installed length.
MCMASTER_97171A310_FLANGE_Y = 2.87
MCMASTER_97171A310_FLANGE_DIAMETER = 5.538  # Measured on the model; the catalog gives Ø5.5 mm.
MCMASTER_97171A310_OVERALL = 6.27
# McMaster 92356A589 model (5/16"-18 × 1-1/4" square-neck carriage bolt, no threads): axis +Z through the
# origin, domed head at +Z, under-head face at z=13.64 mm, thread end at z=-18.11 mm; 0.32" square neck 0.19"
# long under the head.
MCMASTER_92356A589_UNDER_HEAD_Z = 13.64
MCMASTER_92356A589_LENGTH = 1.25 * INCH  # Under the head.
MCMASTER_92356A589_HEAD_HEIGHT = 0.176 * INCH
MCMASTER_92356A589_HEAD_DIAMETER = 0.719 * INCH
MCMASTER_92356A589_NECK_WIDTH = 0.32 * INCH
MCMASTER_92356A589_NECK_LENGTH = 0.19 * INCH
MCMASTER_92356A589_DIAMETER = 5 / 16 * INCH
# McMaster 95150A180 model (5/16"-18 flanged knurled-head thumb nut, no threads): axis +X through the origin,
# collar bearing face at x=5.159 mm, knurled head toward -X; 10.32 mm (13/32") overall, 5/8" head, 17/32"
# collar.
MCMASTER_95150A180_BEARING_X = 5.159
MCMASTER_95150A180_HEIGHT = 13 / 32 * INCH
MCMASTER_95150A180_HEAD_DIAMETER = 5 / 8 * INCH
# McMaster 91585A351 (Ø3 × 10 mm) and 91585A457 (Ø4 × 20 mm) dowel pins: axis +X through the origin, centered
# on the length; chamfered ends.
MCMASTER_91585A351_DIAMETER = 3.0
MCMASTER_91585A351_LENGTH = 10.0
MCMASTER_91585A457_DIAMETER = 4.0
MCMASTER_91585A457_LENGTH = 20.0
# McMaster 91828A211 model (M3 nut, no threads): axis +Z through the origin, centered on its 2.4 mm height;
# 5.5 mm across flats (along x), 6.326 mm across corners (along y).
MCMASTER_91828A211_HEIGHT = 2.4
# McMaster 97936A109 model (brad): axis +Z through the origin; the domed Ø2.54 mm head is at -Z, apex at
# -4.7625 mm, its underside at -3.8625 mm (head about 0.9 mm high, measured from the model; calipers on the
# in-hand brads give a Ø2.36 mm × 0.97 mm head, so the model is slightly large in diameter and low); Ø1.219 mm
# plain shank to a point at +4.7625 mm, 9.525 mm (3/8 in) overall.
MCMASTER_97936A109_LENGTH = 9.525
MCMASTER_97936A109_HEAD_HEIGHT = 0.9
# McMaster 91131A028 model: axis +Y through the origin; the female half's flat back is at y=-3.378 mm.
MCMASTER_91131A028_BACK_Y = -3.378
MCMASTER_91131A028_HEIGHT = 6.756
MCMASTER_91131A028_FEMALE_DIAMETER = 0.5 * INCH
MCMASTER_91131A028_MALE_DIAMETER = 7 / 16 * INCH


@cache
def vendor_step(filename: str) -> Compound:
    """Import a single-part vendor STEP file (millimeters), in the vendor's own coordinate frame.

    Callers place the result with a Location (`loc * model`, which returns a moved copy); the cached object
    must not be modified. The geometry comes from VENDOR_CACHE_DIR when the STEP file is unchanged since it
    was cached; only the solids and surfaces are kept, not the STEP file's names, colors, or structure.
    """
    source = VENDOR_CAD_DIR / filename
    stat = source.stat()
    return _cached_brep(
        f"{source.stem}.{stat.st_mtime_ns}.{stat.st_size}",
        f"{source.stem}.*.brep",
        lambda: import_step(source),
    )


def _cached_brep(name: str, stale_pattern: str, build: Callable[[], Compound]) -> Compound:
    """The geometry `build` returns, read from VENDOR_CACHE_DIR/<name>.brep if saved, else built and saved.

    Saving removes the entries matching stale_pattern, which an earlier version of this one left behind.
    """
    cached = VENDOR_CACHE_DIR / f"{name}.brep"
    if cached.is_file():
        try:
            return cast(Compound, import_brep(cached))
        except Exception:
            pass  # An unreadable cache entry is rebuilt.
    model = build()
    try:
        VENDOR_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        for stale in VENDOR_CACHE_DIR.glob(stale_pattern):
            stale.unlink(missing_ok=True)
        # Written beside its final name and renamed, so a process reading in parallel never sees half a file.
        handle, partial = tempfile.mkstemp(dir=VENDOR_CACHE_DIR, suffix=".partial")
        os.close(handle)
        export_brep(model, partial)
        os.replace(partial, cached)
        return cast(
            Compound, import_brep(cached)
        )  # The same geometry a later read gets, so a first run is no different.
    except OSError:
        return model  # The cache is an optimization; a read-only checkout still works.


def _moved(filename: str, loc: Location) -> Compound:
    return loc * vendor_step(filename)


@cache
def thorlabs_tr50_m() -> Compound:
    """Thorlabs TR50/M post with its M4 setscrew stud; axis +Z, post base at the origin."""
    return _moved("Thorlabs-TR50-M.step", Rot(X=90))


@cache
def thorlabs_smr1_m() -> Compound:
    """Thorlabs SMR1/M ring; optical axis +Y through the origin, faces at y=0 and y=thickness, post seat -Z.

    The text engraved in the y=0 face is filled.
    """
    return _filled_vendor_step("Thorlabs-SMR1-M.step", Rot(X=90))


def _filled_vendor_step(filename: str, loc: Location) -> Compound:
    """The vendor STEP file moved by loc, with its engraving filled (`_fill_engraving`).

    The fill is a slow boolean, so its result is cached beside the STEP geometry. The entry is keyed on the
    STEP file, loc, the engraving constants, and the fill's source, so changing any of them rebuilds it.
    """
    stat = (VENDOR_CAD_DIR / filename).stat()
    key = repr(
        (
            stat.st_mtime_ns,
            stat.st_size,
            [round(c, 6) for c in (*loc.position, *loc.orientation)],
            ENGRAVING_DEPTH,
            ENGRAVING_MAX_EXTENT,
            inspect.getsource(_fill_engraving),
        )
    )
    digest = hashlib.sha1(key.encode()).hexdigest()[:16]
    stem = Path(filename).stem
    return _cached_brep(
        f"filled-{stem}.{digest}",
        f"filled-{stem}.*.brep",
        lambda: _fill_engraving(_moved(filename, loc)),
    )


def _fill_engraving(model: Compound) -> Compound:
    """model with the text pockets in its largest flat -Y face filled flush, dropping the faces of the text.

    A pocket is an inner wire of that face less than ENGRAVING_MAX_EXTENT across; each is extruded to twice
    ENGRAVING_DEPTH, so the fill overlaps the material under the pocket floor, and fused in.
    """
    face_y = model.bounding_box().min.Y
    flat = [
        face
        for face in model.faces()
        if face.geom_type.name == "PLANE"
        and abs(face.bounding_box().min.Y - face_y) < 1e-4
        and abs(face.bounding_box().max.Y - face_y) < 1e-4
    ]
    pockets = [
        wire
        for wire in max(flat, key=lambda f: f.area).inner_wires()
        if max(wire.bounding_box().size.X, wire.bounding_box().size.Z) < ENGRAVING_MAX_EXTENT
    ]
    fills = [Solid.extrude(Face(wire), Vector(0, 2 * ENGRAVING_DEPTH, 0)) for wire in pockets]
    return Compound(model.fuse(*fills).clean().solids())


@cache
def thorlabs_sm1cp2m() -> Compound:
    """Thorlabs SM1CP2M end cap; axis +Y through the origin, flange seat face at y=0, thread toward +Y.

    The text engraved in the flat back face is filled, which drops its several hundred small faces.
    """
    return _filled_vendor_step("Thorlabs-SM1CP2M.step", Pos(0, -SM1CP2M_SEAT_Y, 0))


@cache
def thorlabs_sm1v05() -> tuple[Compound, Compound, Compound]:
    """Thorlabs SM1V05 as (body, SM1NT lock ring, lens retaining ring), each on axis +Y through the origin.

    The body has its sleeve (externally threaded) end at y=0 and its open end toward +Y. The two rings are
    positioned along the body in use, so each is returned with its sleeve-side face at y=0.
    """
    y, z = SM1V05_AXIS_YZ
    retaining_ring, lock_ring, body = sorted(
        vendor_step("Thorlabs-SM1V05.step").solids(), key=lambda s: s.volume
    )
    to_axis = Rot(Z=90) * Pos(0, -y, -z)
    return (
        Compound([to_axis * body]),
        Compound([to_axis * Pos(-SM1V05_LOCK_RING_X, 0, 0) * lock_ring]),
        Compound([to_axis * Pos(-SM1V05_RETAINING_RING_X, 0, 0) * retaining_ring]),
    )


@cache
def thorlabs_acl2520u_a() -> Compound:
    """Thorlabs ACL2520U-A condenser; axis +Y through the origin, plano face at y=0, convex vertex toward
    +Y."""
    return _moved("Thorlabs-ACL2520U-A.step", Pos(0, ACL2520U_A_PLANO_Y, 0) * Rot(Z=180))


@cache
def thorlabs_dg10() -> Solid:
    """Thorlabs DG10-600 ground-glass diffuser, nominal 2.0 mm thick, with its 0.2 mm edge bevels; axis +Y
    through the origin, one face at y=0 and the other at y=+2.0 mm.

    The vendor model is an open shell; it is sewn into a solid here. It does not say which face is ground.
    """
    shell = vendor_step("Thorlabs-DG10-600.step").shells()[0]
    return Rot(X=-90) * Pos(0, 0, THORLABS_DG10_THICKNESS / 2) * Solid(shell)


@cache
def thorlabs_sm1l03() -> Compound:
    """Thorlabs SM1L03 tube, without its retaining ring; axis +Y through the origin.

    The external-thread shoulder is at y=0, with the thread toward -Y and the open end toward +Y.
    """
    tube = max(vendor_step("Thorlabs-SM1L03.step").solids(), key=lambda s: s.volume)
    return Compound([Rot(Z=90) * Pos(-SM1L03_SHOULDER_X, 0, 0) * tube])


@cache
def thorlabs_sm1l15() -> Compound:
    """Thorlabs SM1L15 tube, without its retaining ring; axis +Y through the origin.

    The external-thread shoulder is at y=0, with the thread toward -Y and the open end toward +Y, as
    thorlabs_sm1l03. Two tubes join by threading one tube's external thread into the other's open end.
    """
    tube = max(vendor_step("Thorlabs-SM1L15.step").solids(), key=lambda s: s.volume)
    axis_yz = SM1L15_AXIS_YZ
    return Compound([Rot(Z=90) * Pos(-SM1L15_SHOULDER_X, -axis_yz[0], -axis_yz[1]) * tube])


@cache
def thorlabs_sm1l10() -> tuple[Compound, Compound]:
    """Thorlabs SM1L10 tube and its SM1RR retaining ring as (tube, ring), each on axis +Y through the origin.

    The external-thread shoulder is at y=0, with the thread toward -Y and the open end toward +Y, as
    thorlabs_sm1l03; the ring sits flush at the open end, as shipped. The lens seats on the internal lip at
    the thread end, SM1L10_THREAD_DEPTH from the open end, and the ring holds it from the open end.
    """
    solids = sorted(vendor_step("Thorlabs-SM1L10.step").solids(), key=lambda s: s.volume)
    ring, tube = solids
    to_frame = Rot(Z=90) * Pos(-SM1L10_SHOULDER_X, 0, 0)
    return Compound([to_frame * tube]), Compound([to_frame * ring])


@cache
def thorlabs_la1433_a() -> Compound:
    """Thorlabs LA1433-A Ø1 in plano-convex lens, f = 149.5 mm; axis +Y through the origin, the plano face at
    y=0 and the convex apex at y=LA1433_A_CENTER_THICKNESS."""
    model = vendor_step("Thorlabs-LA1433-A.step")
    return Compound(
        [Rot(X=-90) * Pos(0, 0, LA1433_A_CENTER_THICKNESS / 2) * solid for solid in model.solids()]
    )


@cache
def thorlabs_sm1d12() -> tuple[Compound, Compound]:
    """Thorlabs SM1D12 iris as (housing with leaves, actuating lever), sharing one frame.

    Axis +Y through the origin, external-thread shoulder at y=0, thread toward -Y, lever at +Z.

    The text on the housing's outer surface is not cut into it: the model splits that cylinder along the
    letters' outlines. Unifying faces of the same surface merges those splits away.
    """
    iris = _moved("Thorlabs-SM1D12.step", Rot(Y=180) * Rot(X=-90) * Pos(0, 0, -SM1D12_SHOULDER_Z)).clean()
    *rest, lever = sorted(iris.solids(), key=lambda s: s.bounding_box().max.Z)
    return Compound(rest), Compound([lever])


@cache
def thorlabs_sm1rc_m() -> Compound:
    """Thorlabs SM1RC/M split ring; axis +Y through the origin, faces at y=0 and y=thickness, post seat -Z.

    The M4 locking screw across the clamp split is at +Z. The text engraved in the y=0 face is filled.
    """
    return _filled_vendor_step("Thorlabs-SM1RC-M.step", Pos(0, SM1RC_M_THICKNESS, 0) * Rot(X=90))


@cache
def thorlabs_fas100() -> Compound:
    """Thorlabs FAS100 1/4 in-80 adjuster; ball-tip apex at the origin, axis +Z toward the knob."""
    y, z = FAS100_AXIS_YZ
    to_tip = Pos(-FAS100_TIP_X, -y, -z)
    return _moved("Thorlabs-FAS100.step", Rot(Y=90) * to_tip)


@cache
def thorlabs_fas100_parts() -> tuple[Compound, Compound, Compound]:
    """The thorlabs_fas100 frame split as (screw with ball tip, knob, index dimple), for coloring."""
    dimple, tip, screw, knob = sorted(thorlabs_fas100().solids(), key=lambda s: s.volume)
    return Compound([screw, tip]), Compound([knob]), Compound([dimple])


@cache
def cadenas_xcrs40_parts() -> tuple[Compound, Compound, Compound, Compound, Compound]:
    """The XCRS40 crossed-roller linear stage as (base, carriage with table, micrometer, base side plate,
    carriage lock knob), sharing one frame, for coloring.

    Unmodified vendor frame: X the travel axis with the micrometer toward +X, Y up from the base underside
    (y=0) to the table top (y=20 mm), Z across the table; the 40 x 40 mm table and base are centered on the
    origin in X and Z, and the micrometer is at (y, z) = (13, 28) mm. The slotted plate with its screws and
    the knob, both on the side away from the micrometer, are fused into the base and carriage in the vendor
    model; they are cut off at the side faces (z = -20 mm) and returned as separate solids.
    """
    solids = vendor_step("Cadenas-XCRS40.step").solids()
    micrometer = max(solids, key=lambda s: s.bounding_box().max.X)
    carriage = max((s for s in solids if s is not micrometer), key=lambda s: s.bounding_box().max.Y)
    base = next(s for s in solids if s is not micrometer and s is not carriage)
    beyond_side = box_between(
        -VENDOR_CUT_EXTENT, VENDOR_CUT_EXTENT, -1, VENDOR_CUT_EXTENT, -VENDOR_CUT_EXTENT, XCRS40_SIDE_Z
    )
    side_plate, lock_knob = intersect(base, beyond_side), intersect(carriage, beyond_side)
    return (
        Compound([base - beyond_side]),
        Compound([carriage - beyond_side]),
        Compound([micrometer]),
        side_plate,
        lock_knob,
    )


@cache
def alpha_cn40_40b() -> Compound:
    """Alpha CN40-40B pin-fin heatsink; axis +Y through the origin, base mounting face at y=0, pins toward
    -Y."""
    return _moved("Alpha-CN40-40B.step", Rot(Z=180))


@cache
def mcmaster_92815a202() -> Compound:
    """McMaster 92815A202 M5 low-profile knurled thumb nut (unthreaded model); axis +Z through the origin.

    The collar face is at z=0, bearing downward, with the knurled head toward +Z.
    """
    return _moved("McMaster-92815A202.step", Pos(0, 0, MCMASTER_92815A202_HEIGHT / 2) * Rot(X=180))


@cache
def mcmaster_92815a202_envelope() -> Compound:
    """Two plain cylinders that contain the 92815A202 thumb nut, in the frame of `mcmaster_92815a202`.

    For clearance checks: an exact distance to the knurled model costs over a second, and to this a few
    milliseconds. The envelope contains the model, so a clearance measured to it is never larger than the true
    one.
    """
    on_floor = (Align.CENTER, Align.CENTER, Align.MIN)
    collar = Cylinder(
        MCMASTER_92815A202_COLLAR_DIAMETER / 2, MCMASTER_92815A202_COLLAR_HEIGHT, align=on_floor
    )
    head_height = MCMASTER_92815A202_HEIGHT - MCMASTER_92815A202_COLLAR_HEIGHT
    head = Cylinder(MCMASTER_92815A202_DIAMETER / 2, head_height, align=on_floor)
    return cast(Compound, collar + Pos(0, 0, MCMASTER_92815A202_COLLAR_HEIGHT) * head)


@cache
def mcmaster_8215k2() -> Compound:
    """McMaster 8215K2 Sorbothane bumper, a hemisphere; axis +Z through the origin.

    The adhesive face is at z=0, with the dome hanging toward -Z.
    """
    return _moved("McMaster-8215K2.step", Pos(0, 0, -MCMASTER_8215K2_HEIGHT / 2) * Rot(X=-90))


@cache
def mcmaster_93339a252() -> Compound:
    """McMaster 93339A252 M5 × 25 ball-tip set screw (unthreaded model); axis +Z through the origin.

    The ball apex is at the origin, pointing +Z, with the screw body and its hex socket toward -Z.
    """
    return _moved("McMaster-93339A252.step", Pos(0, 0, MCMASTER_93339A252_APEX_Z) * Rot(X=180))


@cache
def mcmaster_94459a797() -> Compound:
    """McMaster 94459A797 M5 flanged heat-set insert (unthreaded model); axis +Z through the origin.

    The flange face is at z=0, with the knurled body and its tapered pilot end toward -Z.
    """
    return _moved("McMaster-94459A797.step", Pos(0, 0, -MCMASTER_94459A797_FLANGE_Y) * Rot(X=90))


@cache
def kozak_ts250_80_2500() -> tuple[Compound, Compound]:
    """Kozak TS250-80-2500 adjuster as (screw, ball tip); axis +Y through the origin, ball tip at y=0.

    The hex-drive end is at y=KOZAK_TS250_LENGTH.
    """
    to_tip = Pos(0, KOZAK_TS250_BALL_RADIUS, 0) * Rot(Z=90)
    ball, screw = sorted(vendor_step("Kozak-TS250-80-2500.step").solids(), key=lambda s: s.volume)
    return Compound([to_tip * screw]), Compound([to_tip * ball])


@cache
def kozak_tb250_80_625() -> Compound:
    """Kozak TB250-80-625 bushing; axis +Y through the origin, flange face at y=0, barrel toward +Y."""
    to_axis = Pos(KOZAK_TB250_AXIS_Y, -KOZAK_TB250_FLANGE_X, 0) * Rot(Z=90)
    return _moved("Kozak-TB250-80-625.step", to_axis)


@cache
def kozak_kb250_80() -> Compound:
    """Kozak KB250-80 knob; axis +Y through the origin, open (screw) end at y=0, outer end at y=11.43 mm."""
    return _moved("Kozak-KB250-80.step", Pos(0, KOZAK_KB250_OPEN_X, 0) * Rot(Z=-90))


@cache
def mcmaster_91131a028() -> tuple[Compound, Compound]:
    """McMaster 91131A028 spherical washer pair as (female half, male half); axis +Y through the origin.

    Nested as supplied, with the female half's flat back at y=0 and the male half's flat face at
    y=MCMASTER_91131A028_HEIGHT.
    """
    female, male = sorted(
        vendor_step("McMaster-91131A028.step").solids(), key=lambda s: s.bounding_box().min.Y
    )
    to_back = Pos(0, -MCMASTER_91131A028_BACK_Y, 0)
    return Compound([to_back * female]), Compound([to_back * male])


@cache
def mcmaster_8681n11() -> Compound:
    """McMaster 8681N11 3 in angle bracket; width along x centered on the origin, outer corner on the y and z
    axes.

    One leg lies along +y and the other along +z, both starting at the outer corner (y=z=0).
    """
    half = MCMASTER_8681N11_LEG / 2
    return _moved("McMaster-8681N11.step", Pos(0, half, half))


@cache
def mcmaster_98164a527() -> Compound:
    """McMaster 98164A527 5/16"-18 × 1-3/8" 316 stainless button-head screw (unthreaded model); axis +Z
    through the origin.

    The head's bearing face is at z=0, with the head toward +Z and the shank toward -Z.
    """
    return _moved("McMaster-98164A527.step", Pos(0, 0, -MCMASTER_98164A527_HEAD_BASE_Z))


@cache
def mcmaster_91555a101() -> Compound:
    """McMaster 91555A101 #6 × 1/2 in black-oxide pan-head wood screw (simplified model); axis +Z through
    the origin.

    The head's seat is at z=0, with the head toward +Z and the shank and tip toward -Z.
    """
    return _moved("McMaster-91555A101.step", Pos(0, 0, MCMASTER_91555A101_SEAT_X) * Rot(Y=90))


@cache
def mcmaster_90099a030() -> tuple[Compound, Compound]:
    """McMaster 90099A030 5/16"-18 heavy-profile locknut (unthreaded model) as (nut, nylon insert); axis +Z
    through the origin.

    The seating face is at z=0, with the nylon insert end toward +Z.
    """
    to_seat = Pos(0, 0, MCMASTER_90099A030_HEIGHT / 2) * Rot(X=90)
    insert, nut = sorted(vendor_step("McMaster-90099A030.step").solids(), key=lambda s: s.volume)
    return Compound([to_seat * nut]), Compound([to_seat * insert])


@cache
def mcmaster_96659a134() -> Compound:
    """McMaster 96659A134 5/16" SAE washer; axis +Z through the origin, one face at z=0, the other at
    +thickness."""
    return _moved("McMaster-96659A134.step", Pos(0, 0, MCMASTER_96659A134_THICKNESS / 2))


def _m5_socket_screw(filename: str, length: float) -> Compound:
    """A McMaster M5 socket head cap screw model: axis +Z, head bearing face at z=0, head toward -Z, shank to
    +Z."""
    return _moved(filename, Pos(0, 0, (length - MCMASTER_92290A_HEAD_HEIGHT) / 2) * Rot(X=180))


@cache
def mcmaster_92290a228() -> Compound:
    """McMaster 92290A228 M5 × 0.8 × 12 mm 316 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    return _m5_socket_screw("McMaster-92290A228.step", MCMASTER_92290A228_LENGTH)


@cache
def mcmaster_92290a242() -> Compound:
    """McMaster 92290A242 M5 × 0.8 × 20 mm 316 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    return _m5_socket_screw("McMaster-92290A242.step", MCMASTER_92290A242_LENGTH)


@cache
def mcmaster_93475a240() -> Compound:
    """McMaster 93475A240 M5 flat washer; axis +Z through the origin, one face at z=0, the other at
    +thickness."""
    return _moved("McMaster-93475A240.step", Pos(0, 0, MCMASTER_93475A240_THICKNESS / 2))


@cache
def mcmaster_91292a114() -> Compound:
    """McMaster 91292A114 M3 × 0.5 × 12 mm 18-8 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    shift = (MCMASTER_91292A114_LENGTH - MCMASTER_91292A114_HEAD_HEIGHT) / 2
    return _moved("McMaster-91292A114.step", Pos(0, 0, shift) * Rot(X=180))


@cache
def mcmaster_91292a113() -> Compound:
    """McMaster 91292A113 M3 × 0.5 × 10 mm 18-8 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    shift = (MCMASTER_91292A113_LENGTH - MCMASTER_91292A113_HEAD_HEIGHT) / 2
    return _moved("McMaster-91292A113.step", Pos(0, 0, shift) * Rot(X=180))


@cache
def mcmaster_91292a111() -> Compound:
    """McMaster 91292A111 M3 × 0.5 × 6 mm 18-8 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    shift = (MCMASTER_91292A111_LENGTH - MCMASTER_91292A111_HEAD_HEIGHT) / 2
    return _moved("McMaster-91292A111.step", Pos(0, 0, shift) * Rot(X=180))


@cache
def mcmaster_92095a453() -> Compound:
    """McMaster 92095A453 M2 × 0.4 × 6 mm 18-8 stainless button head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    return _moved("McMaster-92095A453.step", Pos(0, 0, MCMASTER_92095A453_LENGTH / 2) * Rot(X=180))


@cache
def mcmaster_91545a410() -> Compound:
    """McMaster 91545A410 M2 nylon washer; axis +Z through the origin, one face at z=0, the other at
    +thickness."""
    return _moved("McMaster-91545A410.step", Pos(0, 0, MCMASTER_91545A410_THICKNESS / 2))


def _drill_bushing(filename: str) -> Compound:
    return _moved(filename, Pos(0, 0, MCMASTER_969_LENGTH / 2))


@cache
def mcmaster_96990a132() -> Compound:
    """McMaster 96990A132 drill bushing (1.6 mm ID); axis +Z through the origin, from z=0 to 6 mm, internal
    chamfer at z=6 mm."""
    return _drill_bushing("McMaster-96990A132.step")


@cache
def mcmaster_96990a147() -> Compound:
    """McMaster 96990A147 drill bushing (2.5 mm ID); axis +Z through the origin, from z=0 to 6 mm, internal
    chamfer at z=6 mm."""
    return _drill_bushing("McMaster-96990A147.step")


@cache
def mcmaster_96990a139() -> Compound:
    """McMaster 96990A139 drill bushing (2.0 mm ID); axis +Z through the origin, from z=0 to 6 mm, internal
    chamfer at z=6 mm."""
    return _drill_bushing("McMaster-96990A139.step")


@cache
def mcmaster_97171a310() -> Compound:
    """McMaster 97171A310 M3 brass flanged heat-set insert; axis +Z through the origin, the flange's bearing
    face at z=0 with the flange toward +Z and the body toward -Z."""
    return _moved("McMaster-97171A310.step", Rot(X=90) * Pos(0, -MCMASTER_97171A310_FLANGE_Y, 0))


@cache
def mcmaster_92356a589() -> Compound:
    """McMaster 92356A589 5/16"-18 × 1-1/4" carriage bolt; axis +Z through the origin, under-head face at z=0,
    head toward -Z, thread toward +Z."""
    return _moved("McMaster-92356A589.step", Pos(0, 0, MCMASTER_92356A589_UNDER_HEAD_Z) * Rot(X=180))


@cache
def mcmaster_95150a180() -> Compound:
    """McMaster 95150A180 5/16"-18 flanged knurled-head thumb nut; axis +Z through the origin, collar bearing
    face at z=0, head toward +Z."""
    return _moved("McMaster-95150A180.step", Pos(0, 0, MCMASTER_95150A180_BEARING_X) * Rot(Y=90))


@cache
def mcmaster_97936a109() -> Compound:
    """McMaster 97936A109 3/8 in brass escutcheon pin (brad), untrimmed.

    Axis +Z through the origin, the head's underside at z=0 with the dome toward -Z and the shank, pointed at
    its end, toward +Z (the 91292A114 convention).
    """
    return _moved(
        "McMaster-97936A109.step", Pos(0, 0, MCMASTER_97936A109_LENGTH / 2 - MCMASTER_97936A109_HEAD_HEIGHT)
    )


@cache
def mcmaster_91585a351() -> Compound:
    """McMaster 91585A351 Ø3 × 10 mm 18-8 stainless dowel pin; axis +Z through the origin, centered on its
    length."""
    return _moved("McMaster-91585A351.step", Rot(Y=90))


@cache
def mcmaster_91585a457() -> Compound:
    """McMaster 91585A457 Ø4 × 20 mm 18-8 stainless dowel pin; axis +Z through the origin, centered on its
    length."""
    return _moved("McMaster-91585A457.step", Rot(Y=90))


@cache
def mcmaster_91828a211() -> Compound:
    """McMaster 91828A211 M3 × 0.5 hex nut (unthreaded model); axis +Z through the origin.

    One face is at z=0 and the other at +height; the flats are 5.5 mm apart along x, the corners along y.
    """
    return _moved("McMaster-91828A211.step", Pos(0, 0, MCMASTER_91828A211_HEIGHT / 2))


@cache
def mcmaster_92290a265() -> Compound:
    """McMaster 92290A265 M5 × 0.8 × 50 mm 316 stainless socket head screw (unthreaded model).

    Axis +Z through the origin, the head's bearing face at z=0 with the head toward -Z and the shank toward
    +Z.
    """
    return _m5_socket_screw("McMaster-92290A265.step", MCMASTER_92290A265_LENGTH)


@cache
def mcmaster_91116a350() -> Compound:
    """McMaster 91116A350 M5 oversized washer; axis +Z through the origin, one face at z=0, the other at
    +thickness."""
    return _moved("McMaster-91116A350.step", Pos(0, 0, MCMASTER_91116A350_THICKNESS / 2))


@cache
def mcmaster_93625a225() -> Compound:
    """McMaster 93625A225 M5 nylon-insert locknut (unthreaded model); axis +Z through the origin.

    One face is at z=0 and the other, with the nylon insert, at +height; the flats are 8 mm apart along x.
    """
    return _moved("McMaster-93625A225.step", Pos(0, 0, MCMASTER_93625A225_HEIGHT / 2) * Rot(X=90))


@cache
def m5_socket_screw(length: float) -> Compound:
    """An M5 socket head cap screw of the given length under the head, as the kit screws are modeled.

    The assortment kits have no vendor models, so this is the shortest McMaster M5 model (12, 20 or 50 mm) at
    least that long, with its shank cut to length. Axis +Z through the origin, the head's bearing face at z=0
    with the head toward -Z and the shank toward +Z.
    """
    models = (
        (MCMASTER_92290A228_LENGTH, mcmaster_92290a228),
        (MCMASTER_92290A242_LENGTH, mcmaster_92290a242),
        (MCMASTER_92290A265_LENGTH, mcmaster_92290a265),
    )
    model_length, model = next(((n, m) for n, m in models if length <= n), (None, None))
    if model is None:
        raise ValueError(f"No M5 screw model reaches {length} mm")
    if length == model_length:
        return model()
    size = 2 * MCMASTER_92290A_HEAD_DIAMETER
    return model() - Pos(0, 0, length + size / 2) * Box(size, size, size)
