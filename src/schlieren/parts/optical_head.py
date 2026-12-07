"""The tabletop optical head: the frame with the source and imaging fixtures placed on their rails.

An assembly of the other part models, for viewing and for checks that no single part model can make: that the
fixtures keep clear of each other and of the rails, and that the optical conjugates fall where the design puts
them. Nothing is printed here and nothing is exported.

Fixture stations along the rails are setup values, not design dimensions: the slit and the cutoff are slid
along their rails to focus the system. They are exposed as parameters of `OpticalHeadParameters`.

Coordinates are the pivot frame (the frame model's). Each fixture is built in its own rail frame, with
the rail top at z=0 and the rail's pivot axis at the origin, then moved onto its rail by
`FrameParameters.rail_location`. Rail stations are y in the rail frame, negative aft of the pivot.
"""

from dataclasses import dataclass, field
from math import pi

from build123d import Compound, Pos, Shape

from schlieren.cad import assembly, place, recolored
from schlieren.palette import PRINTED_BLACK_PLA, PRINTED_COLORS
from schlieren.parts.camera_support import (
    LENS_TO_SPLIT_RING,
    CameraSupportParameters,
    build_camera_support_assembly,
)
from schlieren.parts.carriage import CarriageParameters, build_carriage, support_location
from schlieren.parts.field_lens import FieldLensParameters, build_field_lens_station
from schlieren.parts.frame import FrameParameters, build_frame_assembly
from schlieren.parts.light_source import (
    GREEN,
    LEDBoard,
    LightSourceParameters,
    build_light_source_assembly,
)
from schlieren.parts.slit_stage import SlitStageParameters, build_slit_stage_assembly, head_location
from schlieren.standards import IMAGING_SIDE, SOURCE_SIDE

# The part of the camera support's stand-alone model that exists only to stand it alone; the head has the
# frame's rails.
STAND_ALONE_RAIL_LABEL = "Rail"


@dataclass(frozen=True)
class OpticalHeadParameters:
    frame: FrameParameters = field(default_factory=FrameParameters)
    slit: SlitStageParameters = field(default_factory=SlitStageParameters)
    light_source: LightSourceParameters = field(default_factory=LightSourceParameters)
    carriage: CarriageParameters = field(default_factory=CarriageParameters)
    camera: CameraSupportParameters = field(default_factory=CameraSupportParameters)
    board: LEDBoard = GREEN
    # The field lens station ahead of the slit. False leaves it out, to run the apparatus without it.
    field_lens: bool = True

    # Setup values. Station is y along the rail from its pivot, so negative.
    slit_station: float = (
        -150.0
    )  # Slit blade plane. Its post shoe clears the yaw strap, 90 mm aft of the pivot.
    cutoff_stagger: float = 0.0  # Cutoff cassette front face ahead (+) of the slit blade plane.

    @property
    def slit_post_station(self) -> float:
        """The slit post: the blade plane is the head frame's origin, aft of the post."""
        return self.slit_station - head_location(self.slit).position.Y

    @property
    def field_lens_parameters(self) -> FieldLensParameters:
        return FieldLensParameters(stage=self.slit)

    @property
    def field_lens_post_station(self) -> float:
        """The field lens post, ahead of the slit blade plane toward the mirror."""
        return self.slit_station + self.field_lens_parameters.post_y

    @property
    def light_source_origin_station(self) -> float:
        """The LED-side SMR1/M face, u=0 in the light source model, so that the condenser's convex vertex is
        `lens_to_slit` aft of the slit blade plane."""
        ls = self.light_source
        engagement = ls.focus_engagement(self.board)
        vertex_u = ls.open_end_u(engagement) - ls.lens_vertex_inside_open_end
        return self.slit_station - ls.lens_to_slit - vertex_u

    @property
    def light_source_post_station(self) -> float:
        return self.light_source_origin_station + self.light_source.smr1_thickness / 2

    @property
    def cutoff_plane_station(self) -> float:
        """The cassette's front, media-bearing face."""
        return self.slit_station + self.cutoff_stagger

    @property
    def cutoff_post_station(self) -> float:
        """The cutoff post. In the carriage's frame the cassette front lies cassette_thickness above the datum
        pins' contact plane; rail +y is local +z, and the post is aft of the plate back."""
        c = self.carriage
        cassette_front = c.plate_thickness + c.datum_projection + c.cassette_thickness
        return self.cutoff_plane_station - (cassette_front - c.post_axis_z)

    @property
    def phone_back_station(self) -> float:
        """The back of the phone, the camera support model's y=0, on the imaging rail."""
        return self.cutoff_post_station - self.phone_back_to_cutoff_post

    @property
    def phone_back_to_cutoff_post(self) -> float:
        """Along the rail, from the back of the phone to the cutoff post axis: the lens front, the assumed
        gap to the split ring's rear face, and half the ring."""
        return self.camera.lens_length + LENS_TO_SPLIT_RING + self.carriage.ring_thickness / 2

    def validate(self) -> None:
        self.frame.validate()
        self.light_source.validate()
        self.slit.validate()
        if self.field_lens:
            self.field_lens_parameters.validate()
        self.carriage.validate()
        self.camera.validate()
        rail_rear = -(self.frame.rail_front_setback + self.frame.rail_length)
        for name, station in (
            ("light source post", self.light_source_post_station),
            ("cutoff post", self.cutoff_post_station),
            ("slit post", self.slit_post_station),
        ):
            if not rail_rear < station < -self.frame.rail_front_setback:
                raise ValueError(f"The {name} must stand on its rail")
        if self.field_lens and not self.field_lens_post_station < -self.frame.rail_front_setback:
            raise ValueError("The field lens post must stand on its rail")


def build_source_fixtures(h: OpticalHeadParameters, rotation: float = 0.0) -> Compound:
    """Light source, slit head, and field lens station (unless h leaves it out) in the source rail frame;
    rotation is the slit's, in degrees."""
    light_source = build_light_source_assembly(h.light_source, h.board, side_screws=True)
    slit_head = build_slit_stage_assembly(h.slit, rotation, side_screws=True)
    fixtures = [
        place(Pos(0, h.light_source_origin_station, 0), light_source),
        place(Pos(0, h.slit_post_station, 0), slit_head),
    ]
    if h.field_lens:
        station = build_field_lens_station(h.field_lens_parameters, side_screws=True)
        fixtures.append(place(Pos(0, h.slit_station, 0), station))
    return assembly("Source rail fixtures", fixtures)


def build_imaging_fixtures(h: OpticalHeadParameters) -> Compound:
    """Lens cradle, phone, phone rest, and cutoff carriage in the imaging rail frame."""
    camera = build_camera_support_assembly(h.camera, side_screws=True)
    support = assembly(
        camera.label, [child for child in camera.children if child.label != STAND_ALONE_RAIL_LABEL]
    )
    carriage = build_carriage(
        h.carriage, include_support=True, include_hardware=True, side_screws=True, include_cassette=True
    )
    on_post = Pos(0, h.cutoff_post_station, 0) * support_location(h.carriage).inverse()
    return assembly(
        "Imaging rail fixtures",
        [place(Pos(0, h.phone_back_station, 0), support), place(on_post, carriage)],
    )


def build_optical_head(
    h: OpticalHeadParameters | None = None,
    left_yaw: float = 0.0,
    right_yaw: float = 0.0,
    slit_rotation: float = 0.0,
    printed_color: tuple | None = PRINTED_BLACK_PLA,
) -> Shape:
    """The frame with each rail's fixtures on it, rails yawed outward from nominal by the given degrees.

    The printed parts are shown in printed_color, the filament they are printed in, in place of the hues that
    tell them apart in the part models; None keeps those.
    """
    h = h or OpticalHeadParameters()
    h.validate()
    return assemble_optical_head(
        h,
        build_source_fixtures(h, slit_rotation),
        build_imaging_fixtures(h),
        left_yaw,
        right_yaw,
        printed_color,
    )


def assemble_optical_head(
    h: OpticalHeadParameters,
    source: Compound,
    imaging: Compound,
    left_yaw: float = 0.0,
    right_yaw: float = 0.0,
    printed_color: tuple | None = PRINTED_BLACK_PLA,
) -> Shape:
    """The head from fixture groups already built (`build_source_fixtures`, `build_imaging_fixtures`).

    The groups are copied, not modified, so a caller that also wants them in their rail frames can build
    each once and share it.
    """
    frame = build_frame_assembly(h.frame, left_yaw, right_yaw)
    yaw = {SOURCE_SIDE: left_yaw, IMAGING_SIDE: right_yaw}
    fixtures = [(source, SOURCE_SIDE), (imaging, IMAGING_SIDE)]
    children = [frame]
    for group, side in fixtures:
        children.append(place(h.frame.rail_location(side, yaw[side] * pi / 180), group))
    head = assembly("Tabletop optical head", children)
    if printed_color is None:
        return head
    return recolored(head, dict.fromkeys(PRINTED_COLORS, printed_color))
