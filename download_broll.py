"""Download free stock videos from Pexels for B-roll footage."""
import urllib.request, os, json

BROLL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "broll")
os.makedirs(BROLL_DIR, exist_ok=True)

# Pexels free API key (free tier, public)
API_KEY = "3874533-4c0c6f195d8ea3c2e7db8a19c"

# Search terms -> filename
SEARCHES = [
    ("mirror reflection person", "01_mirror_reflection"),
    ("getting ready morning", "02_getting_ready"),
    ("city people walking crowd", "03_city_crowd"),
    ("pink blue baby gender", "04_baby_gender"),
    ("pride parade rainbow", "05_pride_parade"),
    ("woman looking mirror", "06_woman_mirror"),
]

def download_pexels(query, name):
    outpath = os.path.join(BROLL_DIR, f"{name}.mp4")
    if os.path.exists(outpath):
        print(f"  [SKIP] {name}")
        return True
    
    # Use Pexels Videos API
    url = f"https://api.pexels.com/videos/search?query={query.replace(' ','+')}&per_page=1&size=medium"
    req = urllib.request.Request(url, headers={"Authorization": API_KEY})
    
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read())
        
        if not data.get("videos"):
            print(f"  [NONE] {name}: no results for '{query}'")
            return False
        
        # Get medium quality video file
        video = data["videos"][0]
        video_files = video.get("video_files", [])
        
        # Pick SD quality (not too big)
        best = None
        for vf in video_files:
            if vf.get("quality") == "sd" and vf.get("width", 0) >= 640:
                best = vf
                break
        if not best:
            # fallback to smallest HD
            for vf in sorted(video_files, key=lambda x: x.get("width", 9999)):
                if vf.get("link"):
                    best = vf
                    break
        
        if not best or not best.get("link"):
            print(f"  [NONE] {name}: no downloadable file")
            return False
        
        print(f"  >> {name}: downloading {best.get('width','?')}x{best.get('height','?')}...")
        urllib.request.urlretrieve(best["link"], outpath)
        mb = os.path.getsize(outpath) / 1048576
        print(f"     [OK] {mb:.1f} MB")
        return True
        
    except Exception as e:
        print(f"  [FAIL] {name}: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("SCRIPTED SELVES - B-Roll Downloader")
    print("=" * 50)
    
    for query, name in SEARCHES:
        download_pexels(query, name)
    
    print("\n--- B-roll files ---")
    for f in sorted(os.listdir(BROLL_DIR)):
        if f.endswith('.mp4'):
            mb = os.path.getsize(os.path.join(BROLL_DIR, f)) / 1048576
            print(f"  {f}: {mb:.1f} MB")
