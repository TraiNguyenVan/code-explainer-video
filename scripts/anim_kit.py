"""Reusable v2.2 ManimCE animation kit for code explainer videos (720p, 24fps).

Design system — Theme A Editorial (Impeccable anti-slop proportions):
- Open light canvas (#F4F6FA), crisp white cards (#FFFFFF), subtle borders (#C5CDDB).
- Anti-slop rules: NO boxes nested inside boxes, NO bordered top chrome, NO pill borders on
  legend items, NO bulky code window headers, NO corner-squeezed symbols.
- Calibrated ManimCE typography for 1280x720 (where 1pt Manim ≈ 1.35px on 720p):
  title 24, invariant 16, code 15.5, card value 22, equation 22, caption 17.
- Colorblind-safe semantic states pairing tint fill + 3.5px active border + centered bottom symbol.
- Dashed dim state (#F4F6FA fill, #8993A6 dashed border, #5F697C text + ×).
- Solid capsule pointer pills (no noisy arrows), left-accent code highlight strip, and focused
  StepCard for the active comparison/transition.
"""

from __future__ import annotations

import re
import subprocess
import warnings
import numpy as np
from manim import (
    CubicBezier,
    DOWN,
    DashedVMobject,
    FadeIn,
    FadeOut,
    LEFT,
    Line,
    MoveAlongPath,
    RIGHT,
    Rectangle,
    RoundedRectangle,
    Text,
    UP,
    VGroup,
    rate_functions,
)

# ── Theme A Palette (Light, High-Contrast) ────────────────────────────────────
THEME = {
    "bg":      "#F4F6FA",
    "panel":   "#FFFFFF",
    "border":  "#C5CDDB",
    "text":    "#172033",
    "muted":   "#4F596B",
    "keyword": "#1F55B8",
}

# Trạng thái: (nền, viền, ký hiệu)
STATE = {
    "default": ("#FFFFFF", "#172033", ""),
    "compare": ("#FFF0D6", "#9A4D00", "?"),
    "swap":    ("#EFE6FB", "#6B35B8", "⇄"),
    "done":    ("#E3F4EA", "#17733F", "✓"),
    "error":   ("#FDE7E7", "#B3261E", "✗"),
    "dim":     ("#F4F6FA", "#8993A6", "×"),  # viền nét đứt, chữ #5F697C
}

DIM_TEXT = "#5F697C"

STROKE_PANEL = 1.5
STROKE_REGULAR = 1.8  # ~2px on 720p
STROKE_ACTIVE = 3.6   # ~4px on 720p

FONT_UI = "Be Vietnam Pro"
FONT_CODE = "JetBrains Mono"

# ── Safe-Zone Geometry (Manim 14.222 x 8.0 = 1280x720) ────────────────────────
SAFE_WIDTH = 12.80
TOP_BAR_Y = 3.36
INVARIANT_Y = 2.66
STAGE_TOP_Y = 2.10
STAGE_BOTTOM_Y = -2.65
CAPTION_Y = -3.22

MAX_CODE_LINE_CHARS = 34
MIN_CLAMP_SCALE = 0.85

_KEYWORDS = (
    "void|int|size_t|double|float|bool|char|auto|const|struct|class|return|"
    "if|else|for|while|do|break|continue|switch|case|true|false|nullptr|"
    "std|vector|string|swap|def|in|and|or|not|None|True|False"
)
_KW_PATTERN = re.compile(rf"\b({_KEYWORDS})\b")


def verify_fonts() -> tuple[bool, bool]:
    """Check fontconfig for FONT_UI and FONT_CODE; warn loudly if missing."""
    try:
        out = subprocess.check_output(["fc-list", ":", "family"], text=True)
    except Exception:
        return (False, False)
    has_ui = FONT_UI.lower() in out.lower()
    has_code = FONT_CODE.lower() in out.lower()
    if not has_ui:
        warnings.warn(f"Missing required UI font: {FONT_UI!r}.")
    if not has_code:
        warnings.warn(f"Missing required code font: {FONT_CODE!r}.")
    return (has_ui, has_code)


def clamp_width(mob, max_w: float, min_scale: float = MIN_CLAMP_SCALE, strict: bool = False):
    """Scale mob down to fit max_w, refusing to crush text below min_scale."""
    if mob.width <= max_w or mob.width == 0:
        return mob
    factor = max_w / mob.width
    if factor < min_scale:
        msg = (
            f"Text/mobject width ({mob.width:.2f}) exceeds max_w ({max_w:.2f}) "
            f"beyond min_scale={min_scale} (needed {factor:.2f}). Wrap or shorten text."
        )
        if strict:
            raise ValueError(msg)
        warnings.warn(msg)
        mob.scale(min_scale)
    else:
        mob.scale(factor)
    return mob


def make_text(
    text: str,
    font_size: float = 17,
    color: str | None = None,
    mono: bool = False,
    weight: str = "NORMAL",
    max_w: float | None = None,
    min_scale: float = MIN_CLAMP_SCALE,
    strict: bool = False,
) -> Text:
    mob = Text(
        text,
        font=FONT_CODE if mono else FONT_UI,
        font_size=font_size,
        color=color or THEME["text"],
        weight=weight,
    )
    if max_w is not None:
        clamp_width(mob, max_w, min_scale=min_scale, strict=strict)
    return mob


def make_header(
    chapter_title: str,
    legend_states: list[tuple[str, str]] | None = None,
) -> VGroup:
    """Open, borderless editorial header directly on the canvas (no outer box or pill borders)."""
    left_edge = -SAFE_WIDTH / 2
    right_edge = SAFE_WIDTH / 2

    title = make_text(
        chapter_title,
        font_size=24,
        color=THEME["text"],
        weight="BOLD",
        max_w=7.8 if legend_states else SAFE_WIDTH,
    )
    title.move_to([left_edge + title.width / 2, TOP_BAR_Y, 0])

    group = VGroup(title)
    if legend_states:
        items = VGroup()
        for state_key, label in legend_states:
            _, stroke, sym = STATE.get(state_key, STATE["default"])
            txt_color = DIM_TEXT if state_key == "dim" else stroke
            txt_str = f"{sym} {label}".strip()
            t = make_text(
                txt_str,
                font_size=15.5,
                color=txt_color,
                weight="BOLD" if state_key != "dim" else "MEDIUM",
            )
            items.add(t)
        items.arrange(RIGHT, buff=0.36)
        items.move_to([right_edge - items.width / 2, TOP_BAR_Y, 0])
        group.add(items)
    return group


class InvariantBar:
    """Single-layer flat invariant strip directly below header (no nested boxes)."""

    def __init__(self, initial_text: str, status: str = "done"):
        self.status = status
        is_err = status == "error"
        fill, stroke, _ = STATE["error" if is_err else "done"]
        status_str = "✗ VI PHẠM" if is_err else "✓ ĐÚNG"

        self.bg = RoundedRectangle(
            width=SAFE_WIDTH,
            height=0.58,
            corner_radius=0.10,
            fill_color=fill,
            fill_opacity=1.0,
            stroke_color=stroke,
            stroke_width=1.8,
        ).move_to([0, INVARIANT_Y, 0])

        self.prefix_txt = make_text("BẤT BIẾN", font_size=15.5, color=stroke, weight="BOLD")
        self.prefix_txt.next_to(self.bg.get_left(), RIGHT, buff=0.26)

        self.status_txt = make_text(status_str, font_size=15.5, color=stroke, weight="BOLD")
        self.status_txt.next_to(self.bg.get_right(), LEFT, buff=0.26)

        self.label = self._make_label(initial_text)
        self.group = VGroup(self.bg, self.prefix_txt, self.label, self.status_txt)

    def _make_label(self, text: str) -> Text:
        t = make_text(
            text,
            font_size=16,
            color=THEME["text"],
            weight="MEDIUM",
            max_w=SAFE_WIDTH - 3.6,
        )
        t.next_to(self.prefix_txt, RIGHT, buff=0.24)
        return t

    def update(self, scene, new_text: str, status: str | None = None, run_time: float = 0.35):
        st = status or self.status
        self.status = st
        is_err = st == "error"
        fill, stroke, _ = STATE["error" if is_err else "done"]
        status_str = "✗ VI PHẠM" if is_err else "✓ ĐÚNG"

        new_label = self._make_label(new_text)
        new_status = make_text(status_str, font_size=15.5, color=stroke, weight="BOLD")
        new_status.next_to(self.bg.get_right(), LEFT, buff=0.26)

        scene.play(
            self.bg.animate.set_fill(fill, opacity=1.0).set_stroke(stroke, width=1.8),
            self.prefix_txt.animate.set_color(stroke),
            FadeOut(self.status_txt, run_time=run_time * 0.4),
            FadeIn(new_status, run_time=run_time * 0.6),
            FadeOut(self.label, run_time=run_time * 0.4),
            FadeIn(new_label, run_time=run_time * 0.6),
            run_time=run_time,
        )
        self.group.remove(self.status_txt, self.label)
        self.status_txt = new_status
        self.label = new_label
        self.group.add(self.status_txt, self.label)


def _make_code_line(
    raw_code: str,
    font_size: float,
    max_w: float,
    bold: bool = False,
) -> Text:
    """Render one uncluttered code line with subtle low-saturation syntax coloring."""
    if len(raw_code) > MAX_CODE_LINE_CHARS:
        warnings.warn(f"Code line exceeds {MAX_CODE_LINE_CHARS} chars ({len(raw_code)}): {raw_code!r}")

    t2c: dict[str, str] = {}
    comment_pos = -1
    for marker in ("//", "#"):
        idx = raw_code.find(marker)
        if idx != -1 and (comment_pos == -1 or idx < comment_pos):
            comment_pos = idx
    code_part = raw_code if comment_pos == -1 else raw_code[:comment_pos]
    comment_part = "" if comment_pos == -1 else raw_code[comment_pos:]

    for kw in set(_KW_PATTERN.findall(code_part)):
        t2c[kw] = THEME["keyword"]
    if comment_part:
        t2c[comment_part] = THEME["muted"]

    mob = Text(
        raw_code,
        font=FONT_CODE,
        font_size=font_size,
        color=THEME["text"],
        weight="BOLD" if bold else "NORMAL",
        t2c=t2c,
    )
    clamp_width(mob, max_w)
    return mob


class CodePanel:
    """Clean white code card (no noisy header/line-numbers) with full-bleed left-accent highlight."""

    def __init__(
        self,
        lines: list[str],
        center: list[float] | None = None,
        width: float = 5.85,
        height: float = 4.55,
        font_size: float = 15.5,
    ):
        self.lines = list(lines)
        self.center = np.array(center if center is not None else [-3.48, -0.35, 0.0])
        self.width = width
        self.height = height
        self.font_size = font_size

        self.bg = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.14,
            fill_color=THEME["panel"],
            fill_opacity=1.0,
            stroke_color=THEME["border"],
            stroke_width=STROKE_PANEL,
        ).move_to(self.center)

        self.line_mobs: list[Text] = []
        pad_x = 0.28
        pad_top = 0.42
        pad_bot = 0.34
        top_y = self.bg.get_top()[1] - pad_top
        avail_h = height - pad_top - pad_bot
        n = max(len(lines), 1)
        self.row_step = min(0.42, avail_h / max(n - 1, 1)) if n > 1 else 0.42
        self.left_x = self.bg.get_left()[0] + pad_x
        self.max_line_w = width - 2 * pad_x

        for i, raw in enumerate(lines):
            # Preserve leading indentation visually using fixed char width
            stripped = raw.lstrip(" ")
            indent_spaces = len(raw) - len(stripped)
            t = _make_code_line(stripped or " ", font_size=font_size, max_w=self.max_line_w)
            indent_shift = indent_spaces * (font_size * 0.0095)
            t.move_to([self.left_x + indent_shift + t.width / 2, top_y - i * self.row_step, 0])
            self.line_mobs.append(t)

        # Full-bleed highlight strip + 4.5px solid left accent bar
        hl_fill, hl_stroke, _ = STATE["compare"]
        strip_h = self.row_step * 0.96
        self.hl_strip = Rectangle(
            width=width - 0.02,
            height=strip_h,
            fill_color=hl_fill,
            fill_opacity=0.0,
            stroke_width=0,
        ).move_to([self.center[0], top_y, 0])
        self.hl_accent = Rectangle(
            width=0.075,
            height=strip_h,
            fill_color=hl_stroke,
            fill_opacity=0.0,
            stroke_width=0,
        ).move_to([self.bg.get_left()[0] + 0.04, top_y, 0])
        self.hl_group = VGroup(self.hl_strip, self.hl_accent)
        self.hl_group.set_z_index(1)
        for lm in self.line_mobs:
            lm.set_z_index(2)

        self.group = VGroup(self.bg, self.hl_group, *self.line_mobs)

    def set_highlight_immediate(self, start_idx: int, end_idx: int | None = None, state: str = "compare"):
        end_idx = start_idx if end_idx is None else end_idx
        y_top = self.line_mobs[start_idx].get_y()
        y_bot = self.line_mobs[end_idx].get_y()
        y_mid = (y_top + y_bot) / 2
        span_h = (end_idx - start_idx + 1) * self.row_step * 0.96
        fill, stroke, _ = STATE.get(state, STATE["compare"])
        self.hl_strip.stretch_to_fit_height(span_h).move_to([self.center[0], y_mid, 0]).set_fill(fill, opacity=0.95)
        self.hl_accent.stretch_to_fit_height(span_h).move_to([self.bg.get_left()[0] + 0.04, y_mid, 0]).set_fill(stroke, opacity=1.0)
        return self

    def highlight(self, scene, start_idx: int, end_idx: int | None = None, state: str = "compare", run_time: float = 0.28):
        end_idx = start_idx if end_idx is None else end_idx
        y_top = self.line_mobs[start_idx].get_y()
        y_bot = self.line_mobs[end_idx].get_y()
        y_mid = (y_top + y_bot) / 2
        span_h = (end_idx - start_idx + 1) * self.row_step * 0.96
        fill, stroke, _ = STATE.get(state, STATE["compare"])
        scene.play(
            self.hl_strip.animate.stretch_to_fit_height(span_h)
            .move_to([self.center[0], y_mid, 0])
            .set_fill(fill, opacity=0.95),
            self.hl_accent.animate.stretch_to_fit_height(span_h)
            .move_to([self.bg.get_left()[0] + 0.04, y_mid, 0])
            .set_fill(stroke, opacity=1.0),
            run_time=run_time,
            rate_func=rate_functions.smooth,
        )

    def inject_bug(self, scene, line_idx: int, buggy_code: str, run_time: float = 0.55):
        orig = self.line_mobs[line_idx]
        err_fill, err_stroke, _ = STATE["error"]
        strike = Line(orig.get_left(), orig.get_right(), color=err_stroke, stroke_width=2.5).set_z_index(4)
        bug_txt = make_text(
            buggy_code.lstrip(" "),
            font_size=self.font_size,
            color=err_stroke,
            mono=True,
            weight="BOLD",
            max_w=self.max_line_w,
        )
        bug_txt.move_to([orig.get_left()[0] + bug_txt.width / 2, orig.get_y(), 0]).set_z_index(5)
        self.group.add(bug_txt)
        scene.play(FadeIn(strike, run_time=0.25))
        scene.play(
            FadeOut(orig),
            FadeOut(strike),
            FadeIn(bug_txt),
            self.hl_strip.animate.move_to([self.center[0], orig.get_y(), 0]).set_fill(err_fill, opacity=0.95),
            self.hl_accent.animate.move_to([self.bg.get_left()[0] + 0.04, orig.get_y(), 0]).set_fill(err_stroke, opacity=1.0),
            run_time=run_time,
        )
        return strike, bug_txt


class ItemCard(VGroup):
    """Tall clean array card with value on top and semantic symbol centered underneath."""

    def __init__(
        self,
        value: str,
        width: float = 0.68,
        height: float = 0.98,
        state: str = "default",
        val_font_size: float = 21,
    ):
        super().__init__()
        self.card_w = width
        self.card_h = height
        self.state = state
        self.val_font_size = val_font_size

        fill, stroke, sym = STATE.get(state, STATE["default"])
        is_dim = state == "dim"
        is_active = state not in ("default", "dim")

        self.box = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.11,
            fill_color=fill,
            fill_opacity=1.0,
            stroke_color=stroke,
            stroke_width=STROKE_ACTIVE if is_active else STROKE_REGULAR,
        )
        self.dashed_outline = DashedVMobject(
            RoundedRectangle(
                width=width,
                height=height,
                corner_radius=0.11,
                fill_opacity=0.0,
                stroke_color=STATE["dim"][1],
                stroke_width=STROKE_REGULAR,
            ),
            num_dashes=16,
        )
        for dash in self.dashed_outline:
            dash.set_stroke(color=STATE["dim"][1], width=STROKE_REGULAR, opacity=1.0 if is_dim else 0.0)
        if is_dim:
            self.box.set_stroke(opacity=0.0)

        self.val_txt = make_text(
            value,
            font_size=val_font_size,
            color=DIM_TEXT if is_dim else THEME["text"],
            mono=True,
            weight="NORMAL" if is_dim else "BOLD",
            max_w=width - 0.14,
        )
        self.val_txt.move_to(self.box.get_center() + (UP * 0.16 if sym else 0))

        self.sym_group = self._build_symbol(sym, DIM_TEXT if is_dim else stroke)
        self.add(self.box, self.dashed_outline, self.val_txt, self.sym_group)
        self.set_z_index(10)

    def _build_symbol(self, sym: str, color: str) -> VGroup:
        g = VGroup()
        if sym:
            t = make_text(sym, font_size=15.5, color=color, weight="BOLD")
            t.move_to(self.box.get_center() + DOWN * 0.22)
            t.set_z_index(12)
            g.add(t)
        g.set_z_index(12)
        return g

    def apply_state(self, state: str):
        self.state = state
        fill, stroke, sym = STATE.get(state, STATE["default"])
        is_dim = state == "dim"
        is_active = state not in ("default", "dim")

        self.box.set_fill(fill, opacity=1.0)
        if is_dim:
            self.box.set_stroke(opacity=0.0)
            for dash in self.dashed_outline:
                dash.set_stroke(color=STATE["dim"][1], width=STROKE_REGULAR, opacity=1.0)
        else:
            self.box.set_stroke(stroke, width=STROKE_ACTIVE if is_active else STROKE_REGULAR, opacity=1.0)
            for dash in self.dashed_outline:
                dash.set_stroke(opacity=0.0)

        self.val_txt.set_color(DIM_TEXT if is_dim else THEME["text"])
        self.val_txt.move_to(self.box.get_center() + (UP * 0.16 if sym else 0))

        self.remove(self.sym_group)
        self.sym_group = self._build_symbol(sym, DIM_TEXT if is_dim else stroke)
        self.add(self.sym_group)
        return self


class ArrayTrack:
    """Horizontal row of ItemCards with clean indices below and optional active-range highlight."""

    def __init__(
        self,
        n: int,
        center: list[float],
        card_w: float = 0.68,
        card_h: float = 0.98,
        gap: float = 0.11,
        show_indices: bool = True,
    ):
        self.n = n
        self.center = np.array(center)
        self.card_w = card_w
        self.card_h = card_h
        self.gap = gap
        self.cards: list[ItemCard | None] = [None] * n
        self.slot_centers: list[np.ndarray] = []
        self.indices_group = VGroup()

        total_w = n * card_w + (n - 1) * gap
        start_x = self.center[0] - total_w / 2 + card_w / 2

        for i in range(n):
            pos = np.array([start_x + i * (card_w + gap), self.center[1], 0.0])
            self.slot_centers.append(pos)
            if show_indices:
                idx_t = make_text(str(i), font_size=14, color=THEME["muted"], mono=True)
                idx_t.move_to(pos + DOWN * (card_h / 2 + 0.24))
                self.indices_group.add(idx_t)

        self.group = VGroup(self.indices_group)

    def populate(self, values: list[str]):
        cards_group = VGroup()
        for i, val in enumerate(values):
            c = ItemCard(val, width=self.card_w, height=self.card_h)
            c.move_to(self.slot_centers[i])
            self.cards[i] = c
            cards_group.add(c)
        self.group.add(cards_group)
        return cards_group

    def set_states(self, scene, idx_state_pairs: list[tuple[int, str]], run_time: float = 0.25):
        anims = []
        for idx, st in idx_state_pairs:
            card = self.cards[idx]
            if card is None:
                continue
            target = card.copy().apply_state(st)
            anims.append(card.animate.become(target))
        if anims:
            scene.play(*anims, run_time=run_time)

    def arc_swap(self, scene, i: int, j: int, run_time: float = 0.72, arc_h: float = 0.65, sfx: str | None = None):
        if i == j:
            return
        ci, cj = self.cards[i], self.cards[j]
        assert ci is not None and cj is not None
        pi, pj = self.slot_centers[i], self.slot_centers[j]
        mid = (pi + pj) / 2
        path_i = CubicBezier(pi, mid + UP * arc_h, mid + UP * arc_h, pj)
        path_j = CubicBezier(pj, mid + DOWN * arc_h, mid + DOWN * arc_h, pi)
        if sfx:
            scene.add_sound(sfx, gain=-12)
        scene.play(
            MoveAlongPath(ci, path_i, rate_func=rate_functions.ease_in_out_cubic),
            MoveAlongPath(cj, path_j, rate_func=rate_functions.ease_in_out_cubic),
            run_time=run_time,
        )
        self.cards[i], self.cards[j] = cj, ci

    def fly_card_to(self, scene, src_idx: int, dst_track: "ArrayTrack", dst_idx: int, run_time: float = 0.65, sfx: str | None = None):
        card = self.cards[src_idx]
        assert card is not None
        card.set_z_index(12)
        p0 = card.get_center()
        p1 = dst_track.slot_centers[dst_idx]
        ctrl1 = p0 + DOWN * 0.45 + RIGHT * ((p1[0] - p0[0]) * 0.35)
        ctrl2 = p1 + UP * 0.45 - RIGHT * ((p1[0] - p0[0]) * 0.25)
        path = CubicBezier(p0, ctrl1, ctrl2, p1)
        if sfx:
            scene.add_sound(sfx, gain=-13)
        scene.play(MoveAlongPath(card, path, rate_func=rate_functions.ease_in_out_cubic), run_time=run_time)
        self.cards[src_idx] = None
        dst_track.cards[dst_idx] = card
        dst_track.group.add(card)


class PointerTag(VGroup):
    """Solid capsule pointer pill (dark #172033 or semantic accent fill, white text, zero arrows)."""

    def __init__(self, label: str, fill_color: str | None = None, pointing_down: bool = True):
        super().__init__()
        self.pointing_down = pointing_down
        self.current_idx: int | None = None
        bg_col = fill_color or THEME["text"]
        txt = make_text(label, font_size=14.5, color="#FFFFFF", mono=True, weight="BOLD")
        pill = RoundedRectangle(
            width=max(0.62, txt.width + 0.26),
            height=0.33,
            corner_radius=0.165,
            fill_color=bg_col,
            fill_opacity=1.0,
            stroke_width=0,
        )
        txt.move_to(pill.get_center())
        self.add(pill, txt)
        self.set_z_index(14)

    def slot_pos(self, track: ArrayTrack, idx: int, stack_level: int = 0) -> np.ndarray:
        base = track.slot_centers[idx]
        step = 0.38 * stack_level
        if self.pointing_down:
            return base + UP * (track.card_h / 2 + 0.28 + step)
        return base + DOWN * (track.card_h / 2 + 0.56 + step)

    def glide_to(self, scene, track: ArrayTrack, idx: int, stack_level: int = 0, run_time: float = 0.28, sfx: str | None = None):
        self.current_idx = idx
        if sfx:
            scene.add_sound(sfx, gain=-16)
        scene.play(
            self.animate.move_to(self.slot_pos(track, idx, stack_level=stack_level)),
            run_time=run_time,
            rate_func=rate_functions.smooth,
        )


def resolve_pointer_stacks(
    pointers_and_indices: list[tuple[PointerTag, int]],
) -> list[tuple[PointerTag, int, int]]:
    """Assign non-overlapping stack_level (0, 1, 2...) when pointers land on the same index."""
    counts: dict[tuple[int, bool], int] = {}
    resolved = []
    for ptr, idx in pointers_and_indices:
        key = (idx, ptr.pointing_down)
        lvl = counts.get(key, 0)
        counts[key] = lvl + 1
        resolved.append((ptr, idx, lvl))
    return resolved


class StepCard:
    """Airy focused white card showing the single active comparison & state transition."""

    def __init__(
        self,
        equation: str,
        action: str = "",
        action_state: str = "compare",
        center: list[float] | None = None,
        width: float = 6.20,
        height: float = 1.75,
    ):
        self.center = np.array(center if center is not None else [3.30, -1.65, 0.0])
        self.width = width
        self.bg = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.14,
            fill_color=THEME["panel"],
            fill_opacity=1.0,
            stroke_color=THEME["border"],
            stroke_width=STROKE_PANEL,
        ).move_to(self.center)

        self.eq_txt = make_text(equation, font_size=22, color=THEME["text"], mono=True, weight="BOLD", max_w=width - 0.5)
        self.act_txt = make_text(
            action,
            font_size=16.5,
            color=STATE.get(action_state, STATE["compare"])[1],
            mono=True,
            weight="MEDIUM",
            max_w=width - 0.5,
        )
        if action:
            self.eq_txt.move_to(self.center + UP * 0.24)
            self.act_txt.move_to(self.center + DOWN * 0.28)
        else:
            self.eq_txt.move_to(self.center)

        self.group = VGroup(self.bg, self.eq_txt, self.act_txt)

    def update(self, scene, equation: str, action: str = "", action_state: str = "compare", run_time: float = 0.28):
        new_eq = make_text(equation, font_size=22, color=THEME["text"], mono=True, weight="BOLD", max_w=self.width - 0.5)
        new_act = make_text(
            action,
            font_size=16.5,
            color=STATE.get(action_state, STATE["compare"])[1],
            mono=True,
            weight="MEDIUM",
            max_w=self.width - 0.5,
        )
        if action:
            new_eq.move_to(self.center + UP * 0.24)
            new_act.move_to(self.center + DOWN * 0.28)
        else:
            new_eq.move_to(self.center)

        scene.play(
            FadeOut(self.eq_txt, run_time=run_time * 0.4),
            FadeOut(self.act_txt, run_time=run_time * 0.4),
            FadeIn(new_eq, run_time=run_time * 0.6),
            FadeIn(new_act, run_time=run_time * 0.6),
            run_time=run_time,
        )
        self.group.remove(self.eq_txt, self.act_txt)
        self.eq_txt, self.act_txt = new_eq, new_act
        self.group.add(self.eq_txt, self.act_txt)


class CallStackRail:
    """Depth-capped vertical call stack (only instantiate during active recursion)."""

    def __init__(
        self,
        title: str,
        center: list[float],
        width: float = 2.60,
        height: float = 2.15,
        max_visible: int = 3,
    ):
        self.center = np.array(center)
        self.width = width
        self.height = height
        self.max_visible = max_visible
        self.all_frames: list[tuple[str, str]] = []
        self.visible_mobs: list[VGroup] = []

        self.bg = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.12,
            fill_color=THEME["panel"],
            fill_opacity=1.0,
            stroke_color=THEME["border"],
            stroke_width=STROKE_PANEL,
        ).move_to(self.center)

        self.title = make_text(title, font_size=15, color=THEME["muted"], mono=True, weight="BOLD", max_w=width - 0.3)
        self.title.next_to(self.bg.get_top(), DOWN, buff=0.14)
        self.group = VGroup(self.bg, self.title)

    def _make_frame_mob(self, text: str, state: str, y: float) -> VGroup:
        fill, stroke, _ = STATE.get(state, STATE["default"])
        box = RoundedRectangle(
            width=self.width - 0.28,
            height=0.36,
            corner_radius=0.07,
            fill_color=fill,
            fill_opacity=1.0,
            stroke_color=stroke,
            stroke_width=1.5,
        )
        t = make_text(text, font_size=14, color=DIM_TEXT if state == "dim" else stroke, mono=True, weight="BOLD", max_w=self.width - 0.4)
        t.move_to(box.get_center())
        return VGroup(box, t).move_to([self.center[0], y, 0])

    def _rebuild_visible(self) -> VGroup:
        new_group = VGroup()
        bottom_y = self.bg.get_bottom()[1] + 0.28
        step = 0.42
        hidden = max(0, len(self.all_frames) - self.max_visible)
        shown = self.all_frames[-self.max_visible:] if hidden else self.all_frames

        slot = 0
        if hidden > 0:
            new_group.add(self._make_frame_mob(f"… (+{hidden} khung)", "dim", bottom_y))
            slot = 1
        for text, st in shown:
            if bottom_y + slot * step > self.title.get_bottom()[1] - 0.20:
                break
            new_group.add(self._make_frame_mob(text, st, bottom_y + slot * step))
            slot += 1
        return new_group

    def push(self, scene, text: str, state: str = "compare", run_time: float = 0.30, sfx: str | None = None):
        self.all_frames.append((text, state))
        new_vis = self._rebuild_visible()
        if sfx:
            scene.add_sound(sfx, gain=-15)
        old_mobs = list(self.visible_mobs)
        anims = [FadeOut(m, run_time=run_time * 0.4) for m in old_mobs]
        anims.append(FadeIn(new_vis, shift=UP * 0.10, run_time=run_time * 0.7))
        scene.play(*anims, run_time=run_time)
        for m in old_mobs:
            self.group.remove(m)
        self.visible_mobs = list(new_vis)
        self.group.add(*self.visible_mobs)

    def pop(self, scene, run_time: float = 0.28, sfx: str | None = None):
        if not self.all_frames:
            return
        self.all_frames.pop()
        new_vis = self._rebuild_visible()
        if sfx:
            scene.add_sound(sfx, gain=-16)
        old_mobs = list(self.visible_mobs)
        anims = [FadeOut(m, shift=DOWN * 0.10, run_time=run_time * 0.5) for m in old_mobs]
        if len(new_vis) > 0:
            anims.append(FadeIn(new_vis, run_time=run_time * 0.6))
        scene.play(*anims, run_time=run_time)
        for m in old_mobs:
            self.group.remove(m)
        self.visible_mobs = list(new_vis)
        self.group.add(*self.visible_mobs)
