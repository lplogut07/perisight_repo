# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PeriSight – Comparison Animation                                        ║
# ║  "Sin PeriSight" vs "Con PeriSight"  ·  waste_pct distribution shift     ║
# ║  Requires: manim community >= 0.17  |  numpy                             ║
# ╠══════════════════════════════════════════════════════════════════════════╣
# ║  Render (1080p, production):                                             ║
# ║    manim -pqh perisight_comparison.py PeriSightImpact                    ║
# ║  Render (480p, fast preview):                                            ║
# ║    manim -pql perisight_comparison.py PeriSightImpact                    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from manim import *
import numpy as np

# ── Palette (same visual identity as perisight_animation.py) ─────────────────
# Cambia esto:
NEON_BLUE = "#00D4FF"
SOFT_RED = "#FF4D6D"
NEON_YELLOW = "#FFE600"
CORP_GREY = "#7A8A99"


class PeriSightImpact(Scene):
    """
    Two-act comparison:
      Act 1 · 'Sin PeriSight'  – right-shifted Gaussian (μ = 23.51 %, σ = 8.2)
      Act 2 · 'Con PeriSight'  – smooth morph to left (μ = 20.51 %, σ = 6.1)
    Trigger: PeriSight logo materialises between the two acts.
    """

    def construct(self):
        self.camera.background_color = "#000000"

        # ── Distribution parameters ──────────────────────────────────────────
        MU_SIN,  SIG_SIN = 23.51, 8.20   # wide, right-shifted  → high waste
        MU_CON,  SIG_CON = 20.51, 6.10   # narrow, left-shifted → reduced waste

        def gauss(x: float, mu: float, sig: float) -> float:
            return float(
                np.exp(-0.5 * ((x - mu) / sig) ** 2) /
                (sig * np.sqrt(2.0 * np.pi))
            )

        # ── Axes ─────────────────────────────────────────────────────────────
        ax = Axes(
            x_range=[0, 50, 10],
            y_range=[0, 0.082, 0.02],
            x_length=10.2,
            y_length=4.8,
            axis_config={
                "color":           CORP_GREY,
                "stroke_width":    0.85,
                "include_tip":     False,
                "include_numbers": False,
            },
        ).shift(DOWN * 0.45)

        # Manual x-tick labels (cleaner than built-in numbers)
        x_ticks = VGroup(*[
            MathTex(rf"{v}\%", font_size=15, color=CORP_GREY)
            .next_to(ax.c2p(v, 0), DOWN, buff=0.18)
            for v in range(5, 50, 5)
        ])
        x_lbl = MathTex(
            r"\text{waste\_pct}\;(\%)", font_size=20, color=CORP_GREY
        ).next_to(ax.x_axis.get_right(), RIGHT, buff=0.08)
        y_lbl = MathTex(
            r"\text{Densidad}", font_size=18, color=CORP_GREY
        ).next_to(ax.y_axis.get_top(), UL, buff=0.06)

        # ── Title ─────────────────────────────────────────────────────────────
        title = Text(
            "Distribución de Merma:  Sin vs Con Markdown",
            font_size=27, color=WHITE, weight="BOLD",
        ).to_edge(UP, buff=0.35)

        # ══════════════════════════════════════════════════════════════════════
        # SIN PERISIGHT  –  static red curve (remains visible throughout)
        # ══════════════════════════════════════════════════════════════════════
        curve_sin = ax.plot(
            lambda x: gauss(x, MU_SIN, SIG_SIN),
            x_range=[2, 48, 0.12],
            color=SOFT_RED,
            stroke_width=2.4,
        )
        area_sin = ax.get_area(
            curve_sin, x_range=[2, 48],
            color=[SOFT_RED, "#1A0008"],
            opacity=0.18,
        )
        vl_sin = DashedLine(
            ax.c2p(MU_SIN, 0),
            ax.c2p(MU_SIN, gauss(MU_SIN, MU_SIN, SIG_SIN)),
            color=SOFT_RED, stroke_width=1.0, dash_length=0.08,
        )
        lbl_sin_mu = MathTex(
            r"\mu_1 = 23.51\%", font_size=17, color=SOFT_RED
        ).next_to(ax.c2p(MU_SIN, 0), DOWN, buff=0.22)

        # ══════════════════════════════════════════════════════════════════════
        # TRANSITION CURVE  –  always_redraw on ValueTrackers
        # Starts overlapping the sin curve, then shifts left and narrows
        # ══════════════════════════════════════════════════════════════════════
        mu_t = ValueTracker(MU_SIN)
        sig_t = ValueTracker(SIG_SIN)

        def _build_trans_curve() -> ParametricFunction:
            mu = mu_t.get_value()
            sig = sig_t.get_value()
            # progress 0→1 drives red→neon-blue colour transition
            p = float(np.clip((MU_SIN - mu) / (MU_SIN - MU_CON), 0.0, 1.0))
            col = interpolate_color(ManimColor(SOFT_RED), ManimColor(NEON_BLUE), p)
            return ax.plot(
                lambda x: gauss(x, mu, sig),
                x_range=[2, 48, 0.12],
                color=col,
                stroke_width=2.8,
            )

        trans_curve = always_redraw(_build_trans_curve)

        # ══════════════════════════════════════════════════════════════════════
        # CON PERISIGHT  –  final static state (for area fill + annotations)
        # ══════════════════════════════════════════════════════════════════════
        curve_con_final = ax.plot(
            lambda x: gauss(x, MU_CON, SIG_CON),
            x_range=[2, 48, 0.12],
            color=NEON_BLUE,
            stroke_width=2.8,
        )
        area_con = ax.get_area(
            curve_con_final, x_range=[2, 48],
            color=[NEON_BLUE, "#000D1A"],
            opacity=0.22,
        )
        vl_con = DashedLine(
            ax.c2p(MU_CON, 0),
            ax.c2p(MU_CON, gauss(MU_CON, MU_CON, SIG_CON)),
            color=NEON_BLUE, stroke_width=1.0, dash_length=0.08,
        )
        lbl_con_mu = MathTex(
            r"\mu_2 = 20.51\%", font_size=17, color=NEON_BLUE
        ).next_to(ax.c2p(MU_CON, 0), DOWN, buff=0.22)

        # ── Legend (top-right) ────────────────────────────────────────────────
        def _legend_row(col: str, label: str) -> VGroup:
            return VGroup(
                Line(LEFT * 0.32, RIGHT * 0.32, color=col, stroke_width=2.2),
                Text(label, font_size=15, color=col),
            ).arrange(RIGHT, buff=0.14)

        row_sin = _legend_row(SOFT_RED,  "Sin Markdown")
        row_con = _legend_row(NEON_BLUE, "Con Markdown")
        legend = VGroup(row_sin, row_con).arrange(
            DOWN, buff=0.22, aligned_edge=LEFT)
        legend.to_corner(UR, buff=0.55).shift(DOWN * 1.55)
        legend_frame = SurroundingRectangle(
            legend, color=CORP_GREY, buff=0.22,
            stroke_width=0.55, corner_radius=0.08,
        )

        # ── Δμ arrow (shown after transition) ────────────────────────────────
        y_arr = gauss(MU_SIN, MU_SIN, SIG_SIN) * 0.14   # slightly above x-axis
        delta_arr = DoubleArrow(
            ax.c2p(MU_CON, y_arr),
            ax.c2p(MU_SIN, y_arr),
            color=NEON_YELLOW,
            stroke_width=1.2,
            max_tip_length_to_length_ratio=0.10,
            buff=0.0,
        )
        delta_lbl = MathTex(
            r"\Delta\mu = -3.00\%", font_size=18, color=NEON_YELLOW
        ).next_to(delta_arr, UP, buff=0.13)

        # ── PeriSight logo  (eye symbol + wordmark) ───────────────────────────
        # Outer ring
        ps_outer = Circle(
            radius=0.40, color=NEON_BLUE,
            stroke_width=1.6, fill_opacity=0.0,
        )
        # Inner pupil
        ps_inner = Dot(radius=0.12, color=NEON_BLUE, fill_opacity=1.0)
        ps_inner.move_to(ps_outer.get_center())
        # Horizontal axis line through the eye
        ps_axis = Line(
            ps_outer.get_left(), ps_outer.get_right(),
            color=NEON_BLUE, stroke_width=0.7,
        ).set_opacity(0.45)
        ps_mark = VGroup(ps_outer, ps_axis, ps_inner)

        ps_name = Text("PeriSight", font_size=21,
                       color=NEON_BLUE, weight="BOLD")
        ps_name.next_to(ps_mark, RIGHT, buff=0.20)
        logo = VGroup(ps_mark, ps_name)
        logo.to_corner(UL, buff=0.45).shift(DOWN * 0.05)

        # ── p-value ribbon (bottom) ───────────────────────────────────────────
        pval_bg = RoundedRectangle(
            width=10.6, height=0.62,
            corner_radius=0.08,
            fill_color="#001022", fill_opacity=0.93,
            stroke_color=NEON_BLUE, stroke_width=0.72,
        ).to_edge(DOWN, buff=0.20)

        pval_txt = Text(
            "p-valor < 0.0001  ·  Reducción estadísticamente significativa"
            "  (t-Student,  n = 100,000)",
            font_size=15, color=WHITE,
        ).move_to(pval_bg.get_center())

        pval = VGroup(pval_bg, pval_txt)

        # ══════════════════════════════════════════════════════════════════════
        # ANIMATION SEQUENCE
        # ══════════════════════════════════════════════════════════════════════

        # ── 1 · Title + axes ─────────────────────────────────────────────────
        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.8)
        self.play(
            Create(ax),
            FadeIn(x_ticks), FadeIn(x_lbl), FadeIn(y_lbl),
            run_time=1.0,
        )

        # ── 2 · Sin PeriSight distribution ───────────────────────────────────
        self.play(
            Create(curve_sin),
            FadeIn(area_sin),
            run_time=1.6,
        )
        self.play(
            Create(vl_sin),
            Write(lbl_sin_mu),
            FadeIn(legend_frame),
            FadeIn(row_sin),
            run_time=0.9,
        )
        self.wait(0.5)

        # ── 3 · PeriSight logo materialises (visual trigger) ──────────────────
        self.play(
            GrowFromCenter(ps_outer),
            GrowFromCenter(ps_inner),
            FadeIn(ps_axis),
            run_time=0.75,
        )
        self.play(Write(ps_name), run_time=0.65)

        # Radial flash on the logo dot
        self.play(
            Flash(
                ps_inner,
                color=NEON_BLUE,
                flash_radius=0.55,
                line_length=0.18,
                num_lines=10,
                line_stroke_width=1.1,
            ),
            run_time=0.55,
        )
        self.wait(0.3)

        # ── 4 · Transition: curve shifts left and narrows  ────────────────────
        # Add the always_redraw curve (starts identical to the sin curve)
        self.add(trans_curve)

        self.play(
            mu_t.animate.set_value(MU_CON),
            sig_t.animate.set_value(SIG_CON),
            run_time=2.5,
            rate_func=smooth,
        )

        # ── 5 · Swap always_redraw for static curve, add blue area ────────────
        # The swap is visually seamless (same shape/colour at this point)
        self.remove(trans_curve)
        self.add(curve_con_final)

        self.play(
            FadeIn(area_con),
            Create(vl_con),
            Write(lbl_con_mu),
            FadeIn(row_con),
            run_time=1.0,
        )

        # ── 6 · Δμ double-headed arrow ────────────────────────────────────────
        self.play(
            Create(delta_arr),
            Write(delta_lbl),
            run_time=0.9,
        )

        # ── 7 · p-value ribbon ────────────────────────────────────────────────
        self.play(FadeIn(pval, shift=UP * 0.12), run_time=0.8)

        # ── 8 · Final glow pulse on the Con PeriSight curve ───────────────────
        self.play(curve_con_final.animate.set_stroke(width=5.2), run_time=0.28)
        self.play(curve_con_final.animate.set_stroke(width=2.8), run_time=0.42)

        self.wait(2.5)
