# HOW TO MAKE THIS VIDEO — FINAL GUIDE

**Everything is automated. You just need voice recordings.**

---

## STEP 1: Get voice samples from teammates (30 min)

Text Shreyashi, Aniket, Aastha:

> "Hey send me a 30-60 sec voice note reading this:
> 'The concept of gender performativity was introduced by Judith Butler
> in 1990. She argued that gender is not something we are born with
> but something we perform through daily repetitive acts. Media plays
> a crucial role in teaching us how to perform these gendered roles.'"

---

## STEP 2: Clone voices + generate audio (1 hour)

1. Go to **https://elevenlabs.io** — sign up free
2. Click **Voices > Add Voice > Instant Voice Clone**
3. Upload each person's voice note, name them: Angad, Shreyashi, Aniket, Aastha
4. Click **Speech** in sidebar
5. For each voice, paste text from the matching file:
   - `voice_angad.txt` — select Angad's voice
   - `voice_shreyashi.txt` — select Shreyashi's voice
   - `voice_aniket.txt` — select Aniket's voice
   - `voice_aastha.txt` — select Aastha's voice
6. Generate section by section (each `---` break = one generation)
7. Download each MP3 and save to `voices/` folder with these names:

```
voices/
  01_angad_cold_open.mp3
  02_shreyashi_cold_open.mp3
  03_aniket_cold_open.mp3
  04_aastha_cold_open.mp3
  05_angad_theory.mp3
  06_shreyashi_theory.mp3
  07_aastha_theory.mp3
  08_aniket_theory.mp3
  09_aniket_turing_story.mp3
  10_shreyashi_turing_analysis.mp3
  11_angad_turing_analysis.mp3
  12_aniket_brando_story.mp3
  13_shreyashi_brando_analysis.mp3
  14_angad_brando_analysis.mp3
  15_aastha_bowie_story.mp3
  16_shreyashi_bowie_analysis.mp3
  17_aniket_bowie_analysis.mp3
  18_shreyashi_serena.mp3
  19_aastha_serena_analysis.mp3
  20_aniket_diana_story.mp3
  21_shreyashi_diana_analysis.mp3
  22_aastha_rupaul.mp3
  23_angad_rupaul_analysis.mp3
  24_shreyashi_rupaul_analysis.mp3
  25_aastha_india_intro.mp3
  26_aniket_bollywood_history.mp3
  27_shreyashi_bollywood_analysis.mp3
  28_aastha_fire_story.mp3
  29_angad_fire_analysis.mp3
  30_shreyashi_lipstick_cbfc.mp3
  31_aastha_hijra_nalsa.mp3
  32_angad_synthesis.mp3
  33_shreyashi_synthesis.mp3
  34_aniket_hope.mp3
  35_aastha_closing.mp3
```

**If free tier runs out:** Use a second free account or https://play.ht

---

## STEP 3: Run the assembler (automatic)

```
python assemble_video.py
```

This automatically:
- Loads all your voice MP3s from `voices/`
- Loads trimmed YouTube clips from `clips_trimmed/`
- Loads title card images from `assets/`
- Stitches everything together in the right order
- Outputs `final_video.mp4`

---

## WHAT'S ALREADY DONE FOR YOU

| Item | Status | Location |
|------|--------|----------|
| Full script (27-page PDF) | DONE | `main.pdf` |
| 8 YouTube clips downloaded + trimmed | DONE | `clips_trimmed/` |
| 5 title card images | DONE | `assets/` |
| 4 voice text files (paste into ElevenLabs) | DONE | `voice_*.txt` |
| Video assembly script | DONE | `assemble_video.py` |
| **Your only job** | **Get voices** | `voices/` folder |

---

## EMERGENCY: If ElevenLabs doesn't work

Use their built-in voices instead of cloning:
- Pick 2 male voices (for Angad + Aniket)
- Pick 2 female voices (for Shreyashi + Aastha)
- Generate the same text, save with the same filenames
