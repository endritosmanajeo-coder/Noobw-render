# nighttown_fx.py - 23 Dec 2026: the things of nighttown.py that move or break (work in progress)
import math, random
import numpy as np
import bpy
from nighttown_kit import *
def prepare(H, PLAN, DAD):
    H['crush'] = {}
    for k, e in H['house'].items():
        h = e['h']
        if h.sp.get('crush'):
            K = Kit(f'tiles{k}', h.warp); M, C = h.tiles; from nighttown_house import TILE; K.many(TILE, H['m']['roof'], M, C, np.random.default_rng(k).uniform(0, 5, (len(M), 2))); K.make(None, h.M0); K = Kit(f'deck{k}', h.warp); h.deck(h.F, h.L, h.Sl, K=K); K.make(None, h.M0)
def crush(H, k, point, t): pass
def bend(H, i, k): pass
def shutter(H, t): pass
def home(H): pass
