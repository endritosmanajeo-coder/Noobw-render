NOOB W   /   22B
20 sculpted hairstyles for the Version A rigid kid

Attachment
All measurements are in metres. The GLBs use +Y up and +Z forward.
Each file contains one hair mesh with a single root positioned at the
neck pivot (0, 4, 0). In Blender that point is (0, 0, 4).

With the body in its rest pose, parent the hair to head, clear the parent
inverse and zero the local location and rotation. Leave scale at 1.
A head turn will carry the hair. If you import at the scene origin for a
fit check, the translation is already present. Do not add another 4 m.

Materials
hair is the primary colour. hair2 is a second colour or accessory on
styles that use it. No image textures, cameras, scripts or clips.

Two fits
0   Default. Use for the ordinary kid face.
1   Clear_Temples. Use this shape key for the monster transformation.
    In Blender select the hair mesh and open Object Data Properties,
    Shape Keys, Clear_Temples. Set Value to 1. This sweeps the hair away
    from the extra eyes and cheeks without changing its attachment point.
    No keyframes are included. In a glTF viewer use morph weight 0 or 1.

The forehead and temple eyes in 16B extend past the normal facial
rectangle. Use the second fit with extra_eyes on every style. Also use it
with the extra-wide smile on 05 and 19, and the jaw on 16 and 19.
The two rigs share the same head socket. Keep the face pieces on the head
itself. Do not parent them to the changing hair mesh.

Verification
The fitted head is the rigid Version A cylinder, radius 0.62, height 1.20,
top at 5.22, bottom at 4.02 and rounded edges of 0.22. Default mesh checks
include the central 1.00 m of the face from 4.12 to 5.00 on the front.
Both fits were checked against the kid. The Clear_Temples fit was also
tested against each of the ten 16B overlays at rest in Blender. Long
hair is rigid and follows the head. Check extreme head turns and shoulder
poses in your shot, particularly on the braids, waves and ponytail.

Proof
Individual PNGs provide front and side views. The full-body sheets and
transformation sheet follow file order, five columns per row. The body
and ordinary eyes and mouth are staging references only.

Rest dimensions in metres
File                           Width    Height   Depth    Triangles
01_wave_quiff.glb              1.6718  1.3658  1.5465    14000
02_orbital_buns.glb            2.0644  1.4629  1.3940    20144
03_storm_spikes.glb            1.9766  1.6039  1.8304    23240
04_twin_braids.glb             1.8848  1.9788  1.6803    22768
05_cloud_afro.glb              2.1403  1.4834  2.1005    26600
06_rounded_bob.glb             1.7807  1.3400  1.6137    26320
07_flame_mohawk.glb            1.3939  1.5525  1.7759    17080
08_silver_knot.glb             1.5320  1.5357  2.1194    19868
09_ribbon_tails.glb            2.6794  1.3250  1.5726    18424
10_classic_side_part.glb       1.6739  1.1295  1.4760    16464
11_mermaid_waves.glb           2.3160  2.5900  2.3979    25880
12_high_ponytail.glb           1.6749  2.1831  2.3282    19244
13_low_fade.glb                1.4099  0.8743  1.3460    13384
14_braided_crown.glb           1.7708  1.1166  2.2740    22736
15_undercut.glb                1.7079  1.4208  1.4256    16408
16_corkscrew_curls.glb         2.0742  1.3119  1.7710    21512
17_silver_sides.glb            1.8151  0.9278  1.2185    15400
18_double_puffs.glb            2.7114  1.4191  1.4885    23576
19_feathered_shag.glb          2.0534  1.4958  1.9214    25536
20_victory_rolls.glb           1.8818  1.6789  2.2110    21020
