"""
Escena 01 — El Contador del Billon
Duracion: 8 segundos | 1920x1080 | 60fps
Sin dependencia de LaTeX: usa Text puro.
"""
from manim import *


ROJO   = "#CC1E1E"
BLANCO = "#FFFFFF"
NEGRO  = "#000000"


class Escena01ContadorBillon(Scene):
    def construct(self):
        self.camera.background_color = NEGRO

        # ── (0-0.5s) Negro absoluto ───────────────────────────────────────
        self.wait(0.5)

        # ── (0.5-6s) Contador de $0 a $1.000.000.000.000 ─────────────────
        label = Text("$0", font="Arial", font_size=96, color=BLANCO, weight=BOLD)
        label.move_to(ORIGIN)
        self.play(FadeIn(label), run_time=0.2)

        milestones = [
            ("$1.000",                 0.08),
            ("$1.000.000",             0.08),
            ("$1.000.000.000",         0.08),
            ("$10.000.000.000",        0.08),
            ("$100.000.000.000",       0.10),
            ("$300.000.000.000",       0.10),
            ("$500.000.000.000",       0.12),
            ("$700.000.000.000",       0.12),
            ("$900.000.000.000",       0.10),
            ("$950.000.000.000",       0.08),
            ("$990.000.000.000",       0.08),
            ("$1.000.000.000.000",     0.40),
        ]

        for texto, dur in milestones:
            nuevo = Text(texto, font="Arial", font_size=96,
                         color=BLANCO, weight=BOLD).move_to(ORIGIN)
            self.play(Transform(label, nuevo), run_time=dur,
                      rate_func=rush_into)

        # Temblor sutil cuando ya esta en el billon
        for _ in range(3):
            self.play(
                label.animate.shift(RIGHT * 0.06),
                run_time=0.04, rate_func=there_and_back
            )
            self.play(
                label.animate.shift(LEFT * 0.06),
                run_time=0.04, rate_func=there_and_back
            )

        # Asegurar posicion centrada tras el temblor
        self.play(label.animate.move_to(ORIGIN), run_time=0.1)
        self.wait(0.15)  # t ≈ 6s

        # ── (6-7s) Blanco → Rojo ─────────────────────────────────────────
        label_rojo = Text(
            "$1.000.000.000.000",
            font="Arial", font_size=96,
            color=ROJO, weight=BOLD
        ).move_to(ORIGIN)
        self.play(Transform(label, label_rojo), run_time=1.0,
                  rate_func=smooth)

        # ── (7-8s) Subtitulo en fade-in ───────────────────────────────────
        subtitle = Text(
            "perdidos cada año por desperdicio alimentario",
            font="Arial", font_size=26, color=BLANCO,
        ).next_to(label, DOWN, buff=0.5)

        self.play(FadeIn(subtitle), run_time=0.5)
        self.wait(0.5)


# Render:
#   manim -qh --fps 60 escena_01.py Escena01ContadorBillon
