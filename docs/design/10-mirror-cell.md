## 10. Mirror cell

The mirror cell is fabricated from Baltic-birch plywood panels, and uses a three-point fine-adjustment
architecture with compression springs and spherical washer interfaces. It attaches to a camera tripod with a
photographic quick-release fixture. The model is `src/schlieren/parts/mirror_cell.py`.

<p align="center">
  <img src="figures/mirror-cell.png" width="500" style="max-width: 90%"
       alt="Mirror cell seen from the front: the base plate, the stationary plate, the mirror plate
       with its 203 mm mirror, three adjuster tips and three safety retainers, and the two angle brackets
       with their screws">
  <br>
  <em>Fig. 15. Mirror cell</em>
</p>

The mirror cell is constructed from three plywood plates:

- base plate: 11-1/2 in wide × 7 in front-to-back × 1/2 in;
- stationary plate: 11-1/2 in wide × 11 in high × 1/2 in;
- mirror plate: 3/4 in cut to the truncated-hex geometry below.

The base plate (horizontal) provides structural support for the stationary plate (vertical), and mounting for
the tripod interface.  The stationary plate is joined to the base plate by angle brackets and carries three
fine-adjustment stations which further couple it to the mirror plate. The mirror plate carries the mirror and
moves (tip/tilt) relative to the stationary plate.

### 10.1 Base plate

The front face of the stationary plate is positioned vertically 3-1/2 in aft of the front edge of the 7 in
deep base plate, leaving 3 in of base to the rear beyond its 1/2 in thickness. Two aluminum angle brackets
join the two plates, facing forward on the mirror side. Each bracket is flush with the side edges of the
plates. The forward footprint of the brackets is 3 in, leaving approximately 1/2 in of base margin at the
front edge of the base.  The brackets attach to both plates with Ø5/16 in hardware through Ø21/64 in clearance
holes.

The mirror cell mounts on the tripod through a CAMVATE Manfrotto-type quick-release assembly with sliding
plate (Amazon B0B2WBC921) on a Sunwayfoto LB-68R leveling base, whose top mounting stud is Ø3/8 in-16. The
receiver stays on the LB-68R and the sliding plate stays attached to the underside of the mirror-cell base.

The sliding plate is 7 in long, mounted flush with the front and rear edges of the 7 in-deep base.  The
plate is attached by four countersunk M4 flat-head screws, through Ø4.5 mm clearance holes in the plywood into
drilled and tapped holes on the plate (Ø3.3 mm tap hole).

The screws are in a two-front / two-rear rectangular pattern. Each screw center is 1-7/8 in in from its
nearest longitudinal plate end, and the two screws at each longitudinal station are ±1/2 in from the plate
centerline.  These locations lie in solid aluminum, clear of the sliding/clamping bearing surfaces and the
central camera-screw slot.

Hardware:

- 2 × McMaster 8681N11 3 in-long aluminum angle brackets (3 in legs, 1/4 in thick, Ø8.33 mm holes)
- 8 × McMaster 98164A527, 5/16 in-18 × 1-3/8 in 316 stainless button-head hex-drive screws
- 8 × McMaster 90099A030 5/16 in-18 18-8 stainless heavy-profile nylon-insert locknuts
- 8 × McMaster 96659A134 5/16 in stainless washers
- 4 × McMaster 92125A196 M4 × 0.7 × 18 mm 90° flat-head hex-drive screws, 18-8 stainless

<p align="center">
  <img src="figures/mirror-cell-base-plate.svg" width="640" style="max-width: 95%"
       alt="Drilling layout of the mirror-cell base plate seen from above: four countersunk quick-release
       screw holes and four bracket-screw holes, dimensioned in fractional inches in x from the plate
       centerline and in y from the front edge, with the front edge at the bottom">
  <br>
  <em>Fig. 18. Drilling layout of the base plate, seen from above, in cell coordinates (front edge at the
    bottom)</em>
</p>

### 10.2 Adjuster stations

There are three equivalent adjuster stations.  Each consists of an adjustment knob on an 80 TPI fine
adjustment screw through a clearance hole on the stationary plate into a threaded brass bushing on the mirror
plate.  Each carries a concentric compression spring bearing between two seat washers between the plates.  On
the rear of the stationary plate, the adjustment knob shoulders bear against the outer surfaces of spherical
washer pairs set in shallow counterbores.

<p align="center">
  <img src="figures/mirror-cell-adjuster.png" width="500" style="max-width: 90%"
       alt="Section through one adjuster station: knob, spherical washer pair, stationary plate, spring
       between its seat washers, mirror plate with bushing, and the adjuster screw">
  <br>
  <em>Fig. 17. Adjuster station, plywood and mirror cut away: knob, spherical washer pair, spring and seat
    washers, bushing, and adjuster screw</em>
</p>

Each of the bushings is bonded directly into the mirror plate, with the bushing's narrow flange on the
outboard face of the mirror plate so spring/adjuster load tends to seat the flange.  The bushings are bonded
into their mirror plate bores with epoxy (WEST SYSTEM G/flex 650) along their full barrel length.

The spring seat washers are seated in shallow registration counterbores on the facing surfaces of the
stationary and mirror plates, approximately flush with each plate surface.  Each is tacked in place with a
small amount of the G/Flex epoxy.

A thin film of Dynatex NLGI Grade 2 white lithium grease is used only on the mating concave/convex spherical
bearing surfaces of each spherical washer set to reduce friction and stick-slip as the mirror plate
tilts during fine adjustment.

The nominal inter-plate gap is 1/2 in at the neutral mirror position; the McMaster 2022N186 springs exert
about 14.5 N of restoring force at each station under these conditions. This provides about a 2.5x margin over
calculated axial force necessary to resist vertical decentering of the spherical washer halves due to
transferred gravity load from the mirror plate.

Hardware, per station:

- Kozak TS250-80-2500 1/4 in-80 adjuster
- Kozak TB250-80-625 bushing
- Kozak KB250-80 adjustment knob
- McMaster 2022N186 compression spring
- 2 × McMaster 98017A199 stainless spring-seat washers
- McMaster 91131A028 spherical washer set

### 10.3 Stationary plate

The stationary plate is a fairly straightforward 11 in × 11-1/2 in × 1/2 in plywood panel, with bores for the
angle bracket hardware and mirror plate adjuster stations.

<p align="center">
  <img src="figures/mirror-cell-stationary-plate.svg" width="640" style="max-width: 95%"
       alt="Drilling layout of the mirror-cell stationary plate seen from the front: three adjuster holes
       with their counterbores and sockets, and two bracket holes at each side, dimensioned in fractional
       inches in x from the plate centerline and in z from the bottom edge">
  <br>
  <em>Fig. 19. Drilling layout of the stationary plate, seen from the front (mirror side), in cell
    coordinates</em>
</p>

The bracket bores are plain through Ø21/64 in clearance holes for the Ø5/16 in bracket hardware listed above.
The adjuster station bores have different shallow counterbores on each plate face:

- Spring seat washer counterbores, inboard side: Ø5/8 in, 1/32 in depth
- Spherical washer counterbores, outboard side: Ø1/2 in, 1/16 in depth

At each adjuster station, start with a Ø1/8 in initial alignment guide hole through the plate.  Drill both
counterbores per above with Forstner bits, then enlarge the guide hole to a final Ø5/16 in. This is
intentionally oversized relative to the Ø1/4 in Kozak TS250-80-2500 adjuster so the plywood does not become
the angular bearing as the mirror plate tilts.

#### CA conditioning

The spherical washer counterbores participate in the mirror-cell gravity load path; the washer OD bears
against the counterbore wall, transferring gravity load from the mirror plate to the stationary plate.  To
that end, it is advantageous to somewhat harden these plywood interfaces.

After cutting each spherical-washer socket, a small amount of Loctite 4061 low-viscosity CA is wicked into the
exposed Baltic-birch fibers and allowed to cure fully. The thus-hardened sockets are then lightly dressed back
to a close free fit if necessary. The CA hardens the wood; it is not used to glue the washers in place.

### 10.4 Mirror plate

The mirror-plate is a truncated hexagonal ring, 11 in vertex-to-vertex, oriented with one vertex upward:

<p align="center">
  <img src="figures/mirror-cell-mirror-plate.svg" width="480" style="max-width: 90%"
       alt="Layout of the mirror plate seen from the front: the truncated hexagon with one vertex up, the
       8-1/8 in aperture, and six corner diagonals from the mirror center with radial dimensions to the
       adjuster bores, aperture, corner and trimmed edge">
  <br>
  <em>Fig. 16. Mirror-plate layout seen from the front, with radial dimensions along the corner diagonals
      (in)</em>
</p>

This plate is most easily laid out from the center: scribe the mirror aperture at a radius of 4-1/16 in, then
use the compass to do a six fold division starting at the intersection of the aperture and the plate
centerline. The outer vertices are at a radius of 5-1/2 in, and the three adjuster stations lie on alternating
vertex diagonals at a radius of 4-3/4 in.

Clip the unused bottom hex vertex with a horizontal chord whose midpoint is 4.7631 in below the mirror center,
matching the hexagon's apothem.

The nominal clearance from the bottom trimmed edge of the mirror plate to the top surface of the base plate is
3/8 in. This places the mirror center approximately 5.138 in above the base top. The top mirror-plate vertex
then lies approximately 10.638 in above the base top, leaving approximately 0.362 in of stationary-plate
height above it within the 11 in-high stationary plate.

The adjuster station bores each receive the same Ø5/8 in, 1/32 in depth spring seat washer counterbore at the
rear of the plate as their facing bores on front of the stationary plate.  The same drilling strategy (Ø1/8 in
alignment hole, followed by countersink with Forstner bit, followed by widening to Ø5/16) is recommended.
Relieve the finished bores with a file until the bushing barrels slide in with light resistance, leaving room
for the epoxy bond line.

#### Mirror mounting

The mirror is compliantly supported within the mirror plate aperture by six radial DOWSIL 737 RTV silicone
pads which are cast and cured in place in the gap between the mirror and aperture edge. The back surface of
the mirror is flush with the rear face of the plate, since both rest on the cure surface during bonding; the
front surface of the mirror is therefore recessed about 1 mm below the front face of the plate.

The six pads are at 60° intervals, aligned circumferentially with the flats between the mirror plate vertices.
Nominal pad geometry is approximately 18 mm circumferential length × 7 mm axial depth × the full 1.7 mm radial
bond-line thickness. These pad dimensions are practical build targets rather than precision-machined features.
No counterbores or pockets are specified for the RTV pads.

For mirror-plate glue-up and bench-top cure, maintain centering with temporary 1/16 in shims around the
mirror/plate gap. The use of a non-stick polyethylene-family release surface beneath the assembly is also
recommended to prevent inadvertent bonding to the workbench from RTV creep or squeeze-out.

#### Front safety retainers

Three felt-backed printed PLA tabs (MIR-021) capture the mirror against forward escape from its plate if the
RTV pads let go. They are intentionally non-stressing, applying no deliberate optical preload. Any surface
that could touch glass is soft and non-marring.

One tab is positioned at each of the three hexagon vertices that carry no adjuster.  The tabs have a kidney
bean shape, following the circumference of the mirror, and overhang the glass edge by about 3 mm.  They are
attached to the mirror plate with a pair of #6 x 1/2 pan-head wood screws, allowing for removal if necessary
for mirror servicing.

**Provisional:** Check the overhang and axial clearance on the mounted mirror, since there could be plywood
dimensional variation in serveral close fit parameters.

#### Transport covers

For shipping or travel the cell is disassembled and the mirror plate, with its mirror, bonded bushings, and
safety retainers is held between two covers.  Each cover is 1/8 in hardboard (masonite or similar) cut to the
profile of the mirror plate, with a clearance hole at each of the three adjuster-bushing centers.

The front glass is recessed about 1 mm below the plywood face, and the bushing flanges stand 0.254 mm proud of
it. The front cover carries a full-profile foam gasket with a 206.4 mm opening (the mirror-plate aperture, so
the glass floating in its radial gap is never overlapped) with a clearance hole at each bushing center, and a
notch at each safety retainer. The gasket bears on the plywood only and never touches the glass, so the recess
does not affect its preload and nothing contacts the reflective surface. It also seals the cavity over the
mirror as a dust gasket.

Adhesive-backed F1 felt covers the inside face of the front cover, and the foam gasket is stuck to the felt.
The felt is a backstop: its surface stands off the glass by the compressed foam thickness plus the 1 mm
recess, about 3 mm, so a mirror that breaks free of its RTV pads travels only that far before meeting a soft
surface and not bare hardboard. The standoff must stay at least about 2 mm so that the felt does not touch
the glass while the sandwich is merely clamped.

The mirror's back surface is flush with the rear face of the plate, so the rear cover carries a full-profile
sheet of thin closed-cell foam, which bears evenly on the glass and the plywood.

Closed-cell foam is preferred. Both gaskets are a uniform thickness of about 3 mm, compressed about 25–30%
against the plywood; the compression sets the preload and the felt standoff.

Three through-bolts, one at each bushing center, clamp the sandwich with a nut and washer on each cover. The
bolts do not engage the bushing's 1/4 in-80 thread. Each passes through the bushing bore inside a snug
polyethylene-family sheath that runs the length of the bushing, so the bolt never touches the fine thread. A
fender-type washer under each nut spreads the load over the hardboard. The cover holes are just oversize to
the bolt, so the bolts locate the covers on the plate.

Thumb nuts make the assembly tool-free.

**Provisional:** for the transport sandwich, the foam material and thickness (about 3 mm uniform, holding the
felt standoff at 2 mm or more); the through-bolt size and length, the sheath material and wall, and the nuts,
including the felt's 1/16 in in the clamp stack; and the notch clearance around the safety retainers. Measure
a bushing bore before choosing the bolt and sheath.

#### Center of gravity estimate

The CAD model estimates the completed mirror cell's center of gravity at approximately 0.5 in forward of the
geometric center of the quick-release plate, on its centerline, with a nose-down tip torque of about 0.4 N·m.
