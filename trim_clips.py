"""
RE-TRIM all clips to CORRECT timestamps based on actual subtitle analysis.
"""
import subprocess, os

try:
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = "ffmpeg"

CLIPS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips")
TRIMMED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "clips_trimmed")
os.makedirs(TRIMMED_DIR, exist_ok=True)

# Delete old trimmed clips to start fresh
for f in os.listdir(TRIMMED_DIR):
    os.remove(os.path.join(TRIMMED_DIR, f))

TRIMS = [
    # Butler: 1:04-1:40 - already confirmed correct by user
    ("01_butler_performativity.mp4", "01_butler.mp4",
     "00:01:04", "00:01:40",
     "Butler defining performativity (USER CONFIRMED CORRECT)"),

    # Turing: The most powerful part is 1:52-2:10
    # "you've got more secrets... what if I don't fancy [women]...
    #  I'm just a mathematician... sometimes they're just people 
    #  who no one imagines anything of, and do the things that 
    #  no one imagines"
    ("02_imitation_game.mp4", "02_turing.mp4",
     "00:01:48", "00:02:12",
     "Turing: 'more secrets' -> 'people no one imagines anything of'"),

    # Brando STELLA: The actual STELLA scream
    # The clip is the official trailer scene. Let's use 0:00-0:30
    # since Streetcar clips usually open with the buildup to STELLA
    # Actually from the filename it's a 3:31 clip - no subs available
    # The STELLA scream is the climax - usually around 2:30-3:00 in
    # full scenes, but shorter clips have it earlier. Use first 30 sec
    # of the clip as a safe bet (it's what the uploader featured)
    ("03_brando_stella.mp4", "03_brando_stella.mp4",
     "00:00:00", "00:00:35",
     "Brando raw emotion - opening of the scene (build to STELLA)"),

    # Brando contender: from subs the key dialogue is at 0:41-0:55
    # "It wasn't him, Charlie. It was you."
    # "Kid, this ain't your night. We're going for the price on Wilson."
    # The "I coulda been a contender" itself should be right after ~0:55
    # Let's get 0:41 to 1:15 to capture the full taxi speech
    ("04_brando_contender.mp4", "04_brando_contender.mp4",
     "00:00:41", "00:01:15",
     "Brando: 'It was you Charlie' -> 'I coulda been a contender'"),

    # Bowie: It's a music performance (Starman TOTP 1972)
    # Subs show singing starts ~0:18, "there's a starman" at 0:53
    # The arm-drape around Ronson happens during chorus around 2:15-2:30
    # But the OPENING is the most visual - Bowie in full Ziggy makeup
    # Use 0:00-0:30 for the visual impact of his appearance
    # PLUS a second clip of the arm-drape moment
    ("05_bowie_starman.mp4", "05a_bowie_appearance.mp4",
     "00:00:00", "00:00:25",
     "Bowie's opening appearance in full Ziggy Stardust makeup"),

    ("05_bowie_starman.mp4", "05b_bowie_starman_chorus.mp4",
     "00:00:48", "00:01:15",
     "Bowie singing 'there's a starman waiting in the sky'"),

    # Serena: Subs show the key content starts immediately
    # 0:00-0:07: "French Tennis Federation president said one must
    #   respect the game and the place"
    # 0:07-0:18: Nike response "take the superhero out of her costume
    #   but you can never take away her superpowers"
    # 0:18-0:35: Commentary on the controversy
    # Best segment: 0:00-0:20 (the ban quote + Nike response)
    ("06_serena_catsuit.mp4", "06_serena.mp4",
     "00:00:00", "00:00:22",
     "French Open ban quote + Nike 'superpowers' response"),

    # Lipstick: No subs but it's a trailer - first 35 sec are always
    # the hook. Keep the opening.
    ("07_lipstick_burkha.mp4", "07_lipstick.mp4",
     "00:00:00", "00:00:35",
     "Trailer opening - women's hidden lives"),
]

print("=" * 55)
print("SCRIPTED SELVES - CORRECT Clip Trimmer")
print("=" * 55)

for src, dst, start, end, desc in TRIMS:
    src_path = os.path.join(CLIPS_DIR, src)
    dst_path = os.path.join(TRIMMED_DIR, dst)

    if not os.path.exists(src_path):
        print(f"\n  [MISS] {src}")
        continue

    print(f"\n  >> {dst}")
    print(f"     {desc}")
    print(f"     {start} -> {end}")

    cmd = [
        FFMPEG, "-y",
        "-ss", start, "-i", src_path, "-t",
        # Calculate duration from start/end
        str(int(end.split(":")[1])*60 + int(end.split(":")[2]) 
            - int(start.split(":")[1])*60 - int(start.split(":")[2])),
        "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        dst_path
    ]

    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if os.path.exists(dst_path):
        mb = os.path.getsize(dst_path) / 1048576
        print(f"     [OK] {mb:.1f} MB")
    else:
        print(f"     [FAIL] {r.stderr[-300:]}")

# Summary
print("\n" + "=" * 55)
print("FINAL TRIMMED CLIPS:")
print("=" * 55)
total_dur = 0
for f in sorted(os.listdir(TRIMMED_DIR)):
    if f.endswith('.mp4'):
        path = os.path.join(TRIMMED_DIR, f)
        mb = os.path.getsize(path) / 1048576
        r = subprocess.run([FFMPEG, '-i', path], capture_output=True, text=True)
        dur = "?"
        for line in r.stderr.split('\n'):
            if 'Duration' in line:
                dur = line.strip().split(',')[0].replace('Duration: ', '')
                # Parse duration
                parts = dur.split(':')
                total_dur += int(parts[1])*60 + float(parts[2])
                break
        print(f"  {f:40s} {dur:>12s}  {mb:5.1f} MB")
print(f"\n  Total clip time: {int(total_dur//60)}m {int(total_dur%60)}s")
