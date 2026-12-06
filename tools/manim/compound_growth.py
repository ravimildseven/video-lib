# Example: vertical 1080x1920 Manim CE scene. Text only, so no LaTeX needed (axis numbers use Text).
# manim -qh compound_growth.py CompoundGrowth
from manim import *

config.pixel_width, config.pixel_height = 1080, 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#F4EFE4"
INK, ACC, SOFT = "#1E2430", "#D9542B", "#8A8F99"


class CompoundGrowth(Scene):
    def construct(self):
        title = Text("₹1,000 at 12% a year", font_size=54, color=INK, weight=BOLD).to_edge(UP, buff=1.2)
        self.play(Write(title), run_time=1.2)

        ax = Axes(x_range=[0, 30, 5], y_range=[0, 32000, 8000], x_length=7.4, y_length=7,
                  axis_config={"color": INK, "stroke_width": 3, "include_tip": False, "label_constructor": Text},
                  x_axis_config={"numbers_to_include": [0, 10, 20, 30], "font_size": 30},
                  ).shift(DOWN * 0.6)
        for n in ax.x_axis.numbers:
            n.set_color(INK)
        xl = Text("years", font_size=30, color=SOFT).next_to(ax.x_axis, DOWN, buff=0.5)
        self.play(Create(ax), FadeIn(xl), run_time=1.2)

        t = ValueTracker(0)
        curve = always_redraw(lambda: ax.plot(lambda x: 1000 * 1.12 ** x, x_range=[0, max(t.get_value(), 0.01)],
                                              color=ACC, stroke_width=7))
        dot = always_redraw(lambda: Dot(ax.c2p(t.get_value(), 1000 * 1.12 ** t.get_value()), color=ACC, radius=0.12))
        amount = always_redraw(lambda: Text(f"₹{1000 * 1.12 ** t.get_value():,.0f}", font_size=72, color=ACC,
                                            weight=BOLD).next_to(title, DOWN, buff=0.7))
        self.add(curve, dot, amount)
        self.play(t.animate.set_value(30), run_time=4, rate_func=rate_functions.ease_in_out_sine)

        note = Text("30x — without adding a rupee", font_size=40, color=INK).next_to(ax, DOWN, buff=1.3)
        self.play(FadeIn(note, shift=UP * 0.4), Indicate(amount, color=INK), run_time=1.2)
        self.wait(0.8)
