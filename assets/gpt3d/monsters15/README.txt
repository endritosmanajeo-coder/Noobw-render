NOOB W    /    15     •     SIX SILHOUETTES

GLB 2.0    +Y up    +Z forward    metres    .L = negative X
The GLBs are rigid object hierarchies. Drive local rotations by node name.
Apply the uniform scale to root or an outer placement empty. Preserve the joint translations.
The kid is 5.22 m. Scale proofs show a total monster height of 20.88 m.
The rest files keep Body Set A offsets. A native 12 m Face Wall becomes wider when scaled.
Blender maps glTF vectors (x,y,z) to (x,-z,y).

File                            Rest width × height × depth     Origin
the_tall_man.glb                4.393 × 6.864 × 1.018 m      ground centre
the_crawler.glb                 6.928 × 3.749 × 5.057 m      ground centre
the_many_armed.glb              8.668 × 6.567 × 1.570 m      ground centre
the_face_wall.glb               12.000 × 8.500 × 3.626 m      wall base
the_hollow.glb                  4.435 × 6.058 × 2.506 m      ground centre
the_stitched_giant.glb          4.387 × 7.189 × 3.144 m      ground centre

CONTROLS
• All 28 kid rigid nodes and their parent links are retained. Some are empty animation sockets.
• jaw is a head child. Positive X opens it. Try 10–30 degrees, less on the Wall.
• eyeball.L / .R face +Z. Rotate local Y to scan left and right.
• eyelid_upper.L / .R and eyelid_lower.L / .R pivot at their eye centres.
  For a blink, rotate each upper lid +39° and each lower lid -39° on X.
• The Tall Man's head and long neck shaft move together from the neck base.
• The Crawler has a 1.5 m belly clearance and a rotated rest stance. Apply local
  motion as rest quaternion multiplied by motion delta. Overwriting the rest rotations
  with an upright take changes its stance. Neck yaw can reach 180°.
• The Many-Armed has extra_1_upperarm.L, extra_1_forearm.L, extra_2_upperarm.L,
  extra_2_forearm.L and their .R partners. Animate separately or copy delayed arm motion.
• The Face Wall has a moving lower slab. The hidden body chain still drives its face.
  Its T-pose has no visible arms. Leave its body transforms at rest for wall mounting.
• The Hollow has no body under the coat. Its jaw moves the V-shaped collar.
• loose_button carries the Stitched Giant's right button, eye and lids. Swing about Z.

DATA
Pivots.csv gives reference positions with rotations zeroed and parent-local offsets.
RestTransforms.csv gives posed rest positions and local quaternion components X Y Z W.
Checks.csv gives imported bounds and root multipliers for 3×, 4× and 5× the kid's height.
Geometry.csv gives topology counts and unrotated reference dimensions.
Each *_pose.json stores absolute local rotations for the stalk pose, keyed by node.
Quaternion order in these JSON files is W X Y Z using glTF axes. Root placement is separate.
Proof contains scale, T-pose, transparent stalk and black-on-white silhouette views.
Materials use skin, skin2, cloth, teeth, bone, eye and emit as needed.
Grime is vertex colour. Preserve COLOR_0 when recolouring.
