
_t = _s[_s.index("SHOTS = [(CUT[f.__name__], f) for f in ("):].replace("(s0, s1, s2, s3, s4, s5, s6, s7a, s7b, s7c, s8, s9, s10)", "tuple(globals()[n_] for n_ in CUT if n_ in globals())")
exec(compile(_t.replace("MODE != 'none'", "MODE not in ('none', 'events')"), 'runner', 'exec'))
