# cast38.py: everybody who plays in NEVER TAKE OFF YOUR SHOES. exec() inside shots.py after reset_scene
import bootland as BL, story37 as ST, doubletown as DT, townsfolk as TF, face3d as F3, bedroom as BR; from bedroom import Kit, T, ball, lathe, curve, prism, cbox, torus
BM = BL.mats(); N = Kid('noob', TN.NOOB, 0.8); DA = make_dad(); MO = make_mom(); LU = ST.Lulu(); FO = TF.people(['baker', 'granny', 'guard', 'otto', 'pim', 'zig', 'clerk']); BA, GR, GU, OT, PI_K, ZI, CL = (FO[k] for k in ('baker', 'granny', 'guard', 'otto', 'pim', 'zig', 'clerk'))
[F3.upgrade(k_) for k_ in (N, DA, MO, BA, GR, GU, OT, PI_K, ZI, CL)]; BL.wear(N, BM, fake=False, lock=True); [BL.wear(k_, BM) for k_ in (DA, MO, LU.c, BA, GR, GU, OT, PI_K, ZI, CL)]
WI, WO, WA, WM, WE, WT, WD = (BL.upper(q) for q in ('willow', 'wolf', 'wanda', 'wim', 'wendy', 'walt', 'woody')); BB = BL.baby(BM); DG = BL.Dog(BM)
CAST = dict(N=N, DA=DA, MO=MO, LU=LU.c, BA=BA, GR=GR, GU=GU, OT=OT, PI=PI_K, ZI=ZI, CL=CL, WI=WI, WO=WO, WA=WA, WM=WM, WE=WE, WT=WT, WD=WD, BB=BB)
