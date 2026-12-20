NOOB W  /  CREATURES

Each GLB is a parented object rig. Select a mesh object and keyframe its
local transform in Object Mode. The preview poses are examples only.
The five columns show front, side, back, three-quarter and a test pose.

Pivots.csv gives rest coordinates from the model origin, then local
translations from each parent. All units are metres in glTF axes.
Convert (X,Y,Z) to (X,-Z,Y) for Blender's default glTF importer.
Bounds.csv covers all geometry including hands. The pink carpet itself
is approximately 12 m wide. View from above to see the face.

THE CUSHION
Rotate eyelids around X by about +90 degrees to blink. Rotate eyeballs
independently. Rotate jaw around X. Each upper arm carries a lower arm
and mitten. For length changes, run CushionStretch.py once in Blender's
Scripting workspace after fresh import, before keyframing. Then animate
each arm segment's Stretch shape key from 0 to 1. The helper drives the
child's local offset so the hand follows the lengthened arm. Save your
scene as a .blend to retain drivers. In other engines, multiply the
child's rest translation by (1 + 0.65 * Stretch) for each segment.

GRIPPER
The mount attaches at its top. Swing the hanger from that point below
the plate. Both jaws hinge around X. Try top +42 degrees and bottom
-66 degrees to fold the hoop toward the viewer. Teeth follow their jaws.
The purple tongue rotates independently with respect to the lower jaw.

THE GULP
Keyframe Close on each mouth separately. Zero is open, one gives a
narrow slit. Vary the timing across the twelve mouths. Squash and
stretch jelly_body from the base for a wobble.

POCKET PARENT
Rotate the two zipper halves around X in opposite directions. Start
with +17 degrees for the upper half and -16 for the lower. The baby
lifts out as one piece with its zipper ears attached. The lamp surfaces
are emissive. Add compositor glow if you want halos around them.
