# Pacing, Chapter Blueprints, and Theme A Editorial Visual Standards (v2.2)

## Tier Selection Guide

Choose the tier based on code size, branching complexity, and conceptual difficulty. Keep episodes focused at **7-9 minutes** whenever possible; use Extended Deep-Dive (10-13 minutes) only for tightly coupled multi-function workflows that cannot be split cleanly.

| Dimension | Standard Episode (7-9 min / 420-540s) | Extended Deep-Dive (10-13 min / 600-780s) |
| --- | --- | --- |
| Typical Code | 15-100 lines, 1 core mechanism or pair | 100+ lines, tightly coupled multi-phase flow |
| Segments | 7-9 WAV segments | 10-12 WAV segments |
| Interactive Pauses | 2 pauses (~2.5-3.0s each) | 2-3 pauses (~2.5-3.0s each) |
| Sampled QA Frames | 8 desktop + 4 mobile (360px) | 10 desktop + 4 mobile (360px) |

## 7-Step Pedagogical Blueprint (Standard 7-9 Minutes)

1. **Audience, Prerequisites & Problem (~40-55s):** State clearly who the video is for, what they need to know beforehand, the real problem the code solves, and the naive approach + its concrete bottleneck.
2. **Core Idea & Invariant Setup (~45-60s):** Introduce the main algorithmic idea, concrete data layout, and the **Invariant** (`InvariantBar`) that must stay true after every step.
3. **Worked Example Setup & Slow-Start Trace (~90-140s):** Use a 6-10 element input with duplicates/ties or tricky branches. Run the first 2-3 steps slowly (one main change per beat), showing `CodePanel` highlight + `ArrayTrack` + `PointerTag` + `StepCard` (and `CallStackRail` only when recursion is active). Include a 2.5-3s interactive pause (*"Bước tiếp theo là gì?"*).
4. **Accelerated Completion & Edge/Worst Cases (~60-90s):** Speed up repetitive iterations once the pattern is clear, then highlight how edge or worst cases behave (empty array, already sorted, all-equal ties).
5. **Break the Code — Counterexamples (~60-90s):** Pick 1-2 of the subtlest lines in the real source code, inject a concrete bug via `CodePanel.inject_bug()`, and animate the exact step where the invariant breaks (`✗ VI PHẠM` + `error` red).
6. **Complexity Proof & Trade-Offs (~45-60s):** Concise Time & Auxiliary Space analysis matching the traced mechanics and real memory costs.
7. **When to Use & Candid Limits (~40-55s):** Practical decision guide (when to pick this algorithm vs. alternatives) and honest current limitations or spec notes.

## Audio, Voice & Subtitle Standards

- **Default Vietnamese TTS Voice:** `Achird` (`vi-VN`)
- **Locked Style Prompt:** `"Giọng nam trẻ miền Bắc kiểu video TikTok giải thích công nghệ, tốc độ hơi nhanh, dứt khoát, nhấn mạnh từ khóa, cuốn hút và tự nhiên, không lê thê"`
- **Loudness & Format:** Normalize every WAV segment to 48kHz stereo `-16 LUFS`:
  ```bash
  ffmpeg -y -i raw.wav -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 2 norm.wav
  ```
- **Music & SFX:** No background music. Use 6 subtle UI SFX from `scripts/gen_sfx.py` (`tick`, `whoosh`, `pop`, `chime`, `buzz`, `stinger`).
- **Subtitles:** Generate Vietnamese `.srt` from `chapter_timings.json` and mux softly (`-c:s mov_text -metadata:s:s:0 language=vie`) while copying video/audio streams losslessly (`-c:v copy -c:a copy`).

## Visual Design Tokens — Theme A Editorial (`scripts/anim_kit.py`)

- **Resolution & FPS:** `1280x720` (720p), `24fps`, H.264 (never re-compress/crush quality).
- **Light High-Contrast Theme:**
  - `bg`: `#F4F6FA` | `panel`: `#FFFFFF` | `border`: `#C5CDDB`
  - `text`: `#172033` | `muted`: `#4F596B` | `keyword`: `#1F55B8`
- **State Tokens `(fill, border, symbol)`:**
  - `default`: `("#FFFFFF", "#172033", "")` — `~2px` border
  - `compare`: `("#FFF0D6", "#9A4D00", "?")` — `~4px` border
  - `swap`: `("#EFE6FB", "#6B35B8", "⇄")` — `~4px` border
  - `done`: `("#E3F4EA", "#17733F", "✓")` — `~4px` border
  - `error`: `("#FDE7E7", "#B3261E", "✗")` — `~4px` border
  - `dim`: `("#F4F6FA", "#8993A6", "×")` — dashed border, text `#5F697C` + centered `×` below
- **Fonts:** `Be Vietnam Pro` (UI) and `JetBrains Mono` (code/numbers). Verify via `verify_fonts()`.
- **Calibrated ManimCE Typography (on 720p, `1pt Manim ≈ 1.35px`):**
  - Header title: `24` Bold (open on canvas, **no outer box**)
  - Inline legend: `15.5` (borderless inline text, **no pill borders**)
  - Invariant bar: `15.5–16` (`BẤT BIẾN` + statement + right-aligned `✓ ĐÚNG` / `✗ VI PHẠM`, **no nested box**)
  - Code panel: `15.5` (`<= 34` chars/line, subtle syntax highlighting, **no header chrome or line-number clutter**, full-bleed tint + left accent bar highlight)
  - Array card value: `21–22` Mono Bold, symbol `15.5` centered **below** value inside card
  - Pointer pills: `14.5` Bold white text inside solid capsule (`#172033` or semantic accent fill, **no arrows**)
  - Focused `StepCard`: `22` Mono Bold equation + `16.5` transition line below
  - `clamp_width()` hard floor: `min_scale = 0.85` (wrap or shorten instead of crushing).
- **Anti-Slop & Safe-Zone Rules (inspired by Impeccable & UI UX Pro Max):**
  - **Zero boxes nested inside boxes** — use open typography, generous whitespace, and clear visual hierarchy.
  - Outer frame margin: 4–5% (`SAFE_WIDTH = 12.80`), `InvariantBar` docked directly below open header (`y = 2.66`), bottom safe zone kept clear for subtitles/takeaway caption.
  - Only show `CallStackRail` during active recursion (depth-capped with `… (+N khung)`).
  - Use `resolve_pointer_stacks()` whenever two pointers share an index (`i == j`).
  - Keep legend to 2–3 active states per scene; never clutter cards with cryptic `•` dots.
