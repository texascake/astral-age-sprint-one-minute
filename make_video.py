"""Assemble video.mp4 v2: 8 shots x 8s = 64s, vertical 1080x1920, H.264 + AAC.
Fix: single image input (no -loop) so zoompan emits exactly 240 frames per shot.
Each shot: slow Ken Burns zoom. Hard cuts; keyframe samples land mid-shot."""
import subprocess, glob, re

def shot_num(p):
    return int(re.search(r'shot-(\d+)-', p).group(1))
shots = sorted(glob.glob('shots/media-generation-shot-*.webp'), key=shot_num)
assert len(shots) == 8

inputs = []
filters = []
for i, s in enumerate(shots):
    inputs += ['-i', s]  # single image, no loop
    filters.append(
        f"[{i}:v]scale=2160:3840,"
        f"zoompan=z='min(1+0.00045*on,1.11)':d=240:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,"
        f"format=yuv420p,settb=AVTB[v{i}]"
    )
filters.append(''.join(f'[v{i}]' for i in range(8)) + "concat=n=8:v=1:a=0[v]")
fc = ';'.join(filters)

cmd = ['ffmpeg', '-y'] + inputs + [
    '-i', 'audio.wav',
    '-filter_complex', fc,
    '-map', '[v]', '-map', '8:a',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30',
    '-c:a', 'aac', '-b:a', '128k',
    '-t', '64', '-movflags', '+faststart',
    'video.mp4',
]
r = subprocess.run(cmd, capture_output=True, text=True)
print('exit', r.returncode)
print(r.stderr[-1500:])
