# Portable Single-Mirror Schlieren Apparatus

**Design Description**

Revision: Nov 21, 2026

This document describes the design of the apparatus, and is maintained authoritatively as Markdown fragments
in the project repo on GitHub at <https://github.com/fritzm/schlieren/tree/main/docs/design>.  It serves as
durable context for AI assistants to reason about the design, as well as being a human-readable guide.

## Conventions

- The design described here is the baseline. Unless marked otherwise, dimensions, parts, and methods are
  settled.
- **Provisional** marks a design area, dimension, or method that is still open or evolving, typically pending
  a physical fit check, measurement, or further design. Provisional areas are rolled up with next steps in the
  final section.
- Measured values, manufacturer specifications, and calculated values are identified as such where the
  distinction matters; a measured value takes precedence over a catalog value.
- Quantities, vendors, procurement state, and the CAD state of printed parts are recorded in the associated
  BOM at (`bom/bom.csv`), not here.

## 1. Project context and design constraints

The apparatus is a portable, single-mirror schlieren system intended initially for several days of
vacation/travel use in a location with a large room and a substantial tabletop. It should remain useful
afterward as a bench-top laboratory instrument.

The complete system should pack into a standard airline rolling suitcase. Plan around the ordinary 50 lb / 23
kg checked-bag target.

The design is cost-conscious rather than constrained to a fixed dollar ceiling. Commodity 2020 extrusion,
Baltic-birch plywood, standard fasteners, and printed PLA are preferred where they are adequate. Commercial
optomechanics are used where they materially simplify alignment or provide precision that would otherwise be
troublesome.

### 1.1 Fabrication envelope

Near-term 3D printing is PLA only. Critical optical heights and precision datums should be established by
metal posts, optical hardware, shim stock, mechanical stops, or adjustment mechanisms rather than relying
solely on as-printed PLA dimensions.

The following are out of scope:

- custom machined parts requiring a mill or lathe;
- cutting stainless-steel stock or sheet to custom shape or length.

Use off-the-shelf metal parts, vendor-supplied finished dimensions, plywood, thin foil, or printed PLA.
Drilling and tapping of aluminum parts is within scope.

## 2. Overview and optical layout

The apparatus consists of two main physical assemblies:

1. a tabletop optical head; and
2. a separate mirror cell, normally tripod-mounted approximately 3.2 m away.

The tabletop optical head uses two independently adjustable aluminum extrusion rails mounted to a common front
pivot plate. The rails diverge slightly away from the mirror-facing end so that each rail defines its own
optical axis:

- Source rail: carries the illumination system directed toward the mirror;
- Imaging rail: carries the cutoff and camera system for the return beam.

The source rail contains, in optical order:

1. light source (with interchangeable threaded LED modules, condenser lens, and adjustable iris);
2. adjustable slit fixture;
3. field lens.

The slit is the effective optical source, with the LED illuminating it through the condenser and iris. Because
the slit is long, a field lens just beyond it aims the light from every slit point at the mirror's center.
Each slit point's cone thus fills the mirror causing the mirror to be uniformly illuminated.

The mirror returns a real image of the source slit to the imaging rail. Refractive-index gradients in the test
region near the mirror deflect portions of this return beam relative to the cutoff, producing schlieren
contrast.

The imaging rail contains, in optical order:

1. cutoff carriage at the returned slit-image plane;
2. telephoto lens in adjustable cradle;
3. iPhone attached to lens, with additional rail support.

### 2.1 Coordinate frames

Optical head CAD uses three coordinate frames with common senses:

- $+y$ forward, toward the mirror;
- $+x$ to the right when looking down from above with the mirror ahead;
- $+z$ up, with the rail top at $z = 0$.

These frames are right-handed and differ only in where their $y$ axes lie:

- pivot frame: $y$ along the centerline of the front pivot plate, with the origin at the midpoint of its aft
  edge;
- source rail frame: $y$ along the source rail centerline;
- imaging rail frame: $y$ along the imaging rail centerline.

Each rail frame yaws with its rail.  Its origin is on the rail top at the rail's pivot axis; a fixture is
described with its own rail station at $y = 0$. In a rail frame the optical axis is colinear with the rail at
$x = 0$ and constant $z$-height.  Pitch, yaw, and roll in a rail frame are rotations about $x$, $z$, and $y$
respectively. A rotating fixture may define a local frame, stated where it is used.

The common optical axis $z$-height is 72.35 mm above the top surface of the coaxial 2020 extrusion,
established by commercial optomechanics to simplify alignment.  The stack-up is:

<table style="border-collapse: collapse; border: none; margin-left: 2em; line-height: 1.4;">
<tr><td style="text-align: right; padding: 0 1em 0 0.6em; border: none;">0.254 mm</td><td style="padding: 0; border: none;">steel datum shim on rail (bridges the rail top channel)</td></tr>
<tr><td style="text-align: right; padding: 0 1em 0 0.6em; border: none;">50.000 mm</td><td style="padding: 0; border: none;">Thorlabs TR50/M post</td></tr>
<tr><td style="text-align: right; padding: 0 1em 0.5em 0.6em; border: none;">22.098 mm</td><td style="padding: 0 0 0.5em; border: none;">various Thorlabs SM1 metric fixed mounts</td></tr>
<tr><td style="text-align: right; padding: 0.5em 1em 0 0.6em; border: none; border-top: 1px solid currentColor;">72.352 mm</td><td style="padding: 0.5em 0 0; border: none; border-top: 1px solid currentColor;"></td></tr>
</table>

For optical prescriptions and analysis, conventional sequential ray-tracing coordinates are used instead
of CAD coordinates:

- $s$: distance along the nominal propagation direction, increasing through each unfolded optical path
- $y$: transverse ray height, measured from the local optical axis
- $u$: paraxial ray inclination, $u = dy/ds$

### 2.2 Source illumination

The slit is the effective light source for the schlieren system. The source optics light the slit and
direct the light from every point along it across the same area of the mirror.

Two imaging relationships share the same light path:

- **Field conjugates.** The condenser forms a magnified image of the LED emitter at the slit. Each point
  along the slit receives a cone of light from the corresponding point on the emitter. The iris limits
  the angular extent of that cone.
- **Pupil conjugates.** The field lens just beyond the slit images the iris onto the mirror. It redirects
  the cones from the different slit points so that each fills the same disk, sized to the mirror.

The distinction between field and pupil planes is also central to Köhler illumination. In a Köhler
microscope illuminator, the source is imaged into a pupil plane, so different points on the source
illuminate the specimen from different angles. Here, the emitter is imaged at the slit, where its
structure can affect brightness along the slit. Light from each slit point spreads across the same
mirror footprint, whose size is set by the iris image.

<p align="center">
  <img src="figures/illumination-unfolded.svg" width="760" style="max-width: 100%"
       alt="Unfolded source illumination: an emitter about 1.5 mm across sits 14.91 mm from the plano face of
       the ACL2520U-A condenser, which images it at 6.9 times magnification onto the source slit 159 mm past
       its convex vertex; the SM1D12 iris, set to 10 mm, lies 149.6 mm before the slit; past the slit the
       LA1433-A field lens turns every slit point's cone so that all of them fill the same disk on the mirror
       3200 mm away, the iris imaged at 20.3 times, while without the lens the lit end's chief ray would land
       22 h off center">
  <br>
  <em>Fig. 1. Unfolded source illumination in a section along the slit. Teal rays trace the on-axis emitter
      point, and amber rays trace the emitter edges to their corresponding points on the slit. The dashed
      line shows where the chief ray from the lit end of the slit would go without the field lens. Axial and
      transverse scales match from the LED to the field lens. The span to the mirror and the downstream
      cones are drawn schematically.</em>
</p>

The table gives the optical prescription along the unfolded path, with the slit at $s = 0$.

| Element                          | $s$ (mm)                        | Value                                     | Basis                                                                                                                                  |
| -------------------------------- | ------------------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Emitter (apparent, through dome) | −185.9                          | ≈ 1.5 mm (green)                          | Estimate: ~1 mm die scaled from the OSRAM outline × 1.4–1.5 dome; white 519A phosphor size not recorded                               |
| ACL2520U-A condenser             | plano face −171.0; H −162.9; H′ −159.0 | EFL 20.1, BFL 12.0, NA 0.60, CA > 22.5; 14.91 mm from the emitter (13–17 usable) | Catalog; H at EFL − BFL = 8.1 mm inside the plano face, H′ at the convex vertex; gap calculated as the optimum for 159 mm vertex to slit |
| SM1D12 iris leaves               | −149.6                          | Ø1–12 range; ≈ Ø10.0 set                  | Catalog range; position from the stack (light source section); setting calculated below                                               |
| Source slit                      | 0                               | 0.10–0.30 mm wide                         | Setup value: 159 mm from the condenser's convex vertex (`LightSourceParameters.lens_to_slit`)                                          |
| LA1433-A field lens              | plano face ≈ 5.3; H ≈ 7.3; H′ ≈ 8.4 | Ø1 in, f 149.5, BFL 147.5             | Catalog; H at f − BFL = 2.0 mm inside the plano face (the drawing's 3.1 mm center thickness over the index of 1.52 agrees), H′ at the convex vertex |
| Mirror                           | 3200                            | Ø203; ±1.82° from the slit                | Catalog D203F1600; slit at its center of curvature                                                                                     |

Its first-order properties, all calculated:

| Quantity                       | Value                                                     | Basis                                                                                   |
| ------------------------------ | --------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Condenser conjugates           | 23.01 mm from H to the emitter, 159 mm from H′ to the slit; m ≈ 6.9 | Thin-lens equation, from the principal planes                                 |
| Lit length on the slit         | ≈ 10.4 mm bright; shoulder to ±7.8 mm                     | 1.5 mm × m; shoulder measured and scaled by the model (`LightSourceParameters.lit_half_length`) |
| Cone at each slit point        | ±1.91° (NA 0.033)                                         | D = 2 · L · tan θ at the iris setting, L = 149.6 mm                                      |
| Cone at the mirror             | ±1.82° (NA 0.032), just filling it                        | The field lens converges each cone by about 5 %                                         |
| Cone from each emitter point   | ±13° (NA 0.23)                                            | m × the slit-side NA; within the condenser's NA 0.60                                    |
| Iris image on the mirror       | ×20.3: the Ø10.0 mm iris becomes Ø203 mm                  | Field lens conjugates, about 157 mm from H to the iris and 3192 mm from H′ to the mirror |
| Chief rays at the mirror       | within 0.1 mm of its center from any point of the lit slit; about 22 h off center without the lens | Paraxial (`FieldLensParameters.chief_ray_shift`)                |
| Slit as seen from the mirror   | virtual image ×1.05, about 0.4 mm behind the slit         | The slit lies inside the field lens's focal length                                      |

**Cone.** At 3200 mm, the mirror subtends a half-angle of approximately:

$$
\theta=\tan^{-1}(101.5/3200)\approx1.82^\circ
$$

The intended illumination cone is approximately ±1.82° (the mirror's half-angle, just filling it) to ±2.0°,
corresponding to approximately NA = 0.032–0.035 in air. Slight mirror overfill is preferred to underfill. The
mirror's approximately f/7.9 focal ratio should not be confused with this cone: the source operates near 2f,
at approximately the mirror's center of curvature.

**Source imaging.** The condenser images the emitter onto the slit at about 6.9×. The LED image should cover
the illuminated slit length; the domes enlarge the apparent emitters by about 1.4–1.5×. The image's brightest
portion is about 10.4 mm long, as calculated, with a weaker shoulder that extends to about ±7.8 mm, measured
on the wall image and scaled by the model to the present magnification. The clearances of the slit head and
field lens use that extent. The condenser's short focal length gives this magnification within the 159 mm
throw.

Using the ACL2520U-A catalog values and 159 mm from the convex vertex to the slit, the optimum
emitter-to-plano-face gap is about 14.9 mm. The optimum moves only about 0.5–0.8 mm for 30 mm of slit position
either way. Defocus in either direction underfills the ±1.82° cone: iris-edge rays then trace back beyond the
emitter edge, darkening the mirror edge and shortening the uniformly lit slit length. With the LED at the
condenser focus (12 mm, collimated) the emitter cannot fill the cone even at the slit center. The focus range
and the focusing procedure are in the light source section.

**Aperture stop.** The SM1D12 iris sits in the converging space just past the condenser and limits every
emitter point's bundle alike, so it sets the cone angle at every slit point: each emitter point sends a cone
of about ±13° into the lens, and its image point receives a cone of about ±1.9°. The iris setting, about
Ø10.0 mm, is the cone of ±1.91° at the slit that the field lens converges onto the mirror's ±1.82° from every
point of the lit slit. Equivalently, the field lens images the iris onto the mirror at about 20.3×, so the
Ø10.0 mm opening becomes the mirror's Ø203 mm.

**Pupil imaging.** A slit point's cone is centered on the chief ray from the center of the iris to that point,
not on the mirror. The iris leaves are about 150 mm behind the slit (the 159 mm from the lens's convex vertex
less the 9.4 mm to the leaves) and the mirror 3200 mm ahead of it, so for a point a distance h along the slit
the chief ray is tilted by about h/150, and the cone's footprint on the mirror is displaced by about
h (1 + 3200/150) ≈ 22 h: 116 mm at the end of the brightest portion of the slit (h = 5.2 mm) and 176 mm at the
edge of the shoulder (h = 7.8 mm), more than the mirror's 101.5 mm radius. Each slit point lights a
mirror-sized disk, but the disks' centers are spread along the slit, so without a correction the illumination
falls along the slit to about 55 % of its central value at the mirror's edge. A field lens just ahead of the
slit removes the spread: it images the iris onto the mirror, which aims every chief ray at the mirror's
center, so the cones from all slit points overlap there. Every mirror point is then lit by the whole slit,
which the schlieren relay relies on.

The lens is the Thorlabs LA1433-A (f = 149.5 mm), and the slit's distance from the condenser is chosen for it.
With the lens at its station just ahead of the slit, its focal length images onto the mirror an iris about 157
mm behind its object-side principal plane, which puts the iris leaves about 150 mm behind the slit. The
condenser's conjugates follow from that distance, and in turn the gap that focuses the emitter on the slit.
Every cone then centers on the mirror (paraxially, within 0.1 mm, from any point of the lit slit). A lens
ahead of the slit leaves the condenser's conjugates, the lit length, and the focus of the LED image on the
slit unchanged. It converges each cone by about 5 %, which is why the iris is set for ±1.91° at the slit. The
slit lies inside the lens's focal length, so the mirror sees a virtual slit image about 5 % larger than the
slit and about 0.4 mm behind it, and the returned slit image at the cutoff is that much larger.

**Choice of conjugates.** Moving the LED re-establishes the conjugates with the same lens: the slit moves to
stay in focus and the iris is resized to keep the cone that fills the mirror. The lit length is the apparent
emitter (≈ 1.5 mm) times m, and the flux through the slit scales with it:

| Gap      | m     | Vertex to slit | Iris needed (D = 2 L tan θ, θ = 1.82–2.0°) | Lit length | Result                                                                                                                                                                                                  |
| -------- | ----- | -------------- | ------------------------------------------ | ---------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 14 mm    | 10.1× | ≈ 222 mm       | ≈ 13.5–15 mm                               | ≈ 15 mm    | Iris cannot open far enough (12 mm maximum); image longer than the 10 mm needed                                                                                                                         |
| 14.91 mm | 6.9×  | ≈ 159 mm       | 9.5–10.4 mm                                | ≈ 10.4 mm  | Design point; the slit distance the field lens needs, and the image covers the lit length (green)                                                                                                       |
| 16 mm    | 5.0×  | ≈ 121 mm       | ≈ 7–8 mm                                   | ≈ 7.5 mm   | About 25% less light through the slit; the iris is then about 112 mm from the slit, so the field lens (matched to about 150 mm) leaves the lit end's cone about 39 mm off the mirror's center; a lens of about 115 mm would center it |

**Sensitivities.** The illumination tolerates the following, all calculated:

| Change                                              | Effect at the mirror                                                                                                               |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Field lens decentered by δ                          | the whole illumination shifts by about 21 δ                                                                                        |
| Field lens moved 2 mm along the axis                | the footprint from the end of the brightest portion moves about 1.4 mm (about 2.1 mm from the shoulder's edge)                    |
| Iris opened from Ø10.0 mm to its Ø12 mm maximum     | each footprint's edge moves out about 20 mm, enough for a lens error of about 1 mm                                                |
| Slit width changed by Δw                            | the slit center moves Δw/2, as only the movable blade moves; with the field lens the beam stays centered, and without it the beam would move about 22 × Δw/2, about 1 mm for 0.1 mm |

No recentering is needed after a width change; the cutoff is readjusted for any width change in any case.

**Beam envelope.** The beam on the source side of the slit lies between the iris aperture (about Ø10 mm) and
the lit slit length (to ±7.8 mm), so it is about Ø16 mm over the whole baffle, with the ±2° cone about the
chief ray inside that envelope. The beam at the field lens is about 17 mm long.

**Provisional:** the lens's position and the iris setting rest on the iris-to-slit distance of about 150 mm,
which is calculated from the stack and not measured; both are to be confirmed from a flat-field photograph of
the mirror illumination with the lens in place and removed.

### 2.3 Schlieren relay

The mirror returns a real image of the source slit to the imaging rail, and that image defines the cutoff
plane. Refractive-index gradients in the test region near the mirror deflect light, moving its share of the
slit image relative to the cutoff, which turns the deflection into brightness. The slit and the cutoff are the
relay's field planes, and the mirror is its aperture stop and pupil, filled by the image of the iris. In the
camera imaging the roles exchange: the mirror is the field and the slit image the pupil.

<p align="center">
  <img src="figures/relay-unfolded.svg" width="760" style="max-width: 100%"
       alt="Unfolded schlieren relay: the cone from the slit center fills the mirror, drawn as a lens of focal
       length 1600 mm and diameter 203 mm 3200 mm from the slit, and converges to the slit image at the
       cutoff 3200 mm beyond; the test region appears on both sides of the mirror, crossed on the outgoing and
       return passes, where a ray deflected by epsilon in each pass reaches the cutoff displaced by delta; an
       inset shows the slit image face on, the knife edge leaving the unobstructed width a, and the deflected
       image displaced by delta">
  <br>
  <em>Fig. 2. Schlieren relay unfolded, with the mirror drawn as a lens of its focal length, in the section
      across the slit. Not to scale: the slit width, the cone angle, and the deflections are exaggerated.
      Teal: the cone from the slit center and one of its rays; red: that ray deflected by ε in each pass
      through the test region. Inset: the cutoff plane face on</em>
</p>

The prescription, unfolded from the slit at $s = 0$:

| Element                          | $s$ (mm)                  | Value                                                                          | Basis                                                        |
| -------------------------------- | ------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------ |
| Source slit                      | 0                         | 0.10–0.30 mm wide; lit ≈ 10.4 mm, shoulder to ±7.8 mm                          | Working widths; lit length from the source illumination      |
| Slit seen through the field lens | ≈ −0.4                    | virtual, ×1.05                                                                 | Calculated (source illumination)                             |
| Test region                      | just short of 3200, and just past it on the return | near the mirror, crossed on the way out and back       | —                                                            |
| Skyoptikst D203F1600 mirror      | 3200                      | Ø203 mm; f 1600 mm (f/7.9); spherical; radius of curvature R ≈ 3200 mm         | Catalog; R is the nominal operating distance                 |
| Cutoff                           | ≈ 6400                    | knife edge, fine wire, or color filter in a 24 mm clear aperture; staggered from the slit by a setup amount | Cutoff section          |
| Source/imager offset             | —                         | rail pivots 95 mm apart: 1.70° between the chief rays, 0.85° each from the mirror normal | Frame                                |

Its first-order properties, all calculated:

| Quantity                      | Value                                                                    | Basis                                                       |
| ----------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------- |
| Transverse magnification      | ≈ −1; ×1.05 with the field lens                                          | Object and image at the center of curvature                 |
| Slit image                    | ≈ 1.05 w wide; ≈ 11 mm lit, shoulder to ≈ 16.5 mm                        | The slit as seen through the field lens                     |
| Longitudinal magnification    | $ds_i/ds_o \approx -1$                                                   | Near 2f                                                     |
| Image-side cone               | ±1.82°, NA 0.032, f/15.8                                                 | R/D; the beam spreads at the same angle past the cutoff     |
| Astigmatism                   | two line foci ≈ 1.5 mm apart along the axis, each ≈ 0.1 mm long          | Exact ray trace, 0.85° off axis                             |
| Spherical aberration          | none on axis; < 1 µm with 20 mm of stagger                               | Exact ray trace                                             |
| Displacement at the cutoff    | Δ ≈ 2Rε: 6.4 mm per milliradian, ≈ 31 µm per arcsecond                   | A disturbance near the mirror, crossed twice                |

**Center of curvature.** The slit and the cutoff operate near the mirror's center of curvature, where a sphere
images a point onto itself without spherical aberration, so the stock spherical mirror needs no paraboloidal
figure. The test region is near the mirror, where outgoing and returning beams remain close together. The
light crosses it twice, which doubles the deflection of a disturbance there (angular sensitivity, below).
Away from the mirror the two passes separate in the plane of the source/imager offset, by about the
slit-to-cutoff spacing of 100 mm times z/R at a distance z from the mirror: about 3 mm for each 100 mm. A
disturbance there appears twice in the camera image, offset by that amount.

**Source/imager offset.** The two rail pivot centers are separated by 95 mm at the mirror-facing front plate.
At 3.2 m this gives approximately 1.70° total chief-ray separation, or rail yaw of 0.85° from the mirror
normal. Each rail points directly toward the mirror and lies along the central chief ray of its arm. Sliding a
fixture along a rail is therefore predominantly an axial adjustment.

Used 0.85° off axis, the mirror is astigmatic: the light from a slit point focuses to two short line foci
about 1.5 mm apart along the axis, each about 0.1 mm long. The focus nearer the mirror is a vertical line, and
the farther one a horizontal line, in the plane of the offset. The cutoff goes at the focus whose line lies along the slit, where
the blur does no harm: the farther one for a horizontal slit (head rotation 0), the nearer for a vertical one.
Turning the slit and cutoff between horizontal and vertical therefore refocuses the cutoff by about 1.5 mm. At
rotations between, the best focus lies between the two, with up to about 0.05 mm of blur across the slit at
45°.

**Conjugate stagger.** The source slit and cutoff need not occupy exactly the same axial position. Near 2f,

$$
\frac{ds_i}{ds_o}\approx -1
$$

so small source-slit displacement produces approximately equal and opposite conjugate-image displacement.
This can be an aid in avoiding mechanical interference between fixtures on opposite rails. A useful starting
point is about 30–40 mm total slit/cutoff axial staggering, obtained by placing them approximately ±15–20 mm
around nominal 2f. This is an experimental setup adjustment rather than a fabrication-critical dimension.

**Cutoff focus and parallelism.** The cutoff must stand in the plane of the slit image for the field to darken
evenly. Defocused by Δz, each mirror point's share of the slit image is displaced across the cutoff by its
distance from the mirror's center times Δz/R, up to 101.5 mm × Δz/R at the rim, so the cut sweeps across the
mirror image as a shadow, the knife-edge test's sign of focus. For an unobstructed image width of 0.1 mm, the
brightness stays within ±10 % across the mirror for Δz within about ±0.3 mm. The cutoff must also lie parallel
to the slit image: across the 11 mm image, a 0.05° rotation changes the cut by 0.01 mm from end to end, 10 % of
that width. Small rotations of the slit head trim it. Because every mirror point is lit by the whole slit
(source illumination), the cutoff acts alike on every point of the field.

**Angular sensitivity.** A ray deflected through a small angle ε in the test region reaches the cutoff
displaced by about ε times the path that remains. A disturbance near the mirror is crossed twice, so

$$
\Delta \approx 2R\varepsilon
$$

With the cutoff leaving an unobstructed image width a, the relative brightness change is

$$
\frac{\Delta I}{I} \approx \frac{\Delta}{a} = \frac{2R\varepsilon}{a}
$$

For a 0.2 mm slit cut at half its image (a ≈ 0.1 mm), a deflection of 1 arcsecond gives about 30 % contrast,
and the response saturates at about ±3 arcseconds, where the image is wholly cut or wholly clear (calculated).
A narrower slit or a deeper cut raises the sensitivity and shrinks the range in proportion. The working slit
widths are 0.10–0.30 mm, starting around 0.15–0.20 mm. For scale, the index of air falls by about 0.9 × 10⁻⁶
per kelvin, so a 1 K difference across 10 mm, over a 50 mm path, deflects light by about 1 arcsecond
(calculated).

**Cutoff elements.** The cutoff element is a knife edge, a fine wire, or a color filter. A knife edge renders
a deflection across it brighter or darker according to its sign. The dark-field filament set is enameled
copper magnet wire in three readily available AWG sizes, about the width of the slit image. The nominal
diameters below are bare-conductor diameters; enamel makes the finished optical obstruction slightly larger.

| Wire size          | Nominal bare diameter | Approx. metric diameter | Experimental role                                          |
| ------------------ | --------------------- | ----------------------- | ---------------------------------------------------------- |
| 44 AWG magnet wire | 0.0020 in             | 0.0508 mm               | fine / high-sensitivity filament                           |
| 34 AWG magnet wire | 0.0063 in             | 0.160 mm                | intermediate filament, near the expected slit-image width  |
| 30 AWG magnet wire | 0.0100 in             | 0.254 mm                | coarse filament for stronger gradients / deeper dark field |

Exact finished outside diameter is not critical for the qualitative instrument. A color filter at the cutoff,
with the white LED module, gives color schlieren. The cutoff carriage holds the element in a 24 mm clear
aperture, which takes the slit image with its shoulder. Beyond the cutoff the beam spreads again at the
±1.82° cone angle and enters the telephoto.

### 2.4 Camera imaging

The iOgrapher proSnap 7× telephoto and the iPhone 17's Main camera image the test region, focused at the
mirror about 3.2 m away, through the returned slit image. The mirror and test region are the camera's field,
imaged on the sensor. The returned slit image, which every ray from the test region passes through, is the
camera's effective aperture stop for schlieren light, and the telephoto relays it, reduced, toward the
camera's pupil.

<p align="center">
  <img src="figures/camera-unfolded.svg" width="760" style="max-width: 100%"
       alt="Unfolded camera imaging: pencils from the center and edges of the mirror, about 3200 mm away,
       cross at the returned slit image, spread at 1.82 degrees to the telephoto's front glass 55 mm on, and
       leave the Galilean telephoto narrowed sevenfold at seven times the angle toward the iPhone's Main
       camera pupil and sensor; an inset at equal scales shows the pencils crossing at the reduced slit image,
       near the telephoto's virtual exit pupil a distance e inside the rear glass, and reaching the camera
       pupil a distance d beyond it, the edge pencils offset and partly clipped">
  <br>
  <em>Fig. 3. Camera imaging unfolded, in the section along the slit. The object distance is not to scale, and
      at the camera end the transverse scale is about twice the axial. Teal: the pencil from the mirror's
      center; amber: those from its edges, each through the returned slit image. Inset, at equal scales: the
      pencils' exit through the reduced slit image and their offset at the camera's pupil; e and d are drawn
      short</em>
</p>

The prescription, unfolded from the cutoff plane at $s = 0$:

| Element                     | $s$ (mm)      | Value                                                                          | Basis                                                                                                                                          |
| --------------------------- | ------------- | ------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Mirror and test region      | ≈ −3200       | Ø203 mm: ±1.82°                                                                | Focus distance; the telephoto's focus ring is fully forward there                                                                              |
| Returned slit image         | 0             | ≈ 11 mm × 1.05 w, as cut by the cutoff                                         | Schlieren relay                                                                                                                                |
| Telephoto barrel front      | ≈ 42          | —                                                                              | Assumed: a 10 mm gap to the cutoff split ring's rear face, which lies about 32 mm behind the cassette front face                               |
| Telephoto front glass       | ≈ 55          | clear aperture 21.5 mm (0.845 in)                                              | Measured; 0.5 in inside the barrel at the 3.2 m focus                                                                                          |
| iOgrapher proSnap 7×        | —             | Galilean: 7× angular magnification, upright image, virtual exit pupil inside the barrel ahead of the rear glass | Vendor magnification; exit pupil observed                                                                     |
| Telephoto rear glass        | ≈ 162         | clear aperture 11.96 mm (0.471 in)                                             | Measured; position from the lens's measured length                                                                                            |
| Main camera entrance pupil  | ≈ 168–170     | ≈ Ø3.7 mm, d ≈ 6–8 mm behind the rear glass                                    | Assumed: 6 mm focal length at f/1.6; d is the 3.18 mm seat offset plus the pupil's unknown depth behind the cover's outer face                |
| Recording                   | —             | 4K, 16:9, at 1×                                                                | Setup                                                                                                                                          |

Its first-order properties, all calculated:

| Quantity                                | Value                                                              | Basis                                                       |
| --------------------------------------- | ------------------------------------------------------------------ | ----------------------------------------------------------- |
| Focal length, telephoto and Main camera | about 42 mm                                                        | 7 × the camera's 6 mm                                       |
| Aperture stop for room light            | the front glass: exit beam about 3.1 mm, about f/2                 | 21.5 mm / 7, inside the 3.7 mm pupil; 42 mm / 21.5 mm       |
| Aperture stop for schlieren light       | the returned slit image                                            | Every ray from the test region passes through it            |
| Beam cone at the front glass            | about 3.5 mm diameter                                              | ±1.82° over the 55 mm from the cutoff                       |
| Beam footprint at the front glass       | about 3.5 × 14.5 mm                                                | The cone about each point of the 11 mm slit image           |
| Reduced slit image                      | about 1.6 mm long, within about 1 mm of the telephoto's exit pupil | Afocal: 1/7 laterally, 1/49 in depth over the 55 mm         |
| Frame at 1×, 4K 16:9, through the lens  | about 9.9° × 6.1°                                                  | The 1× field through the 7× telephoto                       |
| Mirror in the frame                     | 3.6° of the 6.1° height                                            | 2 × 1.82°                                                   |
| Sampling at the mirror                  | about 0.16 mm per pixel; about 1290 pixels across the mirror       | 2160 rows over 6.1° at 3200 mm                              |

**Field of view.** The telephoto multiplies the Main camera's focal length by 7, so the mirror's 3.6° fills
about 60 % of the frame height at 1× and leaves about ±1.2° of the frame either side of it for pointing. The
pointing and centering tolerances that follow from the beam geometry are in the camera and telephoto section.

**Pupils.** Optically the telephoto is a Galilean telescope of 7× angular magnification: the image through it
is upright and the exit pupil is virtual (observed). The front glass is the aperture stop for room light, so
the exit beam is about 3.1 mm in diameter (calculated, 21.5 mm / 7), smaller than the camera's pupil, and the
exit pupil lies inside the barrel, in front of the rear glass. Schlieren light is limited sooner: every ray
from the test region passes through the returned slit image, about 55 mm ahead of the front glass, then
spreads again at the ±1.82° cone angle. That image, about 11 mm long and a fraction of a millimeter wide, is
the effective entrance pupil. The cone footprint grows by only about 0.06 mm per mm of distance from the
cutoff, so the distance is not critical: a 10 mm shorter gap would add about 0.3 mm to the along-slit
centering margin. Being afocal, the telephoto images the slit image 7× smaller and 49× nearer in depth, so the
reduced slit image, about 1.6 mm long, lies within about 1 mm of the exit pupil (calculated).

**Sampling.** At 4K the frame's 2160 rows span 6.1°, about 341 mm at the mirror: about 0.16 mm per pixel, and
about 1290 pixels across the mirror (calculated).

**Vignetting.** There is no field stop; off-axis bundles are clipped gradually, by the rear glass and, for
schlieren light, by the camera's pupil.

The rear glass limits the field for light through the camera's pupil. A ray at image-space angle φ (about 7×
the object-space angle) crosses the rear glass about d tan φ from the axis, where d is the distance from the
rear glass to the Main camera's entrance pupil, and the bundle through the pupil is clipped once d tan φ plus
its footprint radius of about 1.9 mm reaches the 6 mm glass radius (calculated). The mirror region (±1.8°)
stays clear up to d of about 18 mm, the frame half-height (±3.05°) up to about 10 mm, and the frame half-width
(±4.95°) up to about 6 mm, beyond which the left and right edges and corners darken. At d of 8 mm, the mirror
edge leaves about 2 mm of decentering between the phone and the lens axis.

The camera's pupil limits the schlieren light. The light from a field point leaves the reduced slit image at
angle φ and reaches the camera's pupil a distance e + d farther on, offset by (e + d) tan φ, where e is the
exit pupil's depth ahead of the rear glass. From the mirror's edge (tan φ ≈ 0.22) it stays within the pupil's
1.85 mm radius while e + d is less than about 8 mm across the slit and about 5 mm along it, where the reduced
image's half-length adds 0.8 mm (calculated). Beyond that the mirror image darkens from its edges, first at
the ends of its diameter parallel to the slit.

**Provisional:** the camera values rest on assumptions: a barrel front about 42 mm behind the cutoff plane;
an 11 mm bright slit image (its shoulder reaches about 16.5 mm, which would cut the along-slit centering margin
to about ±0.75 mm for the shoulder's full extent); a Main-camera pupil of about 3.7 mm; and d of about 6–8 mm,
the 3.18 mm seat offset plus the depth of the camera's entrance pupil behind the cover's outer face, which is
not yet known. The exit pupil's depth e is not known either. Flat-field photographs through the lens, in room
light and in schlieren light, would give d and e from the positions of the vignetting edges.

### 2.5 Addendum

Items without a settled place in the three subsections above, held for review. Each closes with a possible
disposition.

**Beam diameters along the source cone.** Some beam diameters of the nominal ±1.82° cone for reference:

| Distance from source slit | Approx. beam diameter |
| ------------------------- | --------------------- |
| 1 m                       | 63 mm                 |
| 2 m                       | 127 mm                |
| 3.2 m                     | 203 mm                |

Possible disposition: delete, or keep as a sense of scale in the schlieren relay's test-region paragraph; the
test region is near the mirror, where the beam is about the mirror's size.

**Iris position in the stack.** The leaves' place in the stack: vertex 0.7 mm inside the SM1V05 open end,
SM1L03 8.38 mm, leaf midplane 0.36 mm past the SM1D12 shoulder (vendor model); 159 mm vertex-to-slit. Possible
disposition: delete; the light source section states the stack, and the model computes it
(`LightSourceParameters.vertex_to_iris`).

**Shoulder measurement.** The shoulder was measured at ±7.5 mm from the wall image (iris open, slit removed)
at 6.6×, 153 mm from the lens vertex to the slit. Possible disposition: delete, or move to the light source
section's focus procedure; the model holds both values (`LIT_SHOULDER_MEASURED_HALF_LENGTH` and
`LIT_SHOULDER_MEASURED_LENS_TO_SLIT` in `light_source.py`).

**Color schlieren settings.** For color schlieren, with the cutoff's color filters:

- use the white Nichia LED;
- lock camera white balance;
- lock exposure.

Possible disposition: an operating or setup procedure.
