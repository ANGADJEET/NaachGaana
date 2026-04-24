"""Download the 3 missing clips: Diana, RuPaul, Kabir Singh."""
import subprocess, os, sys, glob

CLIPS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips")
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except:
    FFMPEG = "ffmpeg"

CLIPS = [
    ("08_diana_panorama",
     "https://www.youtube.com/watch?v=PtJ4KMYKkiI",
     "Diana - three of us in this marriage"),
    ("09_rupaul_born_naked",
     "https://www.youtube.com/shorts/qMUNIF4SObM",
     "RuPaul - born naked rest is drag"),
    ("10_kabir_singh_slap",
     "https://www.youtube.com/shorts/5QcWoqC0nz0",
     "Kabir Singh slap scene"),
]

for name, url, desc in CLIPS:
    outpath = os.path.join(CLIPS_DIR, f"{name}.mp4")
    if os.path.exists(outpath):
        print(f"[SKIP] {name}")
        continue
    print(f"\n>> {name}: {desc}")
    dl_path = os.path.join(CLIPS_DIR, f"{name}.%(ext)s")
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--ffmpeg-location", os.path.dirname(FFMPEG),
        "-f", "best[ext=mp4]/best",
        "-o", dl_path,
        "--no-playlist",
        url
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if r.returncode != 0:
        print(f"   [FAIL] {r.stderr[-200:]}")
    else:
        found = glob.glob(os.path.join(CLIPS_DIR, f"{name}.*"))
        found = [f for f in found if not f.endswith('.part')]
        if found and found[0] != outpath:
            os.rename(found[0], outpath)
        if os.path.exists(outpath):
            mb = os.path.getsize(outpath)/1048576
            print(f"   [OK] {mb:.1f} MB")

print("\n--- CHECK ---")
for name, _, _ in CLIPS:
    p = os.path.join(CLIPS_DIR, f"{name}.mp4")
    exists = "OK" if os.path.exists(p) else "MISSING"
    print(f"  {exists}: {name}")
