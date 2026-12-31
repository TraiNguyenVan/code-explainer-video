# code-explainer-video

A reusable agent skill for creating deep, narrated, visually-verified programmatic code explainer videos using **Manim Community Edition (ManimCE)**, TTS voiceover, subtle synthesized UI sound effects, and soft `.srt` subtitles.

## What's Inside

- `SKILL.md` — Core skill instructions, audio-first workflow, 7-step pedagogy, Theme A layout rules, lossless subtitle muxing, and QA checklist.
- `references/pacing-and-chapters.md` — Tier sizing (7–9 min standard vs. 10–13 min extended deep-dive), 7-step pedagogical blueprint, audio normalization specs, and Theme A editorial design tokens.
- `scripts/anim_kit.py` — Reusable ManimCE v2.2 Theme A light-mode component library (`make_header`, `InvariantBar`, `CodePanel`, `ItemCard`, `ArrayTrack`, `PointerTag`, `StepCard`, `CallStackRail`, `verify_fonts`, `clamp_width`).
- `scripts/gen_sfx.py` — Synthesizes subtle stereo 48 kHz UI sound effects (`tick.wav`, `chime.wav`).
- `scripts/video_inspection.py` — Generates labeled desktop and 360px mobile contact sheets from rendered MP4s for visual QA.

## Key Design Principles

- **Source-grounded:** Reads real code, signatures, and specs before scripting; explains *why* each step matters and includes 1–2 **Break the Code** counterexamples showing where invariants fail.
- **Audio-first sync:** Generates and normalizes narration (`-16 LUFS`, 48 kHz stereo) first, then anchors Manim animations to exact chapter timestamps (`chapter_timings.json`).
- **Theme A Editorial Light UI:** High-contrast light canvas (`#F4F6FA`), crisp cards (`#FFFFFF`), colorblind-safe state tokens (`?`, `⇄`, `✓`, `✗`, `×`), zero nested-box clutter, and calibrated 720p typography (`Be Vietnam Pro` + `JetBrains Mono`).
- **Lossless delivery & QA:** Renders `1280x720` at `24fps`, muxes soft `.srt` subtitles with `-c:v copy` (no video re-encoding), and inspects both desktop and 360px mobile contact sheets before delivery.

## Prerequisites

- Python 3 + [Manim Community Edition](https://docs.manim.community/) (`manim`)
- `ffmpeg` and `ffprobe`
- `Pillow` (`PIL`)
- Fonts installed in `$HOME/.local/share/fonts/` (indexed via `fc-cache -f`):
  - **Be Vietnam Pro** (UI)
  - **JetBrains Mono** (code & values)

## Usage

Import or copy this repository into your agent's skills directory (for example `~/.agents/skills/code-explainer-video/` or via your agent's Skill Manager) and invoke it when asking to turn a function, algorithm, module, commit, or pull request into a narrated explainer video.
