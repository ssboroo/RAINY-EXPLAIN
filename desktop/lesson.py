"""Trusted Manim scene for Code2Video's local drawing instructions."""
from pathlib import Path
import json
import math, textwrap
from manim import (Scene, Text, Circle, Dot, Rectangle, Triangle, Line, VGroup,
                   RoundedRectangle, Create, GrowFromCenter, FadeIn, UP, RIGHT, DOWN, LEFT, config)

try:
    from manim import ThreeDScene, ThreeDAxes, Sphere, Cube, DEGREES
except Exception:
    ThreeDScene = Scene
    ThreeDAxes = Sphere = Cube = None
    DEGREES = 1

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
        tri=Triangle(color=color).scale(1.5)
        base=Text("a",font_size=28,color=color,font="Noto Sans").next_to(tri,DOWN)
        height=Line(tri.get_top(),[(tri.get_left()[0]+tri.get_right()[0])/2,tri.get_bottom()[1],0],color="#f4f7ff")
        label=Text("h",font_size=28,color="#f4f7ff",font="Noto Sans").next_to(height,RIGHT)
        formula=Text("S = a·h / 2",font_size=32,color="#f4f7ff",font="Noto Sans").next_to(tri,UP)
        return VGroup(tri,base,height,label,formula)
    if mode==5:
        nodes=VGroup(*(RoundedRectangle(width=1.5,height=.62,corner_radius=.1,color=color,
                     fill_opacity=.18) for _ in range(3))).arrange(RIGHT,buff=.45)
        arrows=VGroup(*(Line(nodes[i].get_right(),nodes[i+1].get_left(),color=color) for i in range(2)))
        return VGroup(nodes,arrows)
    if mode==7:
        axes=VGroup(Line([-2.2,0,0],[2.2,0,0],color="#d5e3f8"),Line([0,-1.6,0],[0,1.6,0],color="#d5e3f8"))
        curve=VGroup(*(Line([x, .35*x, 0],[x+.2,.35*(x+.2),0],color=color,stroke_width=6) for x in [i*.2-2 for i in range(20)]))
        return VGroup(axes,curve)
    return VGroup(*(Line([i*.125-1.5,-.12,0],[i*.125-1.5,.36+math.sin(i*.46),0],
                         color=color,stroke_width=6) for i in range(25)))


def topic_mode(scene):
    blob=(scene.get("title","")+" "+scene.get("subtitle","")).casefold()
    recipe=scene.get("recipe","")
    if recipe in ("3d-orbit","3d-showcase","bars-3d","glow-atom") or scene.get("layout")=="diagram":
        return 8
    if any(word in blob for word in ("гурвалжин","талбай","өндөр","суурь")):
        return 4
    if any(word in blob for word in ("функц","график","шугам","налуу")):
        return 7
    if scene.get("layout") in ("process","timeline") or recipe in ("motion-timeline","three-step"):
        return 5
    if scene.get("effect")=="chart" or recipe in ("liquid-fill","bento-grid"):
        return 2
    visual={"coffee":0,"orbit":0,"chart":2,"phone":5,"route":1,"flow":1,
            "waves":6,"product":4,"action":3,"particles":5}
    return visual.get(scene.get("effect"),0)


class Rainy(ThreeDScene if ThreeDAxes else Scene):
    def construct(self):
        self.camera.background_color="#0c1326"
        wide=w/h>1.2
        for i,s in enumerate(movie["scenes"]):
            recipe=s.get("recipe","")
            mode,entrance=s.get("instruction",(topic_mode(s),i%3))
            color=s["accent"]
            if recipe in ("kinetic-type","editorial-story","editorial-split","hook-core-payoff"):
                self.camera.background_color="#f3ead7" if recipe!="editorial-split" else "#10243f"
            elif recipe in ("liquid-fill",):
                self.camera.background_color="#06262c"
            elif recipe in ("bars-3d","3d-orbit","3d-showcase","3d-card-stack"):
                self.camera.background_color="#050814"
            else:
                self.camera.background_color="#0c1326"
            title_color="#1b2433" if recipe in ("kinetic-type","editorial-story","hook-core-payoff") else "#f4f7ff"
            if mode==8 and ThreeDAxes:
                axes=ThreeDAxes()
                solid=Sphere(radius=1.05,color=color) if recipe!="bars-3d" else Cube(side_length=1.4,fill_opacity=.7,fill_color=color)
                title=Text(textwrap.fill(s["title"] or s["subtitle"],width=22),font_size=40,color=title_color,font="Noto Sans")
                title.to_edge(UP)
                self.add(title)
                self.set_camera_orientation(phi=65*DEGREES,theta=-40*DEGREES)
                self.add(axes,solid)
                self.begin_ambient_camera_rotation(rate=.25)
                seconds=s["frames"]/30
                self.wait(seconds)
                self.stop_ambient_camera_rotation()
                self.clear()
                continue
            art=lesson(mode if mode!=8 else 0,color)
            stacked=recipe in ("bars-3d","liquid-fill","bento-grid","kinetic-type","motion-timeline","3d-orbit","editorial-split")
            if stacked:
                art.move_to(DOWN*.15)
            else:
                art.move_to(RIGHT*(config.frame_width*.24)+UP*.28 if wide else UP*1.32)
            title=Text(textwrap.fill(s["title"] or s["subtitle"],width=22 if stacked else 18),font_size=52,color=title_color,font="Noto Sans")
            if title.height>config.frame_height*.31:title.scale_to_fit_height(config.frame_height*.31)
            if title.width>config.frame_width*(.86 if stacked else (.43 if wide else .87)):
                title.scale_to_fit_width(config.frame_width*(.86 if stacked else (.43 if wide else .87)))
            title.move_to(UP*(config.frame_height*.32) if stacked else (-RIGHT*(config.frame_width*.23)+UP*.28 if wide else -UP*1.27))
            count=Text(f"{i+1:02d}   /   {len(movie['scenes']):02d}",font_size=20,color=color,font="Noto Sans")
            count.move_to(UP*(config.frame_height*.424)-RIGHT*(config.frame_width*.37))
            rule=Line([-config.frame_width*.43,-config.frame_height*.475,0],
                      [config.frame_width*.43,-config.frame_height*.475,0],stroke_width=2,color=color)
            self.add(count,title,rule)
            if movie.get("captions",True):
                sub=Text(textwrap.fill(s["subtitle"],width=62 if wide else 34),font_size=28,color="#d5e3f8" if title_color!="#1b2433" else "#3d4a63",font="Noto Sans")
                if sub.height>config.frame_height*.17:sub.scale_to_fit_height(config.frame_height*.17)
                if sub.width>config.frame_width*.88:
                    sub.scale_to_fit_width(config.frame_width*.88)
                self.add(sub.move_to(-UP*(config.frame_height*.37)))
            seconds=s["frames"]/30
            intro=min(.8,seconds*.48)
            self.play((GrowFromCenter,Create,FadeIn)[entrance](art),run_time=intro)
            self.wait(seconds-intro)
            self.clear()
