"""
SCRIPTED SELVES — Video Assembler
Combines: trimmed clips + voiceover audio + title cards + background music
into the final video essay MP4.

USAGE:
  1. Put generated voice MP3s in voices/ folder (named by section order)
  2. Run: python assemble_video.py
  3. Output: final_video.mp4
"""
import os, sys, glob
from moviepy import *

BASE = os.path.dirname(os.path.abspath(__file__))
CLIPS = os.path.join(BASE, "clips_trimmed")
ASSETS = os.path.join(BASE, "assets")
VOICES = os.path.join(BASE, "voices")
OUTPUT = os.path.join(BASE, "final_video.mp4")

# Video dimensions
W, H = 1920, 1080
FPS = 30

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)


def make_color_clip(duration, color=BLACK, size=(W, H)):
    """Create a solid color background clip."""
    return ColorClip(size=size, color=color, duration=duration)


def make_text_clip(text, duration, fontsize=48, color='white', position='center'):
    """Create a text overlay clip."""
    return (TextClip(
        text=text, font_size=fontsize, color=color,
        font="Arial", text_align="center",
        size=(W - 200, None), method="caption"
    ).with_duration(duration)
     .with_position(position))


def load_title_card(name, duration=3.0):
    """Load a title card image as a video clip."""
    # Find the title card file
    matches = glob.glob(os.path.join(ASSETS, f"*{name}*"))
    if matches:
        return (ImageClip(matches[0])
                .resized((W, H))
                .with_duration(duration))
    else:
        # Fallback: black screen with text
        bg = make_color_clip(duration)
        txt = make_text_clip(name.upper().replace("_", " "), duration, fontsize=72)
        return CompositeVideoClip([bg, txt])


def load_clip(filename):
    """Load a trimmed video clip, resized to output dimensions."""
    path = os.path.join(CLIPS, filename)
    if not os.path.exists(path):
        print(f"  [WARN] Clip not found: {filename}")
        return None
    clip = VideoFileClip(path)
    # Resize maintaining aspect ratio, pad to fill frame
    return clip.resized(height=H).with_position("center")


def load_voice(filename):
    """Load a voice audio file."""
    path = os.path.join(VOICES, filename)
    if not os.path.exists(path):
        print(f"  [WARN] Voice not found: {filename}")
        return None
    return AudioFileClip(path)


def voice_over_black(voice_file, label=""):
    """Create a clip: voice audio over black screen with speaker label."""
    audio = load_voice(voice_file)
    if audio is None:
        return None
    dur = audio.duration
    bg = make_color_clip(dur)
    if label:
        txt = make_text_clip(label, dur, fontsize=36, 
                            color='#888888', position=('center', 0.85))
        clip = CompositeVideoClip([bg, txt])
    else:
        clip = bg
    return clip.with_audio(audio)


def voice_over_clip(voice_file, video_clip, label=""):
    """Play voice audio over a video clip. Loops/trims video to match audio."""
    audio = load_voice(voice_file)
    if audio is None:
        return None
    dur = audio.duration
    
    # If video shorter than audio, loop it
    if video_clip.duration < dur:
        video_clip = video_clip.looped(duration=dur)
    else:
        video_clip = video_clip.subclipped(0, dur)
    
    if label:
        txt = make_text_clip(label, dur, fontsize=32,
                            color='#aaaaaa', position=('center', 0.9))
        comp = CompositeVideoClip([video_clip.resized((W, H)), txt])
    else:
        comp = video_clip.resized((W, H))
    
    return comp.with_audio(audio)


def build_video():
    """Build the complete video essay."""
    print("=" * 55)
    print("SCRIPTED SELVES - Video Assembler")
    print("=" * 55)
    
    # Check voices folder
    if not os.path.exists(VOICES):
        os.makedirs(VOICES)
        print(f"\n[!] Created {VOICES} folder.")
        print("    Put your voice MP3 files there with these names:")
        print()
        for f in VOICE_FILES:
            print(f"    {f}")
        print("\n    Then run this script again.")
        return
    
    voice_files = sorted(glob.glob(os.path.join(VOICES, "*.mp3")))
    if not voice_files:
        print(f"\n[!] No MP3 files found in {VOICES}")
        print("    Generate voices from ElevenLabs and save as MP3s.")
        print("    Name them in order: 01_angad_cold_open.mp3, etc.")
        return
    
    print(f"\n  Found {len(voice_files)} voice files")
    for f in voice_files:
        print(f"    {os.path.basename(f)}")
    
    segments = []
    
    # ===== SEGMENT 1: BUTLER CLIP (opens the video) =====
    print("\n  Building: Butler clip...")
    butler = load_clip("01_butler.mp4")
    if butler:
        segments.append(butler)
    
    # ===== SEGMENT 2: COLD OPEN VOICES over black =====
    print("  Building: Cold open voiceovers...")
    cold_open_voices = sorted(glob.glob(os.path.join(VOICES, "*cold_open*")))
    for vf in cold_open_voices:
        name = os.path.basename(vf).replace(".mp3", "").replace("_", " ").title()
        seg = voice_over_black(os.path.basename(vf), label=name)
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 3: MAIN TITLE CARD =====
    print("  Building: Title card...")
    segments.append(load_title_card("title_card_main", duration=3.5))
    
    # ===== SEGMENT 4: THEORY VOICES =====
    print("  Building: Theory section voiceovers...")
    theory_voices = sorted(glob.glob(os.path.join(VOICES, "*theory*")))
    for vf in theory_voices:
        name = os.path.basename(vf).replace(".mp3", "").replace("_", " ").title()
        seg = voice_over_black(os.path.basename(vf), label=name)
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 5: ACT 2 TITLE CARD =====
    print("  Building: Act 2 - The Male Script...")
    segments.append(load_title_card("title_card_act2", duration=2.5))
    
    # ===== SEGMENT 6: TURING =====
    turing_voices = sorted(glob.glob(os.path.join(VOICES, "*turing*")))
    # Play first turing voice over black, then clip, then analysis voices
    if turing_voices:
        seg = voice_over_black(os.path.basename(turing_voices[0]), 
                              label="Turing Story")
        if seg:
            segments.append(seg)
    
    turing_clip = load_clip("02_turing.mp4")
    if turing_clip:
        segments.append(turing_clip)
    
    for vf in turing_voices[1:]:
        name = os.path.basename(vf).replace(".mp3", "").replace("_", " ").title()
        seg = voice_over_black(os.path.basename(vf), label=name)
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 7: BRANDO =====
    print("  Building: Brando section...")
    brando_voices = sorted(glob.glob(os.path.join(VOICES, "*brando*")))
    if brando_voices:
        seg = voice_over_black(os.path.basename(brando_voices[0]),
                              label="Brando Story")
        if seg:
            segments.append(seg)
    
    stella = load_clip("03_brando_stella.mp4")
    if stella:
        segments.append(stella)
    contender = load_clip("04_brando_contender.mp4")
    if contender:
        segments.append(contender)
    
    for vf in brando_voices[1:]:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 8: BOWIE =====
    print("  Building: Bowie section...")
    bowie_voices = sorted(glob.glob(os.path.join(VOICES, "*bowie*")))
    
    bowie_a = load_clip("05a_bowie_appearance.mp4")
    if bowie_a:
        segments.append(bowie_a)
    bowie_b = load_clip("05b_bowie_starman_chorus.mp4")
    if bowie_b:
        segments.append(bowie_b)
    
    for vf in bowie_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 9: ACT 3 TITLE CARD =====
    print("  Building: Act 3 - The Female Script...")
    segments.append(load_title_card("title_card_act3", duration=2.5))
    
    # ===== SEGMENT 10: SERENA =====
    serena_voices = sorted(glob.glob(os.path.join(VOICES, "*serena*")))
    for vf in serena_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    serena = load_clip("06_serena.mp4")
    if serena:
        segments.append(serena)
    
    # ===== SEGMENT 11: DIANA =====
    diana_voices = sorted(glob.glob(os.path.join(VOICES, "*diana*")))
    for vf in diana_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 12: RUPAUL =====
    rupaul_voices = sorted(glob.glob(os.path.join(VOICES, "*rupaul*")))
    for vf in rupaul_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 13: ACT 4 TITLE CARD =====
    print("  Building: Act 4 - The Desi Script...")
    segments.append(load_title_card("title_card_act4", duration=2.5))
    
    # ===== SEGMENT 14: BOLLYWOOD + KABIR SINGH =====
    bollywood_voices = sorted(glob.glob(os.path.join(VOICES, "*bollywood*")) +
                              glob.glob(os.path.join(VOICES, "*kabir*")) +
                              glob.glob(os.path.join(VOICES, "*india*")) +
                              glob.glob(os.path.join(VOICES, "*desi*")))
    for vf in bollywood_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 15: LIPSTICK =====
    lipstick = load_clip("07_lipstick.mp4")
    if lipstick:
        segments.append(lipstick)
    
    lipstick_voices = sorted(glob.glob(os.path.join(VOICES, "*lipstick*")) +
                             glob.glob(os.path.join(VOICES, "*fire*")) +
                             glob.glob(os.path.join(VOICES, "*hijra*")) +
                             glob.glob(os.path.join(VOICES, "*nalsa*")))
    for vf in lipstick_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 16: ACT 5 TITLE CARD =====
    print("  Building: Act 5 - Synthesis...")
    segments.append(load_title_card("title_card_act5", duration=2.5))
    
    # ===== SEGMENT 17: SYNTHESIS + CLOSING =====
    synth_voices = sorted(glob.glob(os.path.join(VOICES, "*synth*")) +
                          glob.glob(os.path.join(VOICES, "*closing*")) +
                          glob.glob(os.path.join(VOICES, "*hope*")) +
                          glob.glob(os.path.join(VOICES, "*final*")))
    for vf in synth_voices:
        seg = voice_over_black(os.path.basename(vf))
        if seg:
            segments.append(seg)
    
    # ===== SEGMENT 18: END CARD =====
    print("  Building: End card...")
    end_bg = make_color_clip(6)
    end_quote = make_text_clip(
        '"Gender is not something one is,\nit is something one does."\n\n'
        '- Judith Butler, Gender Trouble (1990)\n\n\n'
        'SCRIPTED SELVES\n'
        'Angad . Shreyashi . Aniket . Aastha',
        duration=6, fontsize=42, color='white'
    )
    segments.append(CompositeVideoClip([end_bg, end_quote]))
    
    # ===== FILTER OUT NONE =====
    segments = [s for s in segments if s is not None]
    
    if not segments:
        print("\n[!] No segments to assemble!")
        return
    
    print(f"\n  Assembling {len(segments)} segments...")
    
    # Add 0.5s crossfade transitions
    final = concatenate_videoclips(segments, method="compose")
    
    # Calculate total duration
    total = final.duration
    mins = int(total // 60)
    secs = int(total % 60)
    print(f"  Total duration: {mins}m {secs}s")
    
    # Write output
    print(f"\n  Exporting to: {OUTPUT}")
    print(f"  This will take a few minutes...\n")
    
    final.write_videofile(
        OUTPUT,
        fps=FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="4000k",
        preset="medium",
        threads=4
    )
    
    final.close()
    
    size_mb = os.path.getsize(OUTPUT) / 1048576
    print(f"\n  DONE! {OUTPUT}")
    print(f"  Size: {size_mb:.0f} MB")
    print(f"  Duration: {mins}m {secs}s")


# Expected voice file naming convention
VOICE_FILES = [
    "01_angad_cold_open.mp3",
    "02_shreyashi_cold_open.mp3",
    "03_aniket_cold_open.mp3",
    "04_aastha_cold_open.mp3",
    "05_angad_theory.mp3",
    "06_shreyashi_theory.mp3",
    "07_aastha_theory.mp3",
    "08_aniket_theory.mp3",
    "09_aniket_turing_story.mp3",
    "10_shreyashi_turing_analysis.mp3",
    "11_angad_turing_analysis.mp3",
    "12_aniket_brando_story.mp3",
    "13_shreyashi_brando_analysis.mp3",
    "14_angad_brando_analysis.mp3",
    "15_aastha_bowie_story.mp3",
    "16_shreyashi_bowie_analysis.mp3",
    "17_aniket_bowie_analysis.mp3",
    "18_shreyashi_serena.mp3",
    "19_aastha_serena_analysis.mp3",
    "20_aniket_diana_story.mp3",
    "21_shreyashi_diana_analysis.mp3",
    "22_aastha_rupaul.mp3",
    "23_angad_rupaul_analysis.mp3",
    "24_shreyashi_rupaul_analysis.mp3",
    "25_aastha_india_intro.mp3",
    "26_aniket_bollywood_history.mp3",
    "27_shreyashi_bollywood_analysis.mp3",
    "28_aastha_fire_story.mp3",
    "29_angad_fire_analysis.mp3",
    "30_shreyashi_lipstick_cbfc.mp3",
    "31_aastha_hijra_nalsa.mp3",
    "32_angad_synthesis.mp3",
    "33_shreyashi_synthesis.mp3",
    "34_aniket_hope.mp3",
    "35_aastha_closing.mp3",
]

if __name__ == "__main__":
    build_video()
