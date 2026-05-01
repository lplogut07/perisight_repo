# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PeriSight – High-Tech Manim Animation                                   ║
# ║  Requires: manim community >= 0.17  |  numpy                             ║
# ╠══════════════════════════════════════════════════════════════════════════╣
# ║  Render (4K, slow but final):                                            ║
# ║    manim -pqk perisight_animation.py PeriSightAnalytics                  ║
# ║  Render (1080p, production):                                             ║
# ║    manim -pqh perisight_animation.py PeriSightAnalytics                  ║
# ║  Render (480p, fast preview):                                            ║
# ║    manim -pql perisight_animation.py PeriSightAnalytics                  ║
# ╚══════════════════════════════════════════════════════════════════════════╝

from manim import *
import numpy as np

# ── Palette ──────────────────────────────────────────────────────────────────
NEON_BLUE   = "#00D4FF"
NEON_CYAN   = "#00FFFF"
NEON_YELLOW = "#FFE600"
DARK_CELL   = "#001833"
RED_NEG     = "#FF2244"


class PeriSightAnalytics(Scene):
    """
    Three-act animation:
      1 · Dot matrix  – 100,000 transactional records
      2 · Kendall correlation matrix  – handling_score ↔ quality_grade
      3 · t-Student bell curve  – 95 % confidence interval on profit margin
    """

    def construct(self):
        self.camera.background_color = "#000000"
        self._dot_matrix()
        self._correlation_matrix()
        self._bell_curve()

    # ══════════════════════════════════════════════════════════════════════════
    # SCENE 1 · Dot matrix  (100,000 registros transaccionales)
    # ══════════════════════════════════════════════════════════════════════════
    def _dot_matrix(self):
        header = Text(
            "PeriSight  ·  Analytics Engine",
            font_size=40, color=NEON_BLUE, weight="BOLD",
        ).to_edge(UP, buff=0.35)

        n_label = MathTex(
            r"n = 100{,}000 \;\text{registros transaccionales}",
            font_size=24, color=WHITE,
        ).next_to(header, DOWN, buff=0.22)

        self.play(FadeIn(header,  shift=DOWN * 0.12), run_time=0.9)
        self.play(FadeIn(n_label, shift=DOWN * 0.10), run_time=0.6)

        # ── Grid of dots: 48 × 24 = 1 152 dots representing the 100k records ──
        rng  = np.random.default_rng(42)
        COLS, ROWS = 48, 24
        SX, SY = 0.148, 0.148
        ox = -(COLS * SX) / 2 + SX / 2
        oy = -(ROWS * SY) / 2 + SY / 2 - 0.45

        dots = VGroup(*[
            Dot(
                point=[ox + j * SX, oy + i * SY, 0],
                radius=0.040,
                color=NEON_BLUE,
            ).set_opacity(float(rng.uniform(0.35, 0.90)))
            for i in range(ROWS)
            for j in range(COLS)
        ])

        # Cascade-in: each dot drops from a random height
        self.play(
            LaggedStart(
                *[
                    FadeIn(d, shift=DOWN * float(rng.uniform(0.2, 2.0)))
                    for d in dots
                ],
                lag_ratio=0.003,
            ),
            run_time=3.5,
        )

        # Hot-flash: 60 random dots burst white → simulates live data activity
        hot = rng.choice(len(dots), 60, replace=False)
        self.play(
            LaggedStart(
                *[
                    Flash(
                        dots[int(k)],
                        color=WHITE,
                        flash_radius=0.09,
                        line_length=0.055,
                        num_lines=6,
                        line_stroke_width=1.0,
                    )
                    for k in hot
                ],
                lag_ratio=0.025,
            ),
            run_time=1.6,
        )
        self.wait(0.25)

        # Collapse all dots to centre (transition wipe)
        self.play(
            FadeOut(header,  shift=UP * 0.25),
            FadeOut(n_label, shift=UP * 0.25),
            dots.animate.scale(0.01).move_to(ORIGIN).set_opacity(0),
            run_time=1.1,
        )
        self.remove(dots)

    # ══════════════════════════════════════════════════════════════════════════
    # SCENE 2 · Kendall correlation matrix
    # ══════════════════════════════════════════════════════════════════════════
    def _correlation_matrix(self):
        title = Text(
            "Matriz de Correlación de Kendall",
            font_size=30, color=NEON_BLUE,
        ).to_edge(UP, buff=0.35)

        formula_tau = MathTex(
            r"\tau_b \;=\; \frac{n_c \;-\; n_d}"
            r"{\sqrt{(n_0 - n_1)(n_0 - n_2)}}",
            font_size=24, color=WHITE,
        ).to_corner(UR, buff=0.50).shift(DOWN * 0.28)

        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.7)
        self.play(Write(formula_tau), run_time=1.1)

        # ── Variable names (actual PeriSight dataset columns) ─────────────────
        VARS = [
            r"\text{quality\_grade}",
            r"\text{handling\_score}",
            r"\text{waste\_pct}",
            r"\text{profit\_margin}",
            r"\text{days\_expiry}",
            r"\text{spoilage\_risk}",
        ]
        N = 6

        # Simulated Kendall τ matrix (symmetric, realistic values)
        TAU = np.array([
            [ 1.00,  0.72, -0.48,  0.39,  0.31, -0.53],
            [ 0.72,  1.00, -0.52,  0.44,  0.36, -0.49],
            [-0.48, -0.52,  1.00, -0.65, -0.40,  0.61],
            [ 0.39,  0.44, -0.65,  1.00,  0.27,  0.35],
            [ 0.31,  0.36, -0.40,  0.27,  1.00, -0.22],
            [-0.53, -0.49,  0.61,  0.35, -0.22,  1.00],
        ])

        CS   = 0.80                          # cell side length (units)
        MOFF = RIGHT * 0.45 + DOWN * 0.12   # matrix centre offset

        def vcol(v: float) -> str:
            """Positive correlations → neon blue; negative → red."""
            return (
                interpolate_color(ManimColor(DARK_CELL), ManimColor(NEON_BLUE), float(v))
                if v >= 0
                else interpolate_color(ManimColor(DARK_CELL), ManimColor(RED_NEG), float(-v))
            )

        # Build cell dictionary
        cells: dict = {}
        mat_vg = VGroup()

        for i in range(N):
            for j in range(N):
                v = TAU[i, j]
                sq = Square(
                    side_length=CS,
                    fill_color=vcol(v),
                    fill_opacity=min(0.90, 0.45 + 0.55 * abs(v)),
                    stroke_color=NEON_BLUE,
                    stroke_width=0.35,
                )
                sq.move_to(
                    [(j - N / 2 + 0.5) * CS, -(i - N / 2 + 0.5) * CS, 0]
                )
                sq.shift(MOFF)

                val_txt = Text(f"{v:.2f}", font_size=10, color=WHITE)
                val_txt.move_to(sq.get_center())

                g = VGroup(sq, val_txt)
                cells[(i, j)] = g
                mat_vg.add(g)

        # Row labels (left side)
        row_lbls = VGroup(*[
            MathTex(VARS[i], font_size=13, color=NEON_BLUE)
            .next_to(cells[(i, 0)], LEFT, buff=0.10)
            for i in range(N)
        ])

        # Column labels (top, rotated 45°)
        col_lbls = VGroup(*[
            MathTex(VARS[j], font_size=13, color=NEON_BLUE)
            .next_to(cells[(0, j)], UP, buff=0.08)
            .rotate(PI / 4)
            for j in range(N)
        ])

        # Materialize matrix cell by cell
        self.play(
            LaggedStart(
                *[
                    FadeIn(cells[(i, j)], scale=0.6)
                    for i in range(N) for j in range(N)
                ],
                lag_ratio=0.014,
            ),
            run_time=2.1,
        )
        self.play(FadeIn(row_lbls), FadeIn(col_lbls), run_time=0.75)

        # ── Spotlight: quality_grade ↔ handling_score  (cells [0,1] and [1,0]) ──
        SPOT = [(0, 1), (1, 0)]

        for _ in range(2):   # double pulse
            self.play(
                *[
                    cells[k][0].animate
                    .set_stroke(NEON_YELLOW, width=2.5)
                    .set_fill(interpolate_color(ManimColor(DARK_CELL), ManimColor(NEON_YELLOW), 0.22))
                    for k in SPOT
                ],
                run_time=0.38,
            )
            self.play(
                *[
                    cells[k][0].animate
                    .set_stroke(NEON_BLUE, width=0.35)
                    .set_fill(vcol(0.72))
                    for k in SPOT
                ],
                run_time=0.38,
            )

        hbox = SurroundingRectangle(
            VGroup(*[cells[k] for k in SPOT]),
            color=NEON_YELLOW, buff=0.06,
            stroke_width=1.9, corner_radius=0.05,
        )
        callout = MathTex(
            r"\tau = 0.72\,,\quad p < 0.001",
            font_size=22, color=NEON_YELLOW,
        ).next_to(mat_vg, DOWN, buff=0.42)

        arrow = Arrow(
            callout.get_top(), hbox.get_bottom(),
            color=NEON_YELLOW,
            stroke_width=1.2,
            max_tip_length_to_length_ratio=0.11,
            buff=0.05,
        )

        self.play(Create(hbox), run_time=0.5)
        self.play(GrowArrow(arrow), Write(callout), run_time=0.9)
        self.wait(0.55)

        self._corr_scene = VGroup(
            title, formula_tau, mat_vg,
            row_lbls, col_lbls, hbox, arrow, callout,
        )

    # ══════════════════════════════════════════════════════════════════════════
    # SCENE 3 · t-Student bell curve + 95 % CI on profit margin
    # ══════════════════════════════════════════════════════════════════════════
    def _bell_curve(self):
        new_title = Text(
            "Distribución  t-Student  ·  IC del Margen de Beneficio",
            font_size=24, color=NEON_BLUE,
        ).to_edge(UP, buff=0.35)

        self.play(
            FadeOut(self._corr_scene, shift=LEFT * 0.4),
            run_time=1.1,
        )
        self.play(FadeIn(new_title, shift=DOWN * 0.12), run_time=0.7)

        # ── Axes ─────────────────────────────────────────────────────────────
        ax = Axes(
            x_range=[-4.2, 4.2, 1],
            y_range=[0.0,  0.44, 0.1],
            x_length=9.3,
            y_length=4.5,
            axis_config={
                "color":          NEON_BLUE,
                "stroke_width":   1.1,
                "include_tip":    True,
                "include_numbers": False,
            },
        ).shift(DOWN * 0.45)

        x_lbl = MathTex(r"t", font_size=28, color=WHITE).next_to(
            ax.x_axis.get_right(), UR, buff=0.08
        )
        y_lbl = MathTex(r"f(t;\,\nu)", font_size=22, color=WHITE).next_to(
            ax.y_axis.get_top(), UR, buff=0.08
        )

        # Standard-Normal PDF  (numerically identical to t with ν = 99 999)
        def phi(x: float) -> float:
            return float(np.exp(-0.5 * x**2) / np.sqrt(2.0 * np.pi))

        curve = ax.plot(
            phi, x_range=[-4.0, 4.0, 0.02],
            color=NEON_BLUE, stroke_width=2.8,
        )

        # Shaded areas
        area_95     = ax.get_area(curve, x_range=[-1.96,  1.96],
                                   color=[NEON_BLUE, "#001633"], opacity=0.42)
        area_tail_l = ax.get_area(curve, x_range=[-2.576, -1.96],
                                   color=["#002244", "#000D1A"], opacity=0.26)
        area_tail_r = ax.get_area(curve, x_range=[ 1.96,  2.576],
                                   color=["#000D1A", "#002244"], opacity=0.26)

        # Manual dashed vertical lines (safer than get_vertical_line across versions)
        def dvl(xv: float, col: str, w: float = 1.35) -> DashedLine:
            return DashedLine(
                ax.c2p(xv, 0.0),
                ax.c2p(xv, phi(xv)),
                color=col, stroke_width=w, dash_length=0.07,
            )

        v_mu  = dvl(0,      WHITE,     1.6)
        v_l96 = dvl(-1.96, NEON_CYAN, 1.3)
        v_r96 = dvl( 1.96, NEON_CYAN, 1.3)

        # Tick labels at critical values
        lbl_l96 = MathTex(r"-1.96", font_size=18, color=NEON_CYAN).next_to(
            ax.c2p(-1.96, 0), DOWN, buff=0.17)
        lbl_r96 = MathTex(r"+1.96", font_size=18, color=NEON_CYAN).next_to(
            ax.c2p( 1.96, 0), DOWN, buff=0.17)
        lbl_mu  = MathTex(r"\mu",   font_size=20, color=WHITE).next_to(
            ax.c2p(0, 0), DOWN, buff=0.17)
        pct_lbl = MathTex(r"95\%",  font_size=30, color=NEON_BLUE).move_to(
            ax.c2p(0, 0.20))

        # ── Formula panel (top-right) ─────────────────────────────────────────
        ci_box = RoundedRectangle(
            width=4.35, height=1.70,
            corner_radius=0.10,
            fill_color="#000D1A", fill_opacity=0.90,
            stroke_color=NEON_BLUE, stroke_width=0.85,
        ).to_corner(UR, buff=0.44).shift(DOWN * 1.05)

        ci_fml = MathTex(
            r"IC_{95\%} \;=\; \bar{x} \;\pm\; t_{\,\alpha/2,\;n-1}"
            r"\cdot \frac{s}{\sqrt{n}}",
            font_size=24, color=WHITE,
        ).move_to(ci_box.get_center()).shift(UP * 0.24)

        n_note = MathTex(
            r"n = 100{,}000 \;;\; \nu = n-1",
            font_size=18, color=NEON_BLUE,
        ).next_to(ci_fml, DOWN, buff=0.22)

        panel = VGroup(ci_box, ci_fml, n_note)

        # ── Bottom result ribbon ──────────────────────────────────────────────
        rib_bg = RoundedRectangle(
            width=9.3, height=0.60,
            corner_radius=0.08,
            fill_color="#001022", fill_opacity=0.90,
            stroke_color=NEON_BLUE, stroke_width=0.75,
        ).to_edge(DOWN, buff=0.22)

        rib_txt = MathTex(
            r"\tau_{Kendall}(\text{handling\_score},\;\text{quality\_grade})"
            r"\;=\; 0.72\;,\quad p < 0.001",
            font_size=17, color=NEON_BLUE,
        ).move_to(rib_bg.get_center())

        ribbon = VGroup(rib_bg, rib_txt)

        # ── Watermark ─────────────────────────────────────────────────────────
        wm = Text(
            "PeriSight  ·  Ciencia de Datos Aplicada a la Rentabilidad Perecedera",
            font_size=10, color=NEON_BLUE,
        ).set_opacity(0.40).to_corner(DR, buff=0.18)

        # ── Animation sequence ────────────────────────────────────────────────
        self.play(Create(ax), FadeIn(x_lbl), FadeIn(y_lbl),    run_time=1.1)
        self.play(Create(curve),                                 run_time=1.5)
        self.play(
            FadeIn(area_95),
            FadeIn(area_tail_l),
            FadeIn(area_tail_r),                                 run_time=0.9,
        )
        self.play(
            Create(v_mu), Create(v_l96), Create(v_r96),         run_time=0.8,
        )
        self.play(
            Write(lbl_l96), Write(lbl_r96), Write(lbl_mu),
            FadeIn(pct_lbl),                                     run_time=0.8,
        )
        self.play(FadeIn(panel, shift=LEFT * 0.08),              run_time=1.0)
        self.play(FadeIn(ribbon, shift=UP * 0.10),               run_time=0.8)
        self.play(FadeIn(wm),                                    run_time=0.6)

        # Final glow pulse on the bell curve
        self.play(curve.animate.set_stroke(width=5.5),           run_time=0.28)
        self.play(curve.animate.set_stroke(width=2.8),           run_time=0.45)

        self.wait(2.2)
