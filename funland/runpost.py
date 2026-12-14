import cv2, sys; cv2.setNumThreads(2)
only = sys.argv[1] if len(sys.argv) > 1 else None
sys.argv = ['post.py', '/home/claude/p10/out/mb', '/home/claude/p10/out/pp', '24', '-1', '1.5'] + ([only] if only else [])
exec(open('/home/claude/bl/post.py').read())
