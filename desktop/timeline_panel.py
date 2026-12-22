"""Offline multi-track timeline, CapCut-style layout for Tkinter studio."""
import tkinter as tk
from timeline_model import build_timeline, track_rows

BG = "#10131b"
LEFT = "#1b2332"
LINE = "#303c51"
TEXT = "#e9f0fb"
COLORS = ("#207b8a", "#7052ac", "#328f76", "#a56b35")
HEIGHT = 39
HEADER = 31


class TimelinePanel(tk.Frame):
    def __init__(self, parent, scene_select, **kw):
        super().__init__(parent, bg=BG, **kw)
        self.scene_select = scene_select
        self.zoom = tk.DoubleVar(value=60)
        self.cursor = 0
        self.clips = []
        self.music = ""
        self.titlebar = tk.Frame(self, bg=LEFT)
        self.titlebar.pack(fill="x")
        tk.Label(self.titlebar, text="ТАЙМЛАЙН   /   Дүрс • Текст • Яриа • Хөгжим",
                 fg=TEXT, bg=LEFT, font=("Segoe UI", 9, "bold")).pack(side="left", padx=10, pady=7)
        tk.Button(self.titlebar, text="+", command=lambda: self.change_zoom(1.25), width=3,
                  bg=LEFT, fg=TEXT, relief="flat").pack(side="right")
        tk.Button(self.titlebar, text="−", command=lambda: self.change_zoom(.8), width=3,
                  bg=LEFT, fg=TEXT, relief="flat").pack(side="right")
        self.zoomlabel = tk.Label(self.titlebar, text="60 px/сек", fg=TEXT, bg=LEFT)
        self.zoomlabel.pack(side="right", padx=10)
        self.canvas = tk.Canvas(self, height=HEADER+HEIGHT*4+8, bg=BG,
                                highlightthickness=0, xscrollincrement=20)
        self.canvas.pack(fill="both", expand=True)
        self.scrollbar = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.scrollbar.pack(fill="x")
        self.canvas.configure(xscrollcommand=self.scrollbar.set)
        self.canvas.bind("<Button-1>", self.click)
        self.canvas.bind("<MouseWheel>", self.wheel)
        self.canvas.bind("<Configure>", lambda _event: self.redraw())

    def change_zoom(self, factor):
        self.zoom.set(max(16, min(180, self.zoom.get()*factor)))
        self.zoomlabel.configure(text=f"{int(self.zoom.get())} px/сек")
        self.redraw()

    def wheel(self, event):
        self.canvas.xview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def update(self, lines, pictures, records, music, current):
        if not lines:
            self.clips = []
        else:
            self.clips = build_timeline(lines, pictures, records)
        self.music = music
        self.cursor = current
        self.redraw()

    def click(self, event):
        if not self.clips:
            return
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)
        if x < 120 or y < HEADER:
            return
        second = (x-120)/self.zoom.get()
        for clip in self.clips:
            if clip.start <= second < clip.end:
                self.scene_select(clip.scene)
                return

    def redraw(self):
        canvas = self.canvas
        canvas.delete("all")
        z = self.zoom.get()
        duration = self.clips[-1].end if self.clips else 8
        width = max(self.winfo_width(), 120+(duration+2)*z)
        canvas.configure(scrollregion=(0, 0, width, HEADER+HEIGHT*4+8))
        canvas.create_rectangle(0, 0, width, HEADER, fill="#18202c", outline="")
        for second in range(0, int(duration)+3, 2):
            x = 120+second*z
            canvas.create_line(x, HEADER-9, x, HEADER, fill="#66768f")
            canvas.create_text(x+3, 9, text=f"00:{second:02d}", fill="#9facbf", anchor="nw",
                               font=("Segoe UI", 8))
        for row,(name,segments) in enumerate(track_rows(self.clips, self.music)):
            y=HEADER+row*HEIGHT
            canvas.create_rectangle(0, y, width, y+HEIGHT, fill=BG if row%2 else "#141925", outline=LINE)
            canvas.create_rectangle(0, y, 120, y+HEIGHT, fill=LEFT, outline=LINE)
            canvas.create_text(10,y+HEIGHT/2,text=name,fill=TEXT,anchor="w",font=("Segoe UI", 10))
            for idx,(start,end,title) in enumerate(segments):
                x=120+start*z
                right=120+end*z
                selected = idx==self.cursor and row != 3
                canvas.create_rectangle(x+2,y+4,right-2,y+HEIGHT-4,
                                        fill=COLORS[row], outline="#f3fcff" if selected else "#476074",
                                        width=2 if selected else 1)
                canvas.create_text(x+10,y+HEIGHT/2,text=title[:max(5,int((right-x)/8))],
                                   fill="#ffffff", anchor="w",font=("Segoe UI", 9))
        if self.clips:
            x=120+self.clips[min(self.cursor,len(self.clips)-1)].start*z
            canvas.create_line(x,0,x,HEADER+4*HEIGHT,fill="#f2d17f",width=2)
