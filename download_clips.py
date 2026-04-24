"""
Download all YouTube clips for the Scripted Selves video essay.
"""
import subprocess, os, sys, glob

CLIPS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips")
os.makedirs(CLIPS_DIR, exist_ok=True)

# Get ffmpeg from imageio_ffmpeg
try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"[OK] ffmpeg: {FFMPEG}")
except ImportError:
    FFMPEG = "ffmpeg"
    print("[WARN] imageio_ffmpeg not found, hoping ffmpeg is in PATH")

CLIPS = [
    ("01_butler_performativity",
     "https://www.youtube.com/watch?v=Bo7o2LYATDc",
     None, None,
     "Butler - Your Behavior Creates Your Gender (Big Think)"),

    ("02_imitation_game",
     "https://www.youtube.com/watch?v=nuPZUUED5uk",
     None, None,
     "Imitation Game - Turing interrogation"),

    ("03_brando_stella",
     "https://www.youtube.com/watch?v=RjnkPQEX1O0",
     None, None,
     "Streetcar Named Desire - STELLA scene"),

    ("04_brando_contender",
     "https://www.youtube.com/watch?v=3LElmd_U5eo",
     None, None,
     "On the Waterfront - I coulda been a contender"),

    ("05_bowie_starman",
     "https://www.youtube.com/watch?v=RPj2-jV_G_U",
     None, None,
     "Bowie - Starman TOTP 1972"),

    ("06_serena_catsuit",
     "https://www.youtube.com/watch?v=R9Z8tD8mHq8",
     None, None,
     "Serena Williams catsuit ban"),

    ("07_lipstick_burkha",
     "https://www.youtube.com/watch?v=k5jY2oZ0J6Q",
     "0:00", "0:40",
     "Lipstick Under My Burkha trailer"),
]

def download_clip(name, url, start, end, desc):
    outpath = os.path.join(CLIPS_DIR, f"{name}.mp4")
    if os.path.exists(outpath):
        print(f"  [SKIP] {name} already exists")
        return True

    print(f"\n  >> {name}: {desc}")
    print(f"     URL: {url}")

    # Download with yt-dlp using ffmpeg from imageio
    dl_path = os.path.join(CLIPS_DIR, f"{name}.%(ext)s")
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--ffmpeg-location", os.path.dirname(FFMPEG),
        "-f", "best[ext=mp4]/best",
        "-o", dl_path,
        "--no-playlist",
        url
    ]

    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if r.returncode != 0:
            print(f"     [FAIL] {r.stderr[-300:]}")
            return False
    except subprocess.TimeoutExpired:
        print(f"     [FAIL] Timed out")
        return False

    # Find the downloaded file (might be .mp4, .webm, .mkv etc)
    downloaded = glob.glob(os.path.join(CLIPS_DIR, f"{name}.*"))
    downloaded = [f for f in downloaded if not f.endswith('.part')]
    if not downloaded:
        print(f"     [FAIL] No file found after download")
        return False
    
    dl_file = downloaded[0]

    # Trim if needed
    if start and end:
        trimmed = os.path.join(CLIPS_DIR, f"{name}_trimmed.mp4")
        trim_cmd = [FFMPEG, "-y", "-i", dl_file, "-ss", start, "-to", end, "-c", "copy", trimmed]
        subprocess.run(trim_cmd, capture_output=True, timeout=60)
        if os.path.exists(trimmed):
            os.remove(dl_file)
            os.rename(trimmed, outpath)
        else:
            if dl_file != outpath:
                os.rename(dl_file, outpath)
    else:
        if dl_file != outpath:
            os.rename(dl_file, outpath)

    if os.path.exists(outpath):
        mb = os.path.getsize(outpath) / 1048576
        print(f"     [OK] {mb:.1f} MB")
        return True
    return False

if __name__ == "__main__":
    print("=" * 50)
    print("SCRIPTED SELVES - Clip Downloader")
    print("=" * 50)

    results = []
    for args in CLIPS:
        ok = download_clip(*args)
        results.append((args[0], ok))

    print("\n" + "=" * 50)
    print("SUMMARY")
    print("=" * 50)
    for name, ok in results:
        print(f"  {'OK' if ok else 'FAIL':>4}  {name}")
    
    ok_count = sum(1 for _, ok in results if ok)
    print(f"\n{ok_count}/{len(results)} clips downloaded to {CLIPS_DIR}")
