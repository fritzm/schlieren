## 9. Camera and telephoto

The imaging system is an Apple iPhone 17, preceded by an iOgrapher proSnap 7x telephoto lens.  A printed PLA
cradle fixture supports and retains the lens, providing fine centering and pointing adjustment.  The phone
hangs from the rear of the lens in landscape mode, with its outboard lower corner supported by a
printed PLA lateral bracket.  The model is `src/schlieren/parts/camera_support.py`.

<p align="center">
  <img src="figures/camera-support.png" width="500" style="max-width: 90%"
       alt="Lens cradle and phone rest on the imaging rail: two collars on the lens barrel, each on a pair of
       inclined screws in a yoke bolted to the cradle shoe, a retaining band around the barrel beside each
       yoke, and the phone hanging from the lens with its lower edge on the rest arm">
  <br>
  <em>Fig. 16. Lens cradle and phone rest on the imaging rail, with the phone and the lens</em>
</p>

### 9.1 Alignment requirements

The beam geometry at the telephoto, and the vignetting limits set by its rear glass and the camera's pupil,
are in the camera imaging section of the optical layout. The resulting tolerances on the camera and lens as
one body are calculated from it. **Provisional:** they rest on the assumed values listed there.

- centering on the beam: about ±3.5 mm along the slit direction and ±7 mm across it, before the beam footprint
  reaches the edge of the front aperture (calculated from the 21.5 mm clear aperture). The phone pupil
  allows more, about ±7.5 mm and ±13 mm, before the reduced slit image leaves it;
- pitch: about ±1.2°, the spare frame height either side of the mirror;
- yaw: about ±3°.

Pointing is therefore the governing adjustment, and centering is moderately forgiving. Image quality still
favors centering well inside the vignetting limit.

The rear glass also limits the field, which adds a further, smaller allowance for decentering between the
phone and the lens axis.

### 9.2 Support

The phone and the lens threaded onto its case are one rigid body. The lens barrel is its datum: the lens is
held at two stations along its barrel, and the phone hangs from its lens mount. Two separate rail fixtures
carry them:

- the lens cradle, specific to the lens, holds the barrel at both stations on four adjusting screws, with two
  retaining bands holding the collars down on them;
- the phone rest, specific to the phone, supports the phone's lower edge at one point, so a different phone
  needs only this part redesigned.

The body is located by six contacts and no more, so adjusting one station does not strain the lens mount:

- four screw tips, two at each station, fix the lens axis in $x$ and $z$ at both stations, and so its
  position, pitch, and yaw;
- one of those tips sits in a groove, fixing the lens fore/aft;
- the phone rest fixes roll.

Each station's pair of screws places one point of the lens axis, so the two stations give position and
pointing without coupling between them beyond the lever ratio. A second groove would fix the fore/aft position
a second time against the spacing of the collars on the lens, and would stop the pad sliding that yaw
adjustment needs. Holding the lens, not the phone, takes the lens weight off the lens mount: the mount carries
about 1.3 N in shear (calculated), against roughly 170 N·mm of bending if the lens were cantilevered from the
phone.

### 9.3 Lens cradle

The cradle is five printed parts and two bands. Two split collars clamp the barrel; two yokes carry the
adjusting screws; one shoe straddles the rail and carries both yokes.

#### Collars

Each collar is a thin ring on the barrel with a clamp ear on top and a flat pad platform at each screw:

- the aft collar sits far enough ahead of the phone to leave finger room for its thumb nuts, and the fore
  collar just behind the focus ring, about 72.5 mm apart;
- the ring wall is thin because the pad platforms carry the local thickness, and the pad loads are only a few
  newtons, so stiffness is not limiting;
- the ear takes the common M3 split-clamp screw and nut, with the nut captured in a pocket in the ear across
  the split from the screw head;
- each collar is installed with the screw head outboard (right), facing away from the source rail for the hex
  key;
- inside corners are filleted against stress and outside ones rounded for the fingers, while the faces of the
  split stay sharp so that the gap stays fixed.

The two collars are the same part except that one pad of the aft collar, the outboard one as installed, is a
rod seat in place of a flat bearing insert (below).

#### Pads and pockets

Each screw tip bears on a flat pad on the collar, tangent to the ring at the screw. Each pad sits in a pocket
with a rim around it, so a ball end that wanders reaches a wall instead of the edge of the pad:

- Three pads are flat bearing inserts, the 10 × 5 × 2 mm N52 bar magnets, set with the 10 mm side across the
  rail and bonded into their pockets with low-viscosity CA wicked in.
- The fourth, at the aft right (outboard) screw, is a groove between two 3 × 10 mm dowel pins lying across the
  rail on the pocket floor. The ball sits between them, free to slide across the rail but not along it. A
  printed rib between the pins sets their spacing and keeps them parallel, so bonding them needs no spacer.
- The rim is low enough to stay below the end face of the screw, and is opened out above the pad face so that
  it stops the ball apex 1 mm short of the pad edge, the margin the travel limits below assume.

The two screws of a station are at right angles, so advancing one slides the collar across the other's pad by
the same distance. Pad size, not screw travel, limits the adjustment. Calculated, keeping each ball 1 mm
inside the pad edges, which the rim enforces:

| Adjustment                           | Range                       |
| ------------------------------------ | --------------------------- |
| Each screw                           | about ±3 mm                 |
| A station, in $x$ or in $z$ alone        | about ±4 mm                 |
| Lens tilt, pitch or yaw              | about ±2°                   |
| One turn of both screws of a station | about 1.1 mm, or about 0.9° |

The tilt limit comes from the short side of the pads, on the pads that slide along the rail as the lens yaws
about the groove. These ranges cover the alignment tolerances and the expected build errors.

#### Yokes

Each yoke is one printed part, a T with an inclined arm either side, printed on its side so that every layer
lies in the plane of the loads:

- a column the width of the rail rises from the shoe to a crossbar that stands well below the collar, clear of
  the thumb nuts;
- each arm is square to its screw and holds a heat-set insert from its lens-side face, with the flange
  recessed flush and a bore through the back of the arm for the screw and its hex key;
- the column root, where the arm blends into the crossbar, and the outer arm corners are filleted.

Under the adjuster reactions of about 8 N the crossbar root sees about 0.6 MPa and the arm tip moves about
0.01 mm (calculated, with a PLA modulus of about 3000 MPa assumed), so stiffness and strength are not
limiting; the fillets are margin.

#### Shoe and joint

The shoe's lower section is that of the common rail shoe, with two side-channel screws midway between the
collars. It is symmetric about the middle of the two stations. Each yoke is bolted to the deck, so that it
prints on its side and the shoe prints without supports:

- one countersunk M5 screw from the underside of the deck, on the rail centerline, with its head flush, into a
  heat-set insert in the column foot, with the insert's flange bearing on the deck;
- two low walls on the deck across the rail, ahead of and behind the column, locate the yoke along the rail
  and stop it twisting.

The fitting and removal sequence is set by the bands.

### 9.4 Phone rest

The phone hangs from the lens with its body to the outboard side of the optical axis. Its weight, centered
about 43 mm from the lens axis, would turn the lens in its collars. The phone rest stops that: the phone's
lower long edge sits on one dowel pin lying along the rail, about 100 mm outboard of the axis, on the arm of a
short printed shoe of its own. The shoe's lower section is that of the cradle shoe, with a single
side-channel screw station.

- The shoe is centered under the rod, and its arm runs outboard as long as the shoe. The rod lies half sunk in
  a half-round seat in the arm top and is bonded with low-viscosity CA wicked in.
- The part is printed on its side, like the yokes: it is one profile in the plane of the load, extruded along
  the rail, so the arm needs no bridge or support.
- The arm's inside corners are filleted against stress, most generously where it meets the shoe wall and
  takes the bending, while keeping clear of the side-channel screw head below.
- The rest carries about 1.0 N (calculated, same assumptions as the contact loads on the retaining bands). It
  matters to the cradle, because it keeps the fore pad load from falling toward zero.
- The rest is fixed. Raising or lowering the aft collar rolls the phone slightly about the lens axis, which
  does not matter; the phone is not gripped and slides on the rod.
- The rest holds no optical alignment, so its dimensions are not critical.
- Because the rod lies along the rail, the rest needs to be only roughly under the phone.

### 9.5 Adjuster hardware

There are four adjusting screws, two under each collar. Each is a ball-tip set screw in a heat-set insert in
its yoke arm, with a thumb nut threadlocked mid-screw as a handwheel.

Hardware:

- McMaster 93339A252, M5 × 0.8 × 25 mm ball-tip set screws, alloy steel, 2.5 mm hex socket
- McMaster 94459A797, M5 flanged heat-set inserts: each is set from the lens-side face of its arm, flange
  outward and recessed, so the screw's reaction presses it into its hole; two more are set in the yoke feet
  for the joint screws
- McMaster 92125A208, M5 × 0.8 × 10 mm 18-8 stainless hex-drive flat-head screws, two for the yoke joints
- McMaster 92815A202, M5 thumb nuts used as threadlocked mid-screw handwheels
- Loctite 271, McMaster 91458A160
- McMaster 8915N111 heat-set insert installation tip set (M5 tip), on a Hakko iron
- Amazon B0DMCY4FN1, N52 nickel-plated bar magnets, 10 × 5 × 2 mm, as the flat bearing inserts, one at each of
  three screws
- McMaster 91585A351, Ø3 × 10 mm 18-8 stainless dowel pins (ISO 2338 m6, chamfered ends), two for the groove
  at the fourth screw
- McMaster 91585A457, Ø4 × 20 mm 18-8 stainless dowel pin, for the phone-rest rod
- the common M3 split-clamp screw and nut, one pair per
  collar

### 9.6 Retaining bands

The collars sit on their pads under gravity alone, so each pad pair is held down by an elastic band. The pairs
carry only the lens and phone weight, and the fore pair least of all: contact loads, calculated from the
measured 215 g lens and 238.6 g cased phone, with the lens balance point measured at about 60 mm behind its
front (about 61.5 mm from the aft end), are

- aft screw pair: about 2.9 N;
- fore screw pair: about 0.5 N; the phone hangs behind the aft collar, so its weight pivots the lens about
  the aft screws and unloads the fore pair, but it cannot lift it: the lens moment is the larger.

A downward push on the phone, such as a screen tap, lifts the fore end when it exceeds roughly 2.5 times the
fore pair's load, about 1.3 N unaided, and a sideways nudge unseats a pad when it exceeds the load on its
pair. The alloy-steel screw tips are attracted to the magnetic bearing inserts, which adds some preload; it is
not relied upon until measured.

Each band is an endless O-ring (McMaster 9262K203, oil-resistant 70A Buna-N, 2 mm section, 40 mm inside
diameter), lying around the bare barrel beside its yoke on the side toward the other collar. Its two legs run
down inboard of the thumb nuts to a lipped peg on the center of the yoke's crossbar face, and the band lies on
the peg under the lip.

- The band acts on the barrel, which the collar's clamp carries to the pads, exactly as it carries the lens
  weight. The band needs no groove on the collar and settles into the plane through the peg.
- The legs are about 65° above horizontal, so 5 N of hold-down takes about 2.75 N in each leg. A band of that
  size stretched about 19% pulls about 3 N (calculated, with a 70A rubber modulus of about 5 MPa assumed).
- With one band beside each yoke, between the collars, each pad pair receives the hold-down of 5 N in total
  from the two bands (calculated), about 4.2 N from its own band and about 0.8 N from the other. That raises
  the tap threshold at the fore end to roughly 14 N.
- The legs pass well clear of the thumb nuts, so the band stays out of the way of the fingers.
- To fit, slide the bands over the front of the lens onto the bare barrel before clamping the collars on;
  refitting one afterwards means stretching it around the other collar and its ear. A band stays on the lens
  when the lens is lifted out with the peg end unhooked.

### 9.7 Lens alignment

This is the alignment the cradle must make possible, kept here as a feasibility check on the adjusters.
**Provisional:** the procedure is untested, and its targets assume that the printed shoe seats fully on the
rail top and the collars seat on their barrel sections.

The tolerances are loose compared with the adjuster resolution, so the
alignment is mechanical first and then finished through the camera, with no laser.

Each adjuster moves the lens axis along its own screw, so at one station, with the screws at ±45° and a thread
pitch of 0.8 mm (calculated):

- both screws turned the same way, n turns: $z$ moves n × 1.13 mm;
- the two turned in opposite directions, n turns each: $x$ moves n × 1.13 mm;
- one screw alone, one turn: $x$ and $z$ each move about 0.57 mm;
- pitch and yaw come from setting the two stations 72.5 mm apart differently; 1 mm of difference is about
  0.8°.

The sequence:

1. Fit both collars and the phone on the lens at their stations, set the four thumb nuts to equal exposed
   screw length (mid-travel), and note their positions. Put the cradle shoe on the rail with its clamp screws
   loose.
2. Slide the shoe along the rail to put the lens front at the 10 mm gap assumed in the alignment requirements
   from the split ring's rear face, then snug the clamp screws. The groove at the aft right screw fixes the
   lens fore/aft on the cradle, so nothing later moves it.
3. Center the barrel at each collar mechanically, aft first, and re-measure the other collar after each
   change. Height: from the shoe deck, beside the yoke, up to the barrel top, whose target is 72.35 + 18.5 − 5
   = about 85.85 mm (the deck top is 5 mm above the rail top; the barrel diameters of 37.01 and 37.06 mm
   differ by too little to matter). Lateral: with the shoe pressed to one side of the rail, taking up its 0.4
   mm lateral play, from the shoe's outer wall to the barrel side, whose target is 18.5 − 15.2 = about 3.3 mm.
   A ±0.5 mm error between the stations is about 0.4° of pitch or yaw, within tolerance.
4. Finish through the camera, because the phone camera may not lie on the barrel axis in its mount and case.
   With the source lit and the cutoff cleared, view the returned field at 1× and trim the aft screws in $x$
   and $z$ until the vignetting at the corners is even; a turn of one screw is only about 0.6 mm, so turn in
   small steps. The mirror should sit centered in the frame, which sets pitch and yaw to within the spare
   1.2°.
5. Check the roll: the phone-rest rod should just touch the phone's lower edge without lifting it, a paper
   strip sliding between them with light drag. A lower-edge height different from the model is taken up by
   shimming the rod seat.
6. Record the final thumb-nut positions, so that refitting the lens needs only a check.
