---
name: code-explainer-video
description: Create deep, narrated, visually-verified programmatic code explainer videos (7-9 min per episode, or 10-13 min extended deep-dives) using Manim Community Edition, Achird TTS voiceover, Theme A editorial light UI, subtle UI SFX, and soft Vietnamese SRT subtitles, with optional publishing to a Google Workspace Drive and Sheets video library. Use whenever the user asks to explain a function, algorithm, class, module, commit, or PR as a video, or animate how a block of code works step by step.
---

# code-explainer-video

Create deep, audio-synced MP4 code explainer videos using Manim Community Edition (ManimCE), text-to-speech narration, synthesized UI sound effects, and muxed `.srt` subtitles. Focus on real algorithmic mechanics, persistent invariants, concrete memory/call-stack traces, and "Break the Code" counterexamples instead of shallow slide summaries.

## When to Use

- The user asks for a video explaining a function, code block, class, commit, PR, or algorithm.
- The user wants a narrated visual walkthrough of DSA code, backend logic, or system pipelines.
- The user asks to turn code into an educational explainer video.

## Steps

### 1. Gather Exact Source Code and Classify Tier

Read the exact target code first and inspect its immediate caller context and locked spec (if any) so you never invent signatures, variable names, or behavior.

- **GitHub repositories, commits, and PRs (required):** Always read source code through the connected **GitHub MCP Server** (`get_file_contents`, `get_commit`, `pull_request_read`, `search_code`) rather than `curl`, raw URLs, or web browsing. If the GitHub MCP Server tools are not attached, stop and ask the user to tag `@GitHub MCP Server` (or paste the code directly) before proceeding.
- **Local or pasted code:** Read directly from the attached file, workspace path, or pasted snippet.

Classify the target into one of two duration tiers unless the user specifies a custom length:

- **Standard Episode (7-9 minutes, 420-540s) — Default:** One core function, mechanism, or tightly related pair (~15-100 lines).
- **Extended Deep-Dive (10-13 minutes, 600-780s):** Tightly coupled multi-function workflows that cannot be split cleanly. When a module has independent phases (such as build vs. query), prefer splitting into two 7-9 minute episodes.

Read `references/pacing-and-chapters.md` for the 7-step pedagogical arc, Theme A editorial tokens, calibrated ManimCE typography, and anti-slop layout rules.

### 2. Verify Environment, Fonts, and Dependencies

Ensure `manim`, `ffmpeg`, `ffprobe`, and `Pillow` are available in the sandbox. If `manim` is missing:

```bash
sudo apt-get update -qq && sudo apt-get install -y -qq pkg-config libcairo2-dev libpango1.0-dev
pip install --user --quiet manim
```

Ensure both required fonts **`Be Vietnam Pro`** (`FONT_UI`) and **`JetBrains Mono`** (`FONT_CODE`) are installed in `$HOME/.local/share/fonts/` and indexed via `fc-cache -f` (verify via `fc-list`). Never silently fall back to substitute fonts.

### 3. Script with v2 Pedagogy and Generate Narration Audio First (Audio-First)

Always write the script and generate narration audio before finalizing animation timings so visuals sync cleanly to speech.

Follow these **Pedagogy & Grounding Rules**:

- **Audience & Prerequisites Upfront:** State briefly who the video is for and what prerequisites are assumed before diving in.
- **7-Step Narrative Arc:** Problem → Naive approach & limits → Core idea → Step-by-step trace → Code & **Break the Code** (1-2 subtle bug counterexamples showing where the invariant breaks) → Complexity proof → When to use (and real limits).
- **Persistent Invariant:** State and keep visible the exact invariant that holds true after every step (e.g., *"Đoạn bên trái đã sắp xếp"*).
- **Non-Trivial Worked Examples (6-10 elements):** Small enough to follow on mobile, large enough to show the pattern, explicitly exercising hard branches, duplicates/tie-breakers, and edge or worst cases (empty input, sorted input, duplicate scores).
- **Explain *Why*, Not Screen-Reading:** Match speech to on-screen motion; explain *why* each step is necessary instead of reading boilerplate lines aloud. Never invent author intent unless cited from a locked spec (`docs/spec.md`) or author notes.
- **Slow-Then-Fast Pacing & Thinking Pauses:** Run the first 2-3 steps slowly, speed up repetitive steps, pause briefly after key transitions, and include 2 short interactive pauses (~2.5-3s) asking *"Bước tiếp theo là gì?"*.

Audio generation steps:

1. Match the narration language to the user's prompt language. For Vietnamese (default), use:
   - **Voice:** `Achird` (`vi-VN`)
   - **Style:** `"Giọng nam trẻ miền Bắc kiểu video TikTok giải thích công nghệ, tốc độ hơi nhanh, dứt khoát, nhấn mạnh từ khóa, cuốn hút và tự nhiên, không lê thê"`
   - **No background music.**
2. Split the script into 7-10 focused segments (1-2 per chapter) and generate each segment as a WAV file via speech generation.
3. Normalize every WAV segment to 48kHz stereo `-16 LUFS` (`ffmpeg -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 48000 -ac 2`). Measure durations with `ffprobe`; only apply `atempo` (within `0.92-1.20`) if total speech drifts far outside the target tier.
4. Generate the 6 subtle UI sound effects (`tick`, `whoosh`, `pop`, `chime`, `buzz`, `stinger`) via:

```bash
python3 scripts/gen_sfx.py <sfx_output_dir>
```

### 4. Build the Manim Scene with `scripts/anim_kit.py` (Theme A Editorial Light UI)

Copy or import `scripts/anim_kit.py` into your scene working directory, set `self.camera.background_color = THEME["bg"]` (`#F4F6FA`), call `verify_fonts()`, and render at **`1280x720` (720p), `24fps`** (`--renderer cairo --format mp4`).

Follow these strict UI, anti-slop, and sync rules:

- **Audio-Clock Sync:** Record each chapter's start timestamp (`chapter_timings.json`) and anchor cues with `wait_until(chapter_start, offset)` so animations stay locked to speech across the entire runtime.
- **Theme A Light Palette (Zero Hardcoded Dark Colors):** Use `THEME` (`#F4F6FA` bg, `#FFFFFF` panel, `#C5CDDB` border, `#172033` text, `#4F596B` muted, `#1F55B8` keyword) and `STATE` (`default`, `compare` `?`, `swap` `⇄`, `done` `✓`, `error` `✗`, `dim` `×` with dashed `#8993A6` border and `#5F697C` text). Regular card border `~2px`, active card border `~4px`. Never leave hardcoded white or `#E2E8F0` text on the light background.
- **Impeccable Anti-Slop Layout (Zero Boxes Nested Inside Boxes):**
  - **Open Header:** Render title (`24` Bold) and inline legend (`15.5`, max 2-3 states) directly on `#F4F6FA` with **no outer box and no pill borders**.
  - **Flat Single-Layer `InvariantBar`:** Placed directly below header (`y = 2.66`), showing `BẤT BIẾN` + statement (`15.5-16`) + right-aligned `✓ ĐÚNG` / `✗ VI PHẠM` with **no nested inner box**.
  - **Clean `CodePanel`:** White rounded card with **no file header bar and no line-number clutter**, subtle low-saturation syntax highlighting (`<= 34` chars/line, `font_size=15.5`), and a full-bleed tint strip + solid left accent bar highlight.
  - **Airy Array + Solid Capsule Pointers + `StepCard`:** Array cards (`font_size=21-22`) place state symbols (`?`, `×`, `⇄`, `✓`, `✗`) centered **below** the value (never squeezed into corners). `PointerTag` uses solid dark/semantic capsules (`font_size=14.5`, **no arrows**) with `resolve_pointer_stacks()` for `i == j`. Use `StepCard` for the single active comparison & transition (`22` / `16.5`). Show `CallStackRail` only during active recursion (depth-capped with `… (+N khung)`).
  - **Calibrated ManimCE Sizing & Safe Zone:** Remember `1pt Manim ≈ 1.35px` on 720p; never oversize into cramped boxes and never let `clamp_width()` shrink below `0.85x`. Keep 4-5% outer margins and keep the bottom zone clean for subtitles / single-line takeaway.
- **Meaningful Motion:** One main change per beat; use `arc_swap()` and `fly_card_to()`; attach audio (`gain=0`) + subtle SFX (`gain=-14` to `-18`).

### 5. Build Vietnamese Subtitles, Mux Without Re-Encoding, and Inspect Visually

1. Render the Manim scene (`manim --resolution 1280,720 --fps 24 --disable_caching <scene.py> <SceneClass>`).
2. Generate a synced `.srt` subtitle file from `chapter_timings.json` (1-2 short lines per cue, readable on mobile).
3. Mux the `.srt` as a soft subtitle track **without re-encoding the video stream** (strictly preserve original H.264 quality):

```bash
ffmpeg -y -i <raw_manim.mp4> -i <subtitles.srt> \
  -map 0:v -map 0:a -map 1:0 \
  -c:v copy -c:a copy -c:s mov_text \
  -metadata:s:s:0 language=vie -metadata:s:s:0 title="Tiếng Việt" \
  -movflags +faststart <final_output.mp4>
```

4. Probe streams (`ffprobe`) to confirm `1280x720`, `24fps`, and 3 streams (`h264`, `aac`, `mov_text`).
5. Run visual QA contact sheets — including a 360px mobile readability check — and inspect every sheet via `view_file`:

```bash
python3 scripts/video_inspection.py <final_output.mp4> <review_dir>/contact.png --count 8
python3 scripts/video_inspection.py <final_output.mp4> <review_dir>/mobile_360.png --count 4 --tile-width 360
```

Fix any clipped text, unreadable mobile labels, nested-box clutter, overlapping pointers, or subtitle-zone intrusions, then re-render and re-verify before delivery.

### 6. Deliver the Final Video & Subtitles

Copy both `<descriptive_name>.mp4` and `<descriptive_name>.srt` to `artifacts/file_generation/ttl=63d/output/` and present them with `google:show_file`. Never present intermediate WAV files or scratch scripts as deliverables.

### 7. Optional: Publish to Google Workspace Video Library

When publishing to a Google Drive + Google Sheets video library:

1. Locate the project's root Drive folder (e.g., `<ProjectName> — Video Library`) and matching module subfolder.
2. **Never crush or re-encode video quality** to force an upload. Check file size first; if the raw MP4 exceeds the direct base64 upload limit (~7.4 MB), notify the user so they can upload the lossless MP4 directly or provide an alternate upload path, rather than degrading visual quality.
3. When within upload limits, upload via `drive:create_file` (`mime_type="video/mp4"`, `parent_id=<subfolder_id>`, `text_content=""`, `base64_content="file://<absolute_path>"`) and log the episode metadata + Drive `viewUrl` + GitHub commit URL in the library index Google Sheet.

## Gotchas

- **Reading GitHub code without MCP:** Never guess code or fall back to `curl` on private repos; require the GitHub MCP Server.
- **ManimCE font_size vs 720p pixels:** `1pt` in ManimCE renders at ~`1.35px` on `1280x720`. Use `15.5-17` for code/body/invariant and `21-24` for titles/cards/equations — do not blindly pass `24-36` for body text or the stage will look bloated.
- **Hardcoded dark-mode colors on light theme:** Audit every custom mobject for leftover `#FFFFFF` / `#E2E8F0` text that disappears on `#F4F6FA`.
- **Audio drift or stale timestamps after voice changes:** Whenever narration audio is regenerated, rescale every numeric `wait_until(t0, X.Y)` cue to the new segment durations and verify `scaled_count > 0` before rendering.
- **Never skip 360px mobile QA:** Always verify text legibility at `--tile-width 360` before delivering.
