"""NOOB W Ep9 — 99 Nights: THE OWL. Stay still... the pro can't. python3 scene9.py stills t1,t2 | frames a b"""
import bpy, math, sys, os, json, random
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import *
from world import text3d
from blocky import mat, rbox
TL = json.load(open(os.path.join(HERE, "timeline.json"))); L = {int(k): v for k, v in TL["lines"].items()}; D = {int(k): v for k, v in TL["dur"].items()}; EV = TL["ev"]; END = TL["end"]
AMP = json.load(open(os.path.join(HERE, "amp.json")))
COLD, LAND, TWITCH, RED, GRAB = (EV[k] for k in ("cold_end", "land", "twitch", "red", "grab"))
T = [L[i] for i in range(8)]
R = math.radians
PRO0 = Vector((1.5, -1.7, 0)); NOOBP = Vector((-2.0, -1.4, 0)); OWLP = Vector((3.3, 3.4, 0)); OWL_SKY = Vector((9.0, 14.0, 16.0)); SKY = Vector((-14.0, 40.0, 0)); CHOP = Vector((-7.0, 8.0, 0))
def yaw_to(a, b): v = b-a; return math.degrees(math.atan2(v.x, -v.y))
