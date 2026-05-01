"""
Escena 13 — Logo Final y Creditos (CIERRE)
Duracion: 10 segundos | 1920x1080 | 60fps
"""
from manim import *


AZUL_CORP = "#003087"
AZUL_NEON = "#00BFFF"
GRIS_MED  = "#555555"
GRIS_CLAR = "#999999"
BLANCO    = "#FFFFFF"


class Escena13LogoFinal(Scene):
    def construct(self):
        self.camera.background_color = BLANCO

        # ═══════════════════════════════════════════════════════════════
        # FASE 1 (0-3s): "PeriSight" aparece letra por letra + linea neon
        # ═══════════════════════════════════════════════════════════════
        logo = Text(
            "PeriSight",
            font="Arial",
            font_size=86,
            color=AZUL_CORP,
            weight=BOLD,
        ).move_to(UP * 1.0)

        self.play(Write(logo), run_time=2.2, rate_func=smooth)

        # Linea azul neon debajo del logo — se dibuja de izquierda a derecha
        linea_neon = Line(
            start=logo.get_left() + DOWN * 0.15,
            end=logo.get_right() + DOWN * 0.15,
            stroke_color=AZUL_NEON,
            stroke_width=4,
        )
        self.play(Create(linea_neon), run_time=0.8, rate_func=smooth)

        # ═══════════════════════════════════════════════════════════════
        # FASE 2 (3-5s): Tagline con FadeIn
        # ═══════════════════════════════════════════════════════════════
        self.wait(0.6)

        tagline = Text(
            "Ciencia de datos aplicada a la rentabilidad perecedera.",
            font="Arial",
            font_size=20,
            color=GRIS_MED,
        ).next_to(linea_neon, DOWN, buff=0.45)

        self.play(FadeIn(tagline), run_time=0.9, rate_func=smooth)
        self.wait(0.5)

        # ═══════════════════════════════════════════════════════════════
        # FASE 3 (5-8s): Separador + datos academicos + autores
        # ═══════════════════════════════════════════════════════════════
        sep = Line(
            start=LEFT * 3.5,
            end=RIGHT * 3.5,
            stroke_color=GRIS_CLAR,
            stroke_width=1.0,
        ).next_to(tagline, DOWN, buff=0.55)

        info_upv = Text(
            "Universidad Politecnica de Valencia  |  Proyecto I 2024-2025",
            font="Arial",
            font_size=13,
            color=GRIS_CLAR,
        ).next_to(sep, DOWN, buff=0.3)

        autores = Text(
            "Junhao Yang  |  Dyliana Dimchovska  |  Luis Pablo Lopez  |  Victor Lopez",
            font="Arial",
            font_size=13,
            color=GRIS_CLAR,
        ).next_to(info_upv, DOWN, buff=0.2)

        self.play(
            Create(sep),
            run_time=0.6,
        )
        self.play(
            FadeIn(info_upv),
            run_time=0.7,
            rate_func=smooth,
        )
        self.play(
            FadeIn(autores),
            run_time=0.7,
            rate_func=smooth,
        )
        self.wait(0.5)

        # ═══════════════════════════════════════════════════════════════
        # FASE 4 (8-10s): Hold estatico — sin animacion
        # ═══════════════════════════════════════════════════════════════
        self.wait(2.0)


# ── Render:
#   manim -qh --fps 60 escena_13.py Escena13LogoFinal
