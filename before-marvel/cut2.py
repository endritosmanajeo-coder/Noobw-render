# cut2.py - film 2: THE SPIDER QUEEN (the woman who had web shooters 21 years before Spider-Man)
FPS = 24
CUT = [('E01', 72), ('E02', 58), ('E03', 77), ('E04', 43), ('E05', 53), ('E06', 130), ('E07', 96), ('E08', 108), ('E09', 60), ('E10', 108), ('E11', 84), ('E12', 96), ('E13', 96), ('E14', 36)]
A = {}; _a = 0
for n, k in CUT: A[n] = _a / FPS; _a += k
TOTAL = _a; DUR = TOTAL / FPS
LINES = dict(e01="She had web shooters, twenty-one years before Spider-Man.", e02="And Marvel turned her into a villain.", e03="Nineteen forty-one. A scientist invents spider-web fluid.", e04="He thinks it's useless.", e05="Then, one night, they come for him.",
 e06="His wife finds the bottle. It sticks like glue. And it's strong enough to swing on.", e07="So she builds two bracelets. Puts on a mask. And jumps.", e08="The police hunt her. Because the chief of police, is the boss of the gang.", e09="She stops him with one single web.",
 e10="Three stories. Then her comic was cancelled, and everybody forgot her.", e11="Twenty years later, a boy in New York gets the same idea.", e12="And in nineteen ninety-three, Marvel finally brings her back. As a bad guy.", e13="She did it first. Her name is the Spider Queen.", e14="Tell somebody.")
if __name__ == '__main__': print(TOTAL, DUR); [print(n, round(t, 2), LINES['e' + n[1:]]) for n, t in A.items()]
