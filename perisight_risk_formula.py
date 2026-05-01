# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PeriSight – Risk Formula Animation                                      ║
# ║  Animates the composite risk score formula term by term,                 ║
# ║  resolves it numerically, and triggers an ALTO RIESGO alert circle.      ║
# ║  Requires: manim community >= 0.17  |  numpy                             ║
# ╠══════════════════════════════════════════════════════════════════════════╣
# ║  Render (1080p):  manim -pqh perisight_risk_formula.py PeriSightRisk     ║
# ║  Render (preview): manim -pql perisight_risk_formula.py PeriSightRisk    ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from manim import *
import numpy as np

# ── Palette ───────────────────────────────────────────────────────────────────
NEON_BLUE    = "#00D4FF"
CORP_GREY    = "#7A8A99"

# Semáforo (traffic-light) — one colour per formula term
GREEN_SAFE   = "#00DD66"    # reference only (low risk)
YELLOW_WARN  = "#FFCC00"    # Term 2 · days_until_expiry
ORANGE_HIGH  = "#FF8C00"    # Term 1 · spoilage_risk
RED_ALERT    = "#FF2244"    # Term 3 · waste_pct_cat  |  final alert


class PeriSightRisk(Scene):
    """
    Four-act animation:
      Act 1 · Formula appears in LaTeX
      Act 2 · Each term glows with its traffic-light colour;
               minimalist icons materialise below
      Act 3 · Numerical substitution + result (risk_score = 0.726)
      Act 4 · Formula collapses → pulsing red alert circle
    """

    def construct(self):
        self.camera.background_color = "#000000"
        self._act1_formula()
        self._act2_term_highlights()
        self._act3_numerical()
        self._act4_alert()

    # ══════════════════════════════════════════════════════════════════════════
    # Geometric icon factories
    # ══════════════════════════════════════════════════════════════════════════

    @staticmethod
    def _thermometer(color: str) -> VGroup:
        """Minimalist thermometer: tube + mercury fill + bulb + tick marks."""
        tube = RoundedRectangle(
            width=0.13, height=0.65, corner_radius=0.065,
            stroke_color=color, stroke_width=1.8, fill_opacity=0.0,
        )
        mercury = Rectangle(
            width=0.07, height=0.50,
            fill_color=color, fill_opacity=0.88, stroke_width=0,
        ).align_to(tube, DOWN).shift(UP * 0.04)
        bulb = Circle(
            radius=0.16,
            fill_color=color, fill_opacity=1.0,
            stroke_color=color, stroke_width=1.8,
        ).next_to(tube, DOWN, buff=-0.09)
        ticks = VGroup(*[
            Line(LEFT * 0.07, RIGHT * 0.04, stroke_width=1.0, color=color)
            .move_to(tube.get_center() + UP * (0.14 - 0.11 * k))
            for k in range(3)
        ])
        return VGroup(tube, mercury, bulb, ticks)

    @staticmethod
    def _clock(color: str) -> VGroup:
        """Minimalist clock: face + hour/minute hands + cardinal ticks."""
        r = 0.29
        face = Circle(radius=r, stroke_color=color, stroke_width=1.8, fill_opacity=0.0)
        a_h  = PI / 2 + PI / 4          # hour hand  ~10:00
        a_m  = PI / 2 - PI / 5          # minute hand ~12:48  (urgency: almost up)
        hour = Line(
            ORIGIN,
            np.array([r * 0.52 * np.cos(a_h), r * 0.52 * np.sin(a_h), 0]),
            color=color, stroke_width=2.2,
        )
        minute = Line(
            ORIGIN,
            np.array([r * 0.78 * np.cos(a_m), r * 0.78 * np.sin(a_m), 0]),
            color=color, stroke_width=1.4,
        )
        centre = Dot(radius=0.028, color=color)
        # Cardinal tick marks
        ticks = VGroup(*[
            Line(
                np.array([r * 0.80 * np.cos(a), r * 0.80 * np.sin(a), 0]),
                np.array([r       * np.cos(a), r       * np.sin(a), 0]),
                color=color,
                stroke_width=1.2 if np.isclose(a, PI / 2) else 0.9,
            )
            for a in [0, PI / 2, PI, 3 * PI / 2]
        ])
        return VGroup(face, ticks, hour, minute, centre)

    @staticmethod
    def _bar_chart(color: str) -> VGroup:
        """Minimalist ascending bar chart: three bars + baseline."""
        bars = VGroup(*[
            Rectangle(
                width=0.15, height=h,
                fill_color=color, fill_opacity=op,
                stroke_width=0,
            )
            for h, op in [(0.23, 0.48), (0.40, 0.72), (0.58, 1.00)]
        ]).arrange(RIGHT, buff=0.06, aligned_edge=DOWN)
        base = Line(
            bars.get_left()  + LEFT  * 0.05,
            bars.get_right() + RIGHT * 0.05,
            color=color, stroke_width=1.2,
        ).next_to(bars, DOWN, buff=0.0)
        return VGroup(bars, base)

    # ══════════════════════════════════════════════════════════════════════════
    # ACT 1 · Formula
    # ══════════════════════════════════════════════════════════════════════════
    def _act1_formula(self):
        header = Text(
            "Motor de Riesgo  ·  PeriSight",
            font_size=32, color=NEON_BLUE, weight="BOLD",
        ).to_edge(UP, buff=0.38)

        thresholds = MathTex(
            r"\text{Bajo} < 0.33 \;\cdot\; "
            r"\text{Moderado} \in [0.33,\,0.66] \;\cdot\; "
            r"\textbf{Alto} > 0.66",
            font_size=17, color=CORP_GREY,
        ).next_to(header, DOWN, buff=0.18)

        # Formula split into indexable parts for selective colouring
        # [0]  risk_score
        # [1]  =
        # [2]  0.5          ← ORANGE_HIGH
        # [3]  ·
        # [4]  spoilage_risk
        # [5]  +
        # [6]  0.3          ← YELLOW_WARN
        # [7]  ·
        # [8]  \tfrac{1}{\max(\text{days},\,1)}
        # [9]  +
        # [10] 0.2          ← RED_ALERT
        # [11] ·
        # [12] waste_pct_cat
        self.formula = MathTex(
            r"\text{risk\_score}",
            r"=",
            r"0.5",
            r"\cdot",
            r"\text{spoilage\_risk}",
            r"+",
            r"0.3",
            r"\cdot",
            r"\tfrac{1}{\max(\text{days},\,1)}",
            r"+",
            r"0.2",
            r"\cdot",
            r"\text{waste\_pct\_cat}",
            font_size=31,
        )
        self.formula.scale_to_fit_width(12.6)
        self.formula.move_to(UP * 1.55)

        # Pre-colour the weight coefficients with their term colours
        self.formula[2].set_color(ORANGE_HIGH)
        self.formula[6].set_color(YELLOW_WARN)
        self.formula[10].set_color(RED_ALERT)

        self.play(FadeIn(header,     shift=DOWN * 0.12), run_time=0.7)
        self.play(FadeIn(thresholds, shift=DOWN * 0.08), run_time=0.6)
        self.play(Write(self.formula),                   run_time=2.4)
        self.wait(0.45)

        # Persist for later fade-out
        self._header     = header
        self._thresholds = thresholds

    # ══════════════════════════════════════════════════════════════════════════
    # ACT 2 · Term-by-term glow + icons
    # ══════════════════════════════════════════════════════════════════════════
    def _act2_term_highlights(self):
        f = self.formula

        term_specs = [
            # (formula indices,  colour,       icon factory,    caption)
            ([2, 3, 4],  ORANGE_HIGH, self._thermometer, "Calidad del producto"),
            ([6, 7, 8],  YELLOW_WARN, self._clock,       "Urgencia temporal"),
            ([10, 11, 12], RED_ALERT, self._bar_chart,   "Historial de categoría"),
        ]

        self._icons_group = VGroup()
        self._rects_group = VGroup()

        for idxs, col, icon_fn, caption in term_specs:
            term_vg = VGroup(*[f[k] for k in idxs])

            # ── Glow: scale-pulse + colour change ────────────────────────────
            self.play(
                Indicate(term_vg, color=col, scale_factor=1.16),
                run_time=0.75,
            )
            rect = SurroundingRectangle(
                term_vg, color=col, buff=0.10,
                stroke_width=1.5, corner_radius=0.06,
            )
            self.play(
                Create(rect),
                term_vg.animate.set_color(col),
                run_time=0.48,
            )

            # ── Icon below the highlighted term ──────────────────────────────
            icon = icon_fn(col).scale(0.88)
            icon.move_to(term_vg.get_center() + DOWN * 1.72)

            lbl = Text(caption, font_size=13, color=col)
            lbl.next_to(icon, DOWN, buff=0.16)

            connector = DashedLine(
                term_vg.get_bottom() + DOWN * 0.10,
                icon.get_top()       + UP   * 0.08,
                color=col, stroke_width=0.75, dash_length=0.07,
            ).set_opacity(0.55)

            self.play(
                Create(connector),
                FadeIn(icon, shift=UP * 0.14),
                FadeIn(lbl,  shift=UP * 0.10),
                run_time=0.80,
            )
            self.wait(0.20)

            self._icons_group.add(icon, lbl, connector)
            self._rects_group.add(rect)

        self.wait(0.45)

    # ══════════════════════════════════════════════════════════════════════════
    # ACT 3 · Numerical resolution
    # ══════════════════════════════════════════════════════════════════════════
    def _act3_numerical(self):
        # Declutter: remove icons, connectors, rects and thresholds bar
        self.play(
            FadeOut(self._icons_group),
            FadeOut(self._rects_group),
            FadeOut(self._thresholds),
            run_time=0.70,
        )

        # ── Step 1 · substituted values ──────────────────────────────────────
        # spoilage_risk = 0.88 | days_until_expiry = 2 → 1/2 = 0.500
        # waste_pct_cat = 0.68 (normalised 0-1)
        sub = MathTex(
            r"=\;0.5\,(",  r"0.88",  r")\;+\;0.3\,(",
            r"0.500",       r")\;+\;0.2\,(",  r"0.68",  r")",
            font_size=27,
        ).next_to(self.formula, DOWN, buff=0.52)
        sub[1].set_color(ORANGE_HIGH)   # 0.88
        sub[3].set_color(YELLOW_WARN)   # 0.500
        sub[5].set_color(RED_ALERT)     # 0.68

        self.play(FadeIn(sub, shift=UP * 0.08), run_time=0.95)
        self.wait(0.28)

        # ── Step 2 · partial products ─────────────────────────────────────────
        partial = MathTex(
            r"=\;",
            r"0.440",
            r"\;+\;",
            r"0.150",
            r"\;+\;",
            r"0.136",
            font_size=27,
        ).next_to(sub, DOWN, buff=0.38)
        partial[1].set_color(ORANGE_HIGH)
        partial[3].set_color(YELLOW_WARN)
        partial[5].set_color(RED_ALERT)

        self.play(FadeIn(partial, shift=UP * 0.08), run_time=0.80)
        self.wait(0.22)

        # ── Step 3 · final result ─────────────────────────────────────────────
        result = MathTex(
            r"=\;\mathbf{0.726}",
            font_size=44, color=RED_ALERT,
        ).next_to(partial, DOWN, buff=0.35)

        note = MathTex(
            r"0.726 > 0.66 \;\Rightarrow\; \textbf{ALTO}",
            font_size=20, color=RED_ALERT,
        ).next_to(result, RIGHT, buff=0.40)

        self.play(Write(result),                          run_time=0.90)
        self.play(FadeIn(note, shift=LEFT * 0.10),        run_time=0.72)
        self.wait(0.55)

        # Persist for act 4 fade-out
        self._all_formula_group = VGroup(
            self._header, self.formula,
            sub, partial, result, note,
        )

    # ══════════════════════════════════════════════════════════════════════════
    # ACT 4 · Alert circle
    # ══════════════════════════════════════════════════════════════════════════
    def _act4_alert(self):
        # Collapse everything to ORIGIN
        self.play(
            self._all_formula_group.animate
                .scale(0.04).move_to(ORIGIN).set_opacity(0),
            run_time=1.05,
        )
        self.remove(self._all_formula_group)

        # ── Build alert circle ────────────────────────────────────────────────
        circle = Circle(
            radius=2.25,
            fill_color=RED_ALERT, fill_opacity=0.0,
            stroke_color=RED_ALERT, stroke_width=2.5,
        )

        score_line = MathTex(
            r"\text{risk\_score} = \mathbf{0.726}",
            font_size=21, color=WHITE,
        ).move_to(UP * 0.88)

        alert_txt = Text(
            "ALTO RIESGO",
            font_size=54, color=WHITE, weight="BOLD",
        )

        divider = Line(
            LEFT * 1.55, RIGHT * 1.55,
            color=WHITE, stroke_width=0.75,
        ).next_to(alert_txt, DOWN, buff=0.22)

        action_txt = Text(
            "Aplicar Markdown Inmediato",
            font_size=22, color=WHITE,
        ).move_to(DOWN * 0.82)

        # ── Materialise ───────────────────────────────────────────────────────
        self.play(Create(circle),                          run_time=0.65)
        self.play(
            circle.animate.set_fill(RED_ALERT, opacity=0.86),
            run_time=0.60,
        )
        self.play(
            LaggedStart(
                FadeIn(score_line,  shift=DOWN * 0.08),
                Write(alert_txt),
                Create(divider),
                FadeIn(action_txt, shift=UP  * 0.08),
                lag_ratio=0.28,
            ),
            run_time=1.55,
        )
        self.wait(0.35)

        # ── Three pulsing rings ───────────────────────────────────────────────
        for _ in range(3):
            ring = Circle(
                radius=2.25,
                fill_opacity=0.0,
                stroke_color=RED_ALERT,
                stroke_width=2.0,
            )
            self.add(ring)
            self.play(
                ring.animate.scale(1.32).set_opacity(0.0),
                run_time=0.72,
                rate_func=linear,
            )
            self.remove(ring)

        # ── Semáforo strip at bottom ──────────────────────────────────────────
        strip_bg = RoundedRectangle(
            width=9.0, height=0.62, corner_radius=0.08,
            fill_color="#040F1A", fill_opacity=0.93,
            stroke_color=RED_ALERT, stroke_width=0.68,
        ).to_edge(DOWN, buff=0.22)

        def _dot_label(col: str, text: str) -> VGroup:
            return VGroup(
                Dot(radius=0.13, color=col, fill_opacity=0.88),
                Text(text, font_size=13, color=col),
            ).arrange(RIGHT, buff=0.13)

        sema = VGroup(
            _dot_label(GREEN_SAFE,  "Bajo  < 0.33"),
            _dot_label(YELLOW_WARN, "Moderado  0.33–0.66"),
            _dot_label(RED_ALERT,   "Alto  > 0.66  ◀ activo"),
        ).arrange(RIGHT, buff=0.70)
        sema.move_to(strip_bg.get_center())

        self.play(
            FadeIn(strip_bg),
            FadeIn(sema, shift=UP * 0.10),
            run_time=0.80,
        )

        # ── Final glow pulse on circle stroke ────────────────────────────────
        self.play(circle.animate.set_stroke(width=5.5), run_time=0.28)
        self.play(circle.animate.set_stroke(width=2.5), run_time=0.45)

        self.wait(2.5)
