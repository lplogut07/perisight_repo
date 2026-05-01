"""
Escena 03 — El 40% y el Carrito Vacio
Duracion: 13 segundos | 1920x1080 | 60fps
Sin dependencia de LaTeX: usa Text puro.
"""
from manim import *


ROJO   = "#CC1E1E"
AZUL   = "#00BFFF"
GRIS   = "#555555"
BLANCO = "#FFFFFF"
NEGRO  = "#000000"


def build_cart(color=AZUL, sw=3.0):
    """Icono minimalista de carrito de la compra con VMobject."""
    # ── Cuerpo trapezoidal ──────────────────────────────────────────
    cuerpo = VMobject(stroke_color=color, stroke_width=sw, fill_opacity=0)
    cuerpo.set_points_as_corners([
        LEFT * 1.4 + DOWN * 0.15,
        LEFT * 1.6 + DOWN * 1.0,
        RIGHT * 1.6 + DOWN * 1.0,
        RIGHT * 1.4 + DOWN * 0.15,
        LEFT * 1.4 + DOWN * 0.15,
    ])

    # ── Barra superior ──────────────────────────────────────────────
    barra = Line(
        LEFT * 2.0 + DOWN * 0.15,
        RIGHT * 2.0 + DOWN * 0.15,
        stroke_color=color, stroke_width=sw,
    )

    # ── Mango ───────────────────────────────────────────────────────
    mango = Line(
        LEFT * 2.0 + DOWN * 0.15,
        LEFT * 2.5 + UP * 0.7,
        stroke_color=color, stroke_width=sw,
    )

    # ── Ruedas ──────────────────────────────────────────────────────
    rueda_l = Circle(radius=0.22, stroke_color=color,
                     stroke_width=sw, fill_opacity=0)
    rueda_l.move_to(LEFT * 1.1 + DOWN * 1.3)

    rueda_r = Circle(radius=0.22, stroke_color=color,
                     stroke_width=sw, fill_opacity=0)
    rueda_r.move_to(RIGHT * 1.1 + DOWN * 1.3)

    return VGroup(cuerpo, barra, mango, rueda_l, rueda_r)


def build_items(n=6, color=AZUL):
    """Circulos que representan productos dentro del carrito."""
    group = VGroup()
    cols = 3
    for i in range(n):
        fila = i // cols
        col  = i % cols
        dot = Dot(radius=0.17, color=color, fill_opacity=1.0)
        dot.move_to(RIGHT * (col * 0.68 - 0.68) + DOWN * (0.38 + fila * 0.40))
        group.add(dot)
    return group


class Escena03Cuarenta(Scene):
    def construct(self):
        self.camera.background_color = NEGRO

        # ═══════════════════════════════════════════════════════════════
        # FASE 1 (0-3s): Contador 0% → 40%
        # ═══════════════════════════════════════════════════════════════
        label = Text("0%", font="Arial", font_size=150,
                     color=ROJO, weight=BOLD).move_to(ORIGIN)
        self.play(Write(label), run_time=0.35, rate_func=smooth)

        pasos = [
            ("5%",  0.13), ("10%", 0.12), ("15%", 0.11),
            ("20%", 0.10), ("25%", 0.10), ("30%", 0.10),
            ("35%", 0.09), ("38%", 0.07), ("40%", 0.07),
        ]
        for txt, dur in pasos:
            nuevo = Text(txt, font="Arial", font_size=150,
                         color=ROJO, weight=BOLD).move_to(ORIGIN)
            self.play(Transform(label, nuevo), run_time=dur,
                      rate_func=smooth)

        self.wait(0.35)  # t ≈ 3s

        # ═══════════════════════════════════════════════════════════════
        # FASE 2 (3-5s): 40% → esquina sup-derecha + texto central
        # ═══════════════════════════════════════════════════════════════
        esquina = Text("40%", font="Arial", font_size=68,
                       color=ROJO, weight=BOLD)
        esquina.to_corner(UR, buff=0.3)

        linea1 = Text("de los alimentos producidos",
                      font="Arial", font_size=34, color=BLANCO)
        linea2 = Text("no llega al consumidor final.",
                      font="Arial", font_size=34, color=BLANCO)
        linea1.move_to(UP * 0.35)
        linea2.next_to(linea1, DOWN, buff=0.35)

        self.play(Transform(label, esquina), run_time=0.7, rate_func=smooth)
        self.play(FadeIn(linea1), run_time=0.4)
        self.wait(0.35)
        self.play(FadeIn(linea2), run_time=0.4)
        self.wait(0.35)  # t ≈ 5s

        # ═══════════════════════════════════════════════════════════════
        # FASE 3 (5-9s): Carrito lleno → vaciado → gris
        # ═══════════════════════════════════════════════════════════════
        cart = build_cart(color=AZUL, sw=3.0)
        cart.scale(0.85)
        cart.move_to(DOWN * 1.85)

        items = build_items(n=6, color=AZUL)
        items.scale(0.85)
        items.move_to(cart.get_center() + DOWN * 0.18)

        self.play(Create(cart), run_time=0.7)
        self.play(FadeIn(items), run_time=0.5)
        self.wait(0.2)

        # Productos desaparecen uno a uno (2 segundos para los 6)
        dt = 2.0 / len(items)
        for dot in items:
            self.play(FadeOut(dot), run_time=dt, rate_func=smooth)

        # Carrito se vuelve gris
        cart_gris = build_cart(color=GRIS, sw=3.0)
        cart_gris.scale(0.85)
        cart_gris.move_to(DOWN * 1.85)
        self.play(Transform(cart, cart_gris), run_time=0.45)
        self.wait(0.3)  # t ≈ 9s

        # ═══════════════════════════════════════════════════════════════
        # FASE 4 (9-13s): FadeOut total + negro de transicion
        # ═══════════════════════════════════════════════════════════════
        todo = VGroup(label, linea1, linea2, cart)
        self.play(FadeOut(todo), run_time=1.5, rate_func=smooth)
        self.wait(2.5)


# Render:
#   manim -qh --fps 60 escena_03.py Escena03Cuarenta
