"""Trusted Manim scene for Code2Video's local drawing instructions."""
from pathlib import Path
import json
import math, textwrap
from manim import (Scene, Text, Circle, Dot, Rectangle, Triangle, Line, VGroup,
                   RoundedRectangle, Create, GrowFromCenter, FadeIn, UP, RIGHT, config)

movie=json.loads(Path(__file__).with_name("timeline.json").read_text(encoding="utf8"))
w,h=movie["size"]
config.pixel_width=w
config.pixel_height=h
config.frame_width=8*w/min(w,h)
config.frame_height=8*h/min(w,h)
config.frame_rate=30


def lesson(mode,color):
    if mode==0:
        return VGroup(Circle(radius=1.4,color=color),Circle(radius=1.03,color=color,stroke_opacity=.5),
                      Dot(radius=.5,color=color),Dot([1.4,0,0],radius=.14,color="#fff7dc"))
    if mode==1:
        graph=VGroup()
        for i in range(4):
            x=i*.9-1.35
            y=(i%2)*.72-.36
            graph.add(Dot([x,y,0],radius=.18,color=color))
            if i:
                graph.add(Line([x-.9,-y,0],[x,y,0],color=color))
        return graph
    if mode==2:
        return VGroup(*(Rectangle(width=.41,height=v,color=color,fill_opacity=.35+.1*i)
                        .move_to([i*.63-1.26,v/2-1.35,0]) for i,v in enumerate([.62,1.2,1.79,1.34,2.72])))
    if mode==3:
        return VGroup(*(Circle(radius=.36*i,color=color,stroke_opacity=1.1-.15*i) for i in range(1,5)))
    if mode==4:
        return VGroup(*(Triangle(color=color).scale(1.32-.25*i).rotate(i*.23) for i in range(4)))
    if mode==5:
        return VGroup(*(RoundedRectangle(width=.78,height=.78,corner_radius=.1,color=color,
                     fill_opacity=(i+1)*.08) for i in range(9))).arrange_in_grid(rows=3,cols=3,buff=.14)
    return VGroup(*(Line([i*.125-1.5,-.12,0],[i*.125-1.5,.36+math.sin(i*.46),0],
                         color=color,stroke_width=6) for i in range(25)))


class Rainy(Scene):
    def construct(self):
        self.camera.background_color="#0c1326"
        wide=w/h>1.2
        for i,s in enumerate(movie["scenes"]):
            visual={"coffee":0,"orbit":0,"chart":2,"phone":5,"route":1,"flow":1,
                    "waves":6,"product":4,"action":3,"particles":5}
            mode,entrance=s.get("instruction",(visual.get(s.get("effect"),0),i%3))
            color=s["accent"]
            art=lesson(mode,color).move_to(RIGHT*(config.frame_width*.24)+UP*.28 if wide else UP*1.32)
            title=Text(textwrap.fill(s["title"] or s["subtitle"],width=18),font_size=52,color="#f4f7ff",font="Noto Sans")
            if title.height>config.frame_height*.31:title.scale_to_fit_height(config.frame_height*.31)
            if title.width>config.frame_width*(.43 if wide else .87):
                title.scale_to_fit_width(config.frame_width*(.43 if wide else .87))
            title.move_to(-RIGHT*(config.frame_width*.23)+UP*.28 if wide else -UP*1.27)
            count=Text(f"{i+1:02d}   /   {len(movie['scenes']):02d}",font_size=20,color=color,font="Noto Sans")
            count.move_to(UP*(config.frame_height*.424)-RIGHT*(config.frame_width*.37))
            rule=Line([-config.frame_width*.43,-config.frame_height*.475,0],
                      [config.frame_width*.43,-config.frame_height*.475,0],stroke_width=2,color=color)
            self.add(count,title,rule)
            if movie.get("captions",True):
                sub=Text(textwrap.fill(s["subtitle"],width=62 if wide else 34),font_size=28,color="#d5e3f8",font="Noto Sans")
                if sub.height>config.frame_height*.17:sub.scale_to_fit_height(config.frame_height*.17)
                if sub.width>config.frame_width*.88:
                    sub.scale_to_fit_width(config.frame_width*.88)
                self.add(sub.move_to(-UP*(config.frame_height*.37)))
            seconds=s["frames"]/30
            intro=min(.8,seconds*.48)
            self.play((GrowFromCenter,Create,FadeIn)[entrance](art),run_time=intro)
            self.wait(seconds-intro)
            self.clear()
