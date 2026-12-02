from manim import *
config.pixel_width=1080; config.pixel_height=1920; config.frame_width=9; config.frame_height=16; config.frame_rate=30
config.background_color="#0b1712"
COP="#c9733d"; PAPER="#f1ebdf"; MINT="#8fe3b8"; RED="#d9432f"
class ConversionMath(Scene):
    def construct(self):
        t=Text("100 visitors", font="Inter", weight=BOLD, color=PAPER).scale(1.1).to_edge(UP,buff=2.6)
        self.play(Write(t),run_time=.8)
        dots=VGroup(*[Dot(radius=.13,color=PAPER) for _ in range(100)]).arrange_in_grid(10,10,buff=.32).next_to(t,DOWN,buff=.8)
        self.play(LaggedStart(*[GrowFromCenter(d) for d in dots],lag_ratio=.01),run_time=1.4)
        buy=dots[:2]; self.play(*[d.animate.set_color(MINT).scale(1.6) for d in buy],dots[2:].animate.set_opacity(.25),run_time=.8)
        r=Text("2% buy", font="Inter", weight=BOLD, color=MINT).scale(1.3).next_to(dots,DOWN,buff=.8)
        self.play(FadeIn(r,shift=UP*.3)); self.wait(.4)
        ax=Axes(x_range=[0,4,1],y_range=[0,4,1],x_length=7,y_length=4,axis_config={"color":PAPER,"include_ticks":False}).next_to(dots,DOWN,buff=.6)
        g=ax.plot(lambda x: 2+0.5*np.sin(x*2)*np.exp(-x/3)+x*.35, color=COP, stroke_width=8)
        self.play(FadeOut(r),Create(ax),run_time=.6); self.play(Create(g),run_time=1.4)
        lab=Text("answer the top question → more of them buy", font="Inter", color=PAPER).scale(.5).next_to(ax,DOWN,buff=.4)
        note=Text("Fictional example", font="Inter", color="#9fb1a8").scale(.35).next_to(lab,DOWN,buff=.25)
        self.play(FadeIn(lab),FadeIn(note)); self.wait(1)
