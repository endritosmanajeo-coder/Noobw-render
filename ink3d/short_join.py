# short_join.py out.mp4 - joins the scenes of the Short, a little cleaner and brighter, and puts the sound under them
import subprocess, sys, os
os.chdir('/home/claude/p48'); L = [f'vg/{j:02d}.mkv' for j in range(11)]; assert all(os.path.exists(f) for f in L), 'missing'
open('vg/list.txt', 'w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in L))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'vg/list.txt', '-i', 'short.wav', '-map', '0:v', '-map', '1:a', '-vf', 'setpts=N/(24*TB),hqdn3d=3:2.5:5:4.5,eq=gamma=1.10:saturation=1.03', '-r', '24', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-g', '48', '-c:a', 'aac', '-b:a', '256k', '-ar', '48000', '-movflags', '+faststart', sys.argv[1]], check=True)
print(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration', '-of', 'compact', sys.argv[1]], capture_output=True, text=True).stdout)
