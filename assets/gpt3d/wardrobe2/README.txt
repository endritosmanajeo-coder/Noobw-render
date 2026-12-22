Noob W | Rigid A wardrobe
Open kid_ready.blend, adult_ready.blend or old_ready.blend with Blender 4.3 or later. Each includes its rigid body. Enable the desired garment collections in both viewport and render. The automatic elbow, knee and skirt drivers are already installed.

The Kid, Adult and Old folders contain one GLB per piece. Pivots.csv maps every piece to the exact parent on the supplied A body. Units are metres in Y-up, front +Z. The node is translated to its body pivot in model space. Parent with local identity, without keeping the old world translation as an extra offset. Shoulder caps attach to cap_upperarm.L/R. Boots use a separate shin shaft. The scarf and backpack follow the torso split.

To install in a scene containing an original rigid body, use Blender Python after extracting the ZIP. Set folder to the absolute path containing Attach.py.
import bpy, runpy, os
fit = runpy.run_path(os.path.join(folder,'Attach.py'))['fit']
fit(bpy.data.objects['root'], 'Kid', folder, ['hoodie','track_pants','shoe_sneaker'])

Other item keys are cardigan, puffer, track_jacket, overalls, apron, scarf, backpack, dress_skirt, shoe_dance and rain_boot. GLB alone has extended inserts and a wide skirt. The Blender drivers retract the inserts to match joint angles and reshape the skirt for rest, walking and sitting. The supplied poses assume local X flexion and the original left/right convention. For stacked outfits the track_pants_belly waistband can be hidden under tops.

Proof contains eight outfit rows with T-pose, bent elbows, sitting and hugging plus rest views. PoseTransforms.csv contains row-major world transforms in glTF coordinates. The hug uses a wider stance and adjusted arms to allow space for clothes.
Intersections.csv reports intersecting triangle pairs at 0, 45, 90 and 150 degrees of simultaneous elbow and knee flexion, upper segments hanging down. Static uses raw GLBs. Driven uses the fitted Blender controls. OwnerPairs counts the named parent only. AllPairs includes other body meshes. ProofContacts.csv covers rendered outfits. Pair counts are not penetration depths.
Clearance.csv records sampled distances from driven rest vertices to their named parent. Not all pieces meet the requested uniform clearance. Touching body boxes leave no fabric room at the sides. Clothing crosses adjacent body parts at shared edges and folded joints. Collars, hoods, bags, trim, apron details and skirt flare extend beyond 0.06 m. Check contact rows for your motion before rendering.
JointCoverage.csv checks 51 rays across each outside elbow and knee arc every 5 degrees through 150. SkirtSweep.csv checks straight leg swings from 30 degrees back through 60 forward at 1 degree intervals, including foot blocks. These checks do not certify arbitrary mocap poses or cloth-to-cloth clearance.
