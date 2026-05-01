# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PeriSight – Global Food Waste Loss Counter                              ║
# ║  Counter 0 → $1,000,000,000,000 (trembling red) · cut by green logo     ║
# ║  Render (1080p): manim -qh perisight_losses.py PeriSightLosses           ║
# ╚══════════════════════════════════════════════════════════════════════════╝
from manim import *
import numpy as np

NEON_BLUE   = "#00D4FF"
NEON_GREEN  = "#00FF88"
SOFT_RED    = "#FF2244"
CORP_GREY   = "#7A8A99"

MAX_VAL = 1_000_000_000_000  # $1 trillion


class PeriSightLosses(Scene):
    def construct(self):
        self.camera.background_color = "#000000"
        rng = np.random.default_rng(7)

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text(
            "Pérdidas Globales por Merma Alimentaria",
            font_size=28, color=SOFT_RED, weight="BOLD",
        ).to_edge(UP, buff=0.40)
        subtitle = Text(
            "Cada año, las pérdidas se acumulan sin control...",
            font_size=16, color=CORP_GREY,
        ).next_to(title, DOWN, buff=0.15)

        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.8)
        self.play(FadeIn(subtitle), run_time=0.5)
        self.wait(0.3)

        # ── Counter with trembling via always_redraw ──────────────────────────
        val_t   = ValueTracker(0.0)
        shake_t = ValueTracker(0.0)

        def _build_counter():
            amp = shake_t.get_value()
            dx  = float(rng.uniform(-amp, amp)) if amp > 0.001 else 0.0
            dy  = float(rng.uniform(-amp, amp)) if amp > 0.001 else 0.0
            v   = int(val_t.get_value())
            return Text(
                f"${v:,}",
                font_size=54,
                color=SOFT_RED,
                weight="BOLD",
            ).move_to(ORIGIN + RIGHT * dx + UP * dy)

        counter = always_redraw(_build_counter)
        self.add(counter)

        # ── Phase 1: ramp 0 → $1T, shake increases as value rises ────────────
        self.play(
            val_t.animate.set_value(MAX_VAL),
            shake_t.animate.set_value(0.12),
            run_time=5.5,
            rate_func=rush_into,
        )

        # ── Phase 2: hold at $1T trembling for a moment ───────────────────────
        self.wait(0.6)

        # ── Phase 3: freeze counter as static text ────────────────────────────
        self.remove(counter)
        final_txt = Text(
            "$1,000,000,000,000",
            font_size=54, color=SOFT_RED, weight="BOLD",
        ).move_to(ORIGIN)
        self.add(final_txt)

        # Manual trembling on frozen text
        for _ in range(10):
            dx = float(rng.uniform(-0.09, 0.09))
            dy = float(rng.uniform(-0.09, 0.09))
            self.play(
                final_txt.animate.shift(RIGHT * dx + UP * dy),
                run_time=0.05,
                rate_func=linear,
            )
        final_txt.move_to(ORIGIN)

        # ── Phase 4: green slash cuts through ────────────────────────────────
        slash = Line(
            ORIGIN + LEFT * 6.5 + DOWN * 1.4,
            ORIGIN + RIGHT * 6.5 + UP * 1.4,
            color=NEON_GREEN,
            stroke_width=10,
        )
        self.play(Create(slash), run_time=0.30, rate_func=linear)

        # Flash on the slash center
        self.play(
            Flash(
                slash.get_center(),
                color=NEON_GREEN,
                flash_radius=0.8,
                line_length=0.30,
                num_lines=12,
                line_stroke_width=1.5,
            ),
            run_time=0.35,
        )

        # ── Phase 5: counter explodes out, PeriSight logo materialises ────────
        # Build PeriSight logo in green
        ps_outer = Circle(radius=0.55, color=NEON_GREEN,
                          stroke_width=2.2, fill_opacity=0.0)
        ps_inner = Dot(radius=0.18, color=NEON_GREEN, fill_opacity=1.0)
        ps_inner.move_to(ps_outer.get_center())
        ps_axis  = Line(
            ps_outer.get_left(), ps_outer.get_right(),
            color=NEON_GREEN, stroke_width=1.0,
        ).set_opacity(0.45)
        ps_mark  = VGroup(ps_outer, ps_axis, ps_inner)
        ps_name  = Text("PeriSight", font_size=36, color=NEON_GREEN, weight="BOLD")
        ps_name.next_to(ps_mark, RIGHT, buff=0.30)
        logo     = VGroup(ps_mark, ps_name).move_to(ORIGIN + UP * 0.55)

        prevent_txt = Text(
            "Prevenido con inteligencia de datos",
            font_size=20, color=NEON_GREEN,
        ).next_to(logo, DOWN, buff=0.40)

        saving_txt = Text(
            "Reduce tu merma hasta un 12 % con PeriSight",
            font_size=16, color=CORP_GREY,
        ).next_to(prevent_txt, DOWN, buff=0.20)

        self.play(
            FadeOut(final_txt, scale=1.6, run_time=0.55),
            FadeOut(slash,     run_time=0.40),
            GrowFromCenter(logo, run_time=0.80),
        )
        self.play(
            FadeIn(prevent_txt, shift=UP * 0.10),
            run_time=0.65,
        )
        self.play(
            FadeIn(saving_txt, shift=UP * 0.08),
            run_time=0.55,
        )

        # Final glow pulse on logo dot
        self.play(
            Flash(
                ps_inner,
                color=NEON_GREEN,
                flash_radius=0.65,
                line_length=0.22,
                num_lines=10,
                line_stroke_width=1.2,
            ),
            run_time=0.50,
        )

        self.wait(2.5)
