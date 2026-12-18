#!/usr/bin/env python3
"""End-to-end 1080x1920 MP4 & 15-frame Contact Sheet Renderer."""

import argparse, json, os, subprocess
from PIL import Image
from tholu_engine import render_frame

FPS = 30

def line_at(lines: list[dict], t: float):
    for item in lines:
        if item["start"] <= t <= item["end"]:
            words = [w["word"] for w in item.get("words", []) if w["start"] - 0.1 <= t <= w["end"] + 0.3]
            return item, " ".join(words[:4])
    return (lines[0] if lines else None), ""

def build_contact_sheet(frames: list[Image.Image], out_path: str) -> None:
    if not frames:
        return
    tw, th, cols = 270, 480, 5
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 12, rows * th + (rows + 1) * 12), (16, 14, 12))
    for i, img in enumerate(frames):
        r, c = divmod(i, cols)
        sheet.paste(img.resize((tw, th), Image.Resampling.LANCZOS), (12 + c * (tw + 12), 12 + r * (th + 12)))
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    sheet.save(out_path)

def main() -> int:
    parser = argparse.ArgumentParser(description="Render Shadow-Puppet Mythology Pro MP4.")
    parser.add_argument("--timing", default="vo/vo_timing.json")
    parser.add_argument("--audio", default="vo/vo.wav")
    parser.add_argument("--seconds", type=float, default=10.0)
    parser.add_argument("--contact-only", action="store_true")
    args = parser.parse_args()

    data = {"duration": args.seconds, "lines": []}
    if os.path.isfile(args.timing):
        with open(args.timing, "r", encoding="utf-8") as f:
            data = json.load(f)

    dur = args.seconds if args.seconds > 0 else float(data.get("duration", 10.0))
    total = max(1, int(dur * FPS))
    os.makedirs("out/story/frames", exist_ok=True)
    picks = set(int(i * total / 15) for i in range(15))
    contact = []

    for idx in range(total):
        t = idx / FPS
        item, cap = line_at(data.get("lines", []), t)
        pan_x = (t / max(dur, 1.0)) * 90.0 - 45.0
        img = render_frame(
            t=t,
            speaker=item["speaker"] if item else "NARRATOR",
            caption=cap,
            jewel=item.get("jewel_accent", "ruby") if item else "ruby",
            pan_x=pan_x,
        )
        if idx in picks:
            contact.append(img.copy())
        if not args.contact_only:
            img.save(f"out/story/frames/frame_{idx:05d}.png")

    build_contact_sheet(contact, "out/story/contact_sheet.png")
    if args.contact_only:
        return 0

    cmd = ["ffmpeg", "-y", "-framerate", str(FPS), "-i", "out/story/frames/frame_%05d.png"]
    if os.path.isfile(args.audio):
        cmd += ["-i", args.audio, "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "out/story_final.mp4"]
    subprocess.run(cmd, check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-i", "out/story_final.mp4", "-c:v", "libx264", "-crf", "23", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "128k", "out/story_final_upload.mp4"],
        check=True,
    )
    print("Rendered out/story_final.mp4 and out/story_final_upload.mp4")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
