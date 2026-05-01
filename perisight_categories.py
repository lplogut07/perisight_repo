# ╔══════════════════════════════════════════════════════════════════════════╗
# ║  PeriSight – Category Deterioration Radial Chart                         ║
# ║  Render (1080p): manim -qh perisight_categories.py PeriSightCategories   ║
# ╚══════════════════════════════════════════════════════════════════════════╝
from manim import *
import numpy as np

NEON_BLUE  = "#00D4FF"
CORP_GREY  = "#7A8A99"

CATEGORIES = [
    ("Ready to Eat", 22.1, "#FF2244"),
    ("Meat",         18.4, "#FF5533"),
    ("Seafood",      16.2, "#FF7733"),
    ("Produce",      14.5, "#FF9944"),
    ("Dairy",        12.3, "#FFBB55"),
    ("Deli",         11.1, "#FFCC66"),
    ("Bakery",        9.0, "#FFDD88"),
    ("Floral",        8.2, "#88DDFF"),
    ("Beverages",     5.1, "#44CCFF"),
    ("Frozen",        3.4, "#00AAEE"),
]
MAX_RATE = CATEGORIES[0][1]  # 22.1


class PeriSightCategories(Scene):
    def construct(self):
        self.camera.background_color = "#000000"

        title = Text(
            "Tasa de Deterioro por Categoría de Producto",
            font_size=30, color=NEON_BLUE, weight="BOLD",
        ).to_edge(UP, buff=0.38)
        subtitle = Text(
            "10 familias de producto  ·  índice de merma (%)",
            font_size=16, color=CORP_GREY,
        ).next_to(title, DOWN, buff=0.14)

        self.play(FadeIn(title, shift=DOWN * 0.12), run_time=0.7)
        self.play(FadeIn(subtitle), run_time=0.5)

        CENTER  = np.array([0.0, -0.30, 0.0])
        R_INNER = 0.70
        R_MAX   = 2.50
        N       = len(CATEGORIES)
        BAR_ANG = (2 * PI / N) * 0.76

        # Clockwise from right (angle=0)
        angles = [-2 * PI * k / N for k in range(N)]

        progress = ValueTracker(0.0)

        def make_sector(idx, rate, col):
            angle = angles[idx]

            def _draw():
                p     = progress.get_value()
                phase = idx / N * 0.35
                lp    = float(np.clip((p - phase) / (1.0 - 0.35), 0.0, 1.0))
                r_out = R_INNER + (R_MAX - R_INNER) * (rate / MAX_RATE) * lp
                r_out = max(R_INNER + 0.002, r_out)
                s = AnnularSector(
                    inner_radius=R_INNER,
                    outer_radius=r_out,
                    angle=BAR_ANG,
                    start_angle=angle - BAR_ANG / 2,
                    fill_color=col,
                    fill_opacity=0.86,
                    stroke_width=0.0,
                )
                s.shift(CENTER)
                return s

            return always_redraw(_draw)

        sectors = [
            make_sector(k, rate, col)
            for k, (_, rate, col) in enumerate(CATEGORIES)
        ]

        inner_ring = Circle(
            radius=R_INNER, color=CORP_GREY,
            stroke_width=0.9, fill_opacity=0,
        ).shift(CENTER)

        logo_outer = Circle(radius=0.25, color=NEON_BLUE,
                            stroke_width=1.3, fill_opacity=0).shift(CENTER)
        logo_dot   = Dot(radius=0.09, color=NEON_BLUE).shift(CENTER)
        logo_word  = Text("PeriSight", font_size=11, color=NEON_BLUE, weight="BOLD")
        logo_word.next_to(CENTER + DOWN * 0.32, DOWN, buff=0.04)

        for s in sectors:
            self.add(s)
        self.add(inner_ring, logo_outer, logo_dot, logo_word)

        # ── Grow all bars with phase-staggered progress ───────────────────────
        self.play(progress.animate.set_value(1.0), run_time=4.2, rate_func=smooth)

        # ── Labels outside each bar ───────────────────────────────────────────
        lbl_vg = VGroup()
        for k, (cat, rate, col) in enumerate(CATEGORIES):
            r_lbl = R_MAX + 0.50
            pos   = CENTER + np.array([
                r_lbl * np.cos(angles[k]),
                r_lbl * np.sin(angles[k]),
                0.0,
            ])
            g = VGroup(
                Text(cat,          font_size=10, color=col),
                Text(f"{rate} %",  font_size=9,  color=col),
            ).arrange(DOWN, buff=0.03).move_to(pos)
            lbl_vg.add(g)

        self.play(FadeIn(lbl_vg), run_time=0.85)

        # ── Callout for Ready to Eat (lower-right corner area) ────────────────
        call_bg = RoundedRectangle(
            width=3.60, height=0.62, corner_radius=0.09,
            fill_color="#1A0008", fill_opacity=0.95,
            stroke_color="#FF2244", stroke_width=1.6,
        ).to_corner(DR, buff=0.45)

        call_txt = Text(
            "RIESGO MAX  ·  Ready to Eat  22.1 %",
            font_size=12, color="#FF2244",
        ).move_to(call_bg.get_center())

        # Arrow from callout up toward RTE bar
        rte_bar_tip = CENTER + np.array([
            R_MAX * 0.82 * np.cos(angles[0]),
            R_MAX * 0.82 * np.sin(angles[0]),
            0.0,
        ])
        arrow = Arrow(
            call_bg.get_top(),
            rte_bar_tip,
            color="#FF2244",
            stroke_width=1.0,
            max_tip_length_to_length_ratio=0.08,
            buff=0.05,
        )

        self.play(FadeIn(call_bg), Write(call_txt), GrowArrow(arrow), run_time=0.90)

        # Rhythmic pulse on Ready to Eat
        for _ in range(2):
            self.play(progress.animate.set_value(1.07), run_time=0.22)
            self.play(progress.animate.set_value(1.00), run_time=0.30)

        self.wait(2.5)
