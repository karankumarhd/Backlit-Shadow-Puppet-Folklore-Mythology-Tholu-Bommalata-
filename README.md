# Shadow-Puppet Mythology Pro (Tholu Bommalata Shorts Engine)

> **Style #13: Backlit Shadow-Puppet Folklore & Mythology** — End-to-end procedural 9:16 vertical Shorts engine (1080x1920, 30 fps) with jewel-toned *Tholu Bommalata* cutouts, 5-layer parallax, 2–3s visual change cadence, Indian acoustic SFX, and **Humanoid Multi-Character Emotional Voice Switching** (distinct Male, Female, Elder, Antagonist, and Narrator voices).

## Quick Start in Gemini Tasks
1. Upload `docs/Shadow-Puppet-Mythology-Pro-Master-Guide.pdf` (17-page Master Production Manual) or `docs/Shadow-Puppet-Mythology-Pro-SKILL.md` into a **Gemini Task**.
2. Give a one-line mythology or folklore idea (e.g., *"Make a shadow-puppet mythology short about Barbarik's 3 infallible arrows"*).
3. Gemini walks you step-by-step from **5 Viral Pitches → Zeigarnik Script → Multi-Character Emotional Voiceover → Jewel-Toned Design Sheet → 15-Frame Contact Sheet → Final Mastered MP4**.

## Repository Layout
```text
shadow-puppet-mythology-pro/
├── README.md
├── LICENSE
├── docs/
│   ├── Shadow-Puppet-Mythology-Pro-Master-Guide.pdf   # 17-Page Master Manual
│   └── Shadow-Puppet-Mythology-Pro-SKILL.md           # Standalone Gemini Task Skill
└── plugins/shadow-puppet-mythology-pro/skills/shadow-puppet-mythology-pro/
    ├── SKILL.md
    ├── references/
    │   ├── psychology_and_script.md
    │   ├── voice_acting_director.md
    │   ├── visual_bible.md
    │   └── qa_and_packaging.md
    ├── scripts/
    │   ├── setup_check.py
    │   ├── voice_director.py
    │   ├── tholu_engine.py
    │   └── render_pro.py
    └── examples/
        └── script.json
```

## Local Requirements
```bash
pip install numpy pillow scipy edge-tts faster-whisper requests
# Plus FFmpeg installed on PATH
python3 plugins/shadow-puppet-mythology-pro/skills/shadow-puppet-mythology-pro/scripts/setup_check.py
```

## Repository URL
`https://github.com/karankumarhd/shadow-puppet-mythology-pro`
