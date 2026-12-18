#!/usr/bin/env python3
"""Multi-Character Humanoid Emotional Voice Director for Shadow-Puppet Mythology Pro.
Automatically switches neural voice, gender, pitch, speaking rate, and dramatic pause
on every single dialogue turn so Narrator, Male, Female, Elder, and Divine voices
never sound robotic or identical.
"""

import argparse, json, os, subprocess, wave

EMOTION_MODS = {
    "awe":     {"rate_delta": -6,  "pitch_delta": -6,  "pause": 0.40},
    "wrath":   {"rate_delta": 8,   "pitch_delta": 4,   "pause": 0.16},
    "whisper": {"rate_delta": -10, "pitch_delta": -4,  "pause": 0.36},
    "grief":   {"rate_delta": -12, "pitch_delta": -8,  "pause": 0.48},
    "warning": {"rate_delta": 4,   "pitch_delta": 2,   "pause": 0.24},
    "divine":  {"rate_delta": -8,  "pitch_delta": -12, "pause": 0.42},
    "mystery": {"rate_delta": -4,  "pitch_delta": -4,  "pause": 0.30},
    "triumph": {"rate_delta": 6,   "pitch_delta": 6,   "pause": 0.22},
}

DEFAULT_CAST = {
    "NARRATOR": {"voice": "hi-IN-MadhurNeural",   "base_pitch": -14, "base_rate": 0},
    "WARRIOR":  {"voice": "en-IN-PrabhatNeural",  "base_pitch": 4,   "base_rate": 4},
    "QUEEN":    {"voice": "hi-IN-SwaraNeural",    "base_pitch": 6,   "base_rate": 2},
    "SAGE":     {"voice": "hi-IN-MadhurNeural",   "base_pitch": -22, "base_rate": -8},
    "DEMON":    {"voice": "en-IN-PrabhatNeural",  "base_pitch": -28, "base_rate": -6},
}

def fmt_signed(val: int, unit: str) -> str:
    return f"{val:+d}{unit}"

def synthesize_line(text: str, voice: str, pitch_hz: int, rate_pct: int, out_mp3: str) -> None:
    cmd = [
        "edge-tts", "--voice", voice,
        "--pitch", fmt_signed(pitch_hz, "Hz"),
        "--rate", fmt_signed(rate_pct, "%"),
        "--text", text, "--write-media", out_mp3,
    ]
    subprocess.run(cmd, check=True)

def clean_wav(in_mp3: str, out_wav: str, divine_reverb: bool = False) -> float:
    af = "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.20:stop_threshold=-45dB"
    if divine_reverb:
        af += ",aecho=0.8:0.88:55:0.32"
    af += ",loudnorm=I=-14:TP=-1.5:LRA=11"
    subprocess.run(
        ["ffmpeg", "-y", "-i", in_mp3, "-af", af, "-ar", "44100", "-ac", "1", out_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    with wave.open(out_wav, "rb") as wf:
        return wf.getnframes() / float(wf.getframerate())

def make_silence(sec: float, out_wav: str) -> None:
    subprocess.run(
        ["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", f"{sec:.3f}", out_wav],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-character emotional voice director.")
    parser.add_argument("--script", default="vo/script.json")
    args = parser.parse_args()

    with open(args.script, "r", encoding="utf-8") as f:
        data = json.load(f)

    cast = {**DEFAULT_CAST, **data.get("cast", {})}
    os.makedirs("vo/cues", exist_ok=True)
    concat_files, timeline, cursor = [], [], 0.0

    for line in data.get("lines", []):
        spk = line["speaker"].upper()
        emo = line.get("emotion", "mystery").lower()
        c_cfg = cast.get(spk, DEFAULT_CAST["NARRATOR"])
        e_cfg = EMOTION_MODS.get(emo, EMOTION_MODS["mystery"])

        mp3_p = f"vo/cues/{line['id']:02d}_{spk}_{emo}.mp3"
        wav_p = f"vo/cues/{line['id']:02d}_{spk}_{emo}.wav"
        if not os.path.isfile(mp3_p):
            synthesize_line(
                line["text"],
                voice=c_cfg["voice"],
                pitch_hz=int(c_cfg.get("base_pitch", 0)) + e_cfg["pitch_delta"],
                rate_pct=int(c_cfg.get("base_rate", 0)) + e_cfg["rate_delta"],
                out_mp3=mp3_p,
            )

        dur = clean_wav(mp3_p, wav_p, divine_reverb=(emo == "divine"))
        concat_files.append(wav_p)

        words = line["text"].split()
        w_dur = dur / max(1, len(words))
        word_items = [
            {"word": w, "start": round(cursor + i * w_dur, 3), "end": round(cursor + (i + 1) * w_dur, 3)}
            for i, w in enumerate(words)
        ]
        timeline.append({
            "id": line["id"], "speaker": spk, "emotion": emo,
            "scene": line.get("scene", "temple_gate"),
            "camera": line.get("camera", "slow_push_in"),
            "jewel_accent": line.get("jewel_accent", "ruby"),
            "sfx": line.get("sfx", "wind_low"),
            "start": round(cursor, 3), "end": round(cursor + dur, 3),
            "words": word_items,
        })
        cursor += dur

        pause = float(line.get("pause_after", e_cfg["pause"]))
        if pause > 0:
            sil_p = f"vo/cues/{line['id']:02d}_pause.wav"
            make_silence(pause, sil_p)
            concat_files.append(sil_p)
            cursor += pause

    list_p = "vo/concat_list.txt"
    with open(list_p, "w", encoding="utf-8") as f:
        for p in concat_files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_p, "-c", "copy", "vo/vo.wav"],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    with open("vo/vo_timing.json", "w", encoding="utf-8") as f:
        json.dump({"duration": round(cursor, 3), "lines": timeline}, f, indent=2, ensure_ascii=False)
    print(f"Synthesized multi-character vo/vo.wav ({cursor:.2f}s)")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
