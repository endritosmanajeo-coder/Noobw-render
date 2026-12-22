NOOB W   /   16B
Face transformation pieces for the rigid Version A kid

ATTACHMENT
Each of the ten GLBs is a separate accessory. There is no body, script,
animation track or camera in these files. Units are metres, Y is up and
the character looks toward +Z. In Blender the equivalent direction is -Y.

At import, each root sits at the kid's neck pivot (0, 4, 0) in glTF
coordinates. The geometry is already offset relative to that socket.
Parent the root to the Version A head, clear the parent inverse and
set its local translation to zero. Keep its local rotation at identity
and scale at 1. Leave child transforms intact. Use the head for parenting
so a head turn carries the whole piece. The neck and head share a pivot.

FIT
The target head has radius 0.62, height 1.20 and 0.22 rounded edges.
Its bottom is at 4.02 and its top at 5.22. The design gap is 0.005
at the mounting surface. Raised details project beyond the mount.
The table lists rest bounds and minimum sampled distance to the ideal
rounded cylinder at vertices, edge midpoints and triangle centres.
A polygonal head can have slightly different clearance between vertices.

GLB file                   Width    Height   Depth   Min gap
blush.glb                   0.9011  0.1602  0.1602  0.005014
extra_eyes.glb              1.4545  0.5952  0.6664  0.005000
giant_teeth_jaw.glb         1.2059  0.3302  0.4096  0.005017
hollow_sockets.glb          0.8861  0.4772  0.1831  0.005007
ink_tears.glb               0.8006  0.5336  0.1369  0.005006
porcelain_cracks.glb        1.2355  1.0044  0.5059  0.005005
stitched_mouth.glb          0.9138  0.2299  0.2258  0.005012
tear_drops.glb              0.7252  0.5670  0.1496  0.005005
too_wide_smile.glb          1.2855  0.4127  0.6152  0.005007
wet_puffy_eyes.glb          0.8029  0.4784  0.1968  0.005006

GIANT TEETH
upper_jaw is the attachment root. lower_jaw carries 14 teeth and
rotates at (0, 0.139, 0.299) relative to the neck. The fixed upper
arch carries 15 teeth. Open by rotating lower_jaw about local +X.
Use 0 to 60 degrees. Keep the head upright for maximum opening.

mouth_lining is a separate dark fold under the teeth, with three
static GLB morph targets. Set them along with the hinge angle to
keep the yellow face hidden. In Blender these are mesh shape keys.
Only the controls are supplied. No keyframes are included.

Degrees     open_20   open_40   open_60
      0        0         0         0
     10        0.5       0         0
     20        1         0         0
     27        0.65      0.35      0
     30        0.5       0.5       0
     40        0         1         0
     50        0         0.5       0.5
     60        0         0         1

Interpolate linearly between adjacent rows. The hinge alone moves the
teeth. The matching lining weights fill the interior.

EXTRA EYES
eye_01 sits at the forehead centre. Pairs 02/03, 04/05 and 06/07
progress toward the temples, negative X first. Each has a matching
eyelid_01 through eyelid_07. Each pair shares an eye-centre pivot.
The axes follow the curve of the head. Preserve their imported yaw.
Rotate the lid an additional +90 degrees about its LOCAL X to close.
The eyeball turns independently. The two main eyes remain available
for your existing face artwork.

PROOF
Each front, side and three_quarter PNG is a close-up on the rigid kid.
The base expressions and body are for staging only. Disable your
painted eyes when using hollow_sockets or wet_puffy_eyes. Disable
the painted mouth under replacement mouths. The other overlays can
be placed over a simple expression. Use the three mouths as alternatives.

body_lineup.png follows the table order from left to right, top row
first. controls_0.png shows the closed jaw and open eyes. controls_1.png
shows a 57-degree jaw opening and closed lids. The transformation strip
uses these four states.

1  Normal painted expression
2  Porcelain cracks and the wide smile
3  Cracks, smile, hollow sockets and black ink
4  Cracks, sockets, ink, extra eyes and the jaw open 27 degrees
