# Video 6: "I got picked up by a giant kid... now I live in his toy box" (~65 s, sequel to The Tall Ones, standalone title)
Upgrades: 70% CU/MS on faces, characters act every shot, Kenney CC0 furniture/toys at giant scale, night lighting (nightlight + cat eyes), 60-70 s.
- [x] Script (21 lines) voices.py: N=21, DS dash=14, TK tank=12, G=3. Generating -> voices.log
- [ ] Kenney furniture/toy packs (opengameart) -> public/room/
- [ ] Giant bedroom set (scale ~25x): floor, bed, toy box, crayons, lego, toy car, nightlight, door under bed, giant cat silhouette eyes, giant eye at box lid
- [ ] assemble/timeline/shots/stills/render/mix/deliver
- [x] Voices (21), timeline 64.6 s / 41 shots, story folder src/videos/18_toybox (set.tsx, takes.ts), room kit engine/kits/room/room.tsx, stills checked + fixed.
- [x] Rendered, ending rebuilt (backwards TOYS wall), delivered out/noobw_toy_box_OUR_MUSIC.mp4 (65 s).
CAMERA RULE (learned): pos:x,y,z,r = box half-size r; camera distance ~8r (WS), ~5.8r (MS), ~4.5r (CU). az 0 = camera on +z side; el>0 = above.
