"""The 'alive' layer: every character keeps moving (breathing bob, weight shift, head drift, blinks), gestures on its own words,
and plays big reactions with anticipation and overshoot. Use act() instead of ch.pose()."""
import math, random

def _spring(u, k=1.0):
    """0->1 with a small overshoot (back-out), for snappy poses"""
    u = max(0.0, min(1.0, u)); s = 1.70158*k; u -= 1; return u*u*((s+1)*u+s)+1
def _antic(u):
    """goes slightly negative first (anticipation), then springs to 1"""
    u = max(0.0, min(1.0, u))
    if u < 0.25: return -0.15*math.sin(u/0.25*math.pi)
    return _spring((u-0.25)/0.75)
def _mix(a, b, w): return tuple(x+(y-x)*w for x, y in zip(a, b))

# reaction poses: (armL, armR, lean, head(x,y,z), bob, sq) — mixed in over `dur` seconds with anticipation
REACT = {
    "jump":   ((-150, 0, -25), (-150, 0, 25), -6, (-15, 0, 0), 0.55, 1.0),
    "scared": ((-95, 0, 35), (-95, 0, -35), -12, (12, 0, 0), 0.0, 0.92),
    "flinch": ((-60, 0, 20), (-60, 0, -20), -18, (10, 0, 8), 0.0, 0.9),
    "point":  ((-10, 0, -6), (-95, 0, 6), 6, (0, 0, -8), 0.0, 1.0),
    "shrug":  ((-30, 0, -45), (-30, 0, 45), 0, (0, 0, 12), 0.08, 1.0),
    "cheer":  ((-165, 0, -15), (-165, 0, 15), -4, (-12, 0, 0), 0.35, 1.0),
    "hands_face": ((-140, 0, 40), (-140, 0, -40), 8, (8, 0, 0), 0.0, 0.95),
    "lean_in": ((-20, 0, -6), (-20, 0, 6), 14, (-6, 0, 0), 0.0, 1.0),
    "wave":   ((-10, 0, -6), (-160, 0, 10), 0, (0, 0, 6), 0.0, 1.0),
    "laugh":  ((-60, 0, 20), (-60, 0, -20), 10, (-15, 0, 0), 0.05, 1.0),
    "hold":   ((-75, 0, 12), (-75, 0, -12), 4, (10, 0, 0), 0.0, 1.0),
}

def act(ch, t, loc, yaw=0.0, base=None, talk=0.0, react=None, react_t0=0.0, react_dur=0.45, seed=0, energy=1.0, walk=0.0, legs=None, lean=0.0, head=None, still=False):
    """t: time; talk: 0..1 voice amplitude for this character right now; react: name in REACT (held after react_t0);
    walk: walk speed (0 = standing); legs: fixed leg angles (e.g. sitting) or None; energy scales the idle motion."""
    rr = random.Random(seed); ph = rr.uniform(0, 6.28); e = 0.0 if still else energy
    armL, armR = (-8, 0, -5), (-8, 0, 5)
    if base:
        armL, armR = base.get("armL", armL), base.get("armR", armR)
    hd = list(head or (0, 0, 0)); bob = 0.0; sq = 1.0; ln = lean; roll = 0.0
    # idle: breathing, weight shift, head drift
    br = math.sin(t*2.1+ph); bob += 0.012*br*e; sq *= 1.0+0.012*br*e
    roll += 2.2*math.sin(t*0.9+ph)*e; hd[2] += 7*math.sin(t*0.55+ph*1.3)*e; hd[0] += 3*math.sin(t*0.8+ph)*e
    armL = (armL[0]+3*math.sin(t*1.1+ph)*e, armL[1], armL[2]-2*e); armR = (armR[0]+3*math.sin(t*1.1+ph+1)*e, armR[1], armR[2]+2*e)
    # talking: head nods on the syllables, the hands help
    if talk > 0.15 and not still:
        g = min(1.0, talk)
        hd[0] += 6*g*math.sin(t*9.0); hd[2] += 5*g*math.sin(t*3.1+ph)
        armR = (armR[0]-35*g*(0.6+0.4*math.sin(t*4.0+ph)), armR[1], armR[2]+12*g)
        armL = (armL[0]-12*g*(0.5+0.5*math.sin(t*3.3+ph)), armL[1], armL[2]-6*g)
        ln += 4*g; bob += 0.02*g*abs(math.sin(t*4.5))
    # walking / running
    lL = lR = 0.0
    if walk > 0:
        s = math.sin(t*walk*1.9+ph); amp = min(45, 18+walk*6)
        armL, armR = (amp*s, 0, -6), (-amp*s, 0, 6); lL, lR = -amp*1.1*s, amp*1.1*s; bob += 0.06*abs(math.cos(t*walk*1.9+ph))*min(1, walk/3); ln += min(14, walk*2.5)
    if legs: lL, lR = legs
    # reactions (anticipation -> overshoot -> hold with a little shake)
    if react:
        aL, aR, rl, rh, rb, rs = REACT[react]; w = _antic((t-react_t0)/react_dur) if t >= react_t0 else 0.0
        w_ = max(0.0, min(1.15, w)); armL = _mix(armL, aL, w_); armR = _mix(armR, aR, w_); ln = ln+(rl)*w_
        hd = [hd[i]+rh[i]*w_ for i in range(3)]; sq = sq*(1+(rs-1)*w_)
        if react == "jump" or react == "cheer": bob += rb*math.sin(math.pi*max(0, min(1, (t-react_t0)/0.7)))*(1 if react == "jump" else abs(math.sin((t-react_t0)*6)))
        else: bob += rb*w_
        if react in ("scared", "hands_face") and t > react_t0+react_dur: roll += 3*math.sin(t*38); hd[2] += 3*math.sin(t*31)
        if react == "laugh": hd[0] += 8*math.sin(t*14); bob += 0.02*abs(math.sin(t*14))
    ch.pose(loc, yaw, armL=armL, armR=armR, legL=lL, legR=lR, lean=ln, head=tuple(hd), sq=sq, bob=bob, roll=roll)

def blink(t, seed=0):
    rr = random.Random(seed); per = 2.6+rr.uniform(0, 1.6); return (t+rr.uniform(0, per)) % per < 0.11
