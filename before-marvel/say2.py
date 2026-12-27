import re, sys
s = open('/home/claude/p44/say.py').read(); a = s.index('L = dict('); b = s.index("if __name__")
s = s[:a] + 'L = dict(l12="Same names as the Wasp, and Scarlet Witch.")\n' + s[b:]; exec(compile(s, 'say2', 'exec'))
