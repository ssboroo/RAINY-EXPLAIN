"""RAINY EXPLAIN for Windows x64."""
import json, os, sys, subprocess, tempfile, threading, queue, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as msg
from PIL import ImageTk, Image
SAMPLE=['Шинэхэн кофе таны өглөөг эхлүүлнэ.', 'Утасныхаа апп дээр дуртай амтаа сонгоно.', 'Эхний захиалгад 20% хөнгөлөлттэй.', 'Бид таны гэрт хүргэнэ.', 'Яг одоо захиалаарай.']
from concurrent.futures import ThreadPoolExecutor
from design_ui import open_design
from themes import THEMES,recommendations,validate
from director import direct,settings
import world_plan,creative,captions,vector_art,voice_clone
from themes import scene_looks
from footage import preview_frames,PRESETS,is_video,poster,resolve_media
from languages import ONLINE,OFFLINE,LANGUAGES
from engine import VOICE_IDS,DEFAULT_VOICE,VOICES,STYLES,render,audio,compose,FORMATS,check_lines,encoder,video_targets

if sys.platform=='win32':
    import ctypes,winsound
    ctypes.windll.user32.SetProcessDPIAware()
    class Quiet(subprocess.Popen):
        def __init__(self,*args,**kwargs):
            kwargs['creationflags']=subprocess.CREATE_NO_WINDOW
            super().__init__(*args,**kwargs)
    subprocess.Popen=Quiet

INK='#e7f1ff'
MUTED='#a5b8d4'
BG='#0b0f18'
PANEL='#161d2a'
ACCENT='#70f3d1'
FADES={'Шууд':0,'0.2 сек':6,'0.4 сек':12,'0.8 сек':24}

def storyboard(idea,script):
    """Preserve narration order, splitting at sentence and word boundaries."""
    import re
    title=' '.join(idea.split())
    if not 1<=len(title)<=80:
        raise ValueError('Санаагаа 1–80 тэмдэгтэд багтаана уу.')
    lines=[]
    for sentence in re.split(r'(?<=[.!?…])[^\S\n]+|\n+',script.strip()):
        part=''
        for word in sentence.split():
            if len(word)>155:
                raise ValueError('155 тэмдэгтээс урт үгийг зайгаар салгана уу.')
            if part and len(part)+1+len(word)>128:
                lines.append(part)
                part=''
            part=(part+' '+word).strip()
        if part:lines.append(part)
    if not lines or len(lines)>60:
        raise ValueError('Ярих текстээ оруулна уу. Нэг видеонд 60 хүртэл үзэгдэл багтана.')
    check_lines('\n'.join(lines))
    # Resolve the layout in compose(), so later edits also update the artwork.
    return title,'\n'.join(lines),{}

class Studio:
    def __init__(self,root):
        self.root=root
        root.title('RAINY EXPLAIN  •  Видео студи')
        root.configure(bg=BG)
        root.geometry(f'{min(1260,root.winfo_screenwidth()-32)}x{min(840,root.winfo_screenheight()-82)}')
        theme=ttk.Style()
        import sv_ttk
        sv_ttk.set_theme("dark")
        theme.configure('TCombobox',padding=4)
        theme.configure('Horizontal.TProgressbar',troughcolor='#2b394e',background=ACCENT,borderwidth=0,thickness=6)
        root.option_add('*TCombobox*Listbox.background',PANEL)
        root.option_add('*TCombobox*Listbox.foreground',INK)
        self.profile=None
        self.theme=None
        self.caption=captions.validate(None)
        self.looks={}
        self.score=None
        self.worlds={}
        self.pictures={}
        self.music=''
        self.position=tk.DoubleVar(value=62)
        self.volume=tk.IntVar(value=14)
        self.timeline_key=None;self.overrides={};self.thumbs={}
        self.playing=False
        root.minsize(960,640)
        root.bind('<Control-d>',lambda event:None if self.busy else open_design(self,FADES))
        root.option_add('*Font','{Segoe UI} 10')
        self.busy=False
        self.records={}
        self.stop=threading.Event()
        self.events=queue.Queue()
        self.temp=tempfile.TemporaryDirectory()
        self.pending=None
        self.proxy_pool=ThreadPoolExecutor(max_workers=1)
        self.proxy_key=self.proxy_task=None
        self.last=None
        self.buttons=[]
        def frame(parent,bg=BG):
            return tk.Frame(parent,bg=bg)
        def label(parent,text,color=MUTED,size=10):
            return tk.Label(parent,text=text,bg=parent['bg'],fg=color,font=('Segoe UI',size,'bold'),anchor='w')
        def btn(parent,text,cmd,accent=False,side='left'):
            b=tk.Button(parent,text=text,command=cmd,bg=ACCENT if accent else '#233853',fg=BG if accent else INK,
                       activebackground='#a2f7e6',activeforeground=BG,relief='flat',bd=0,padx=8,pady=4,cursor='hand2')
            b.pack(side=side,padx=3)
            self.buttons.append(b)
            return b
        top=frame(root)
        top.pack(fill='x',padx=20,pady=10)
        label(top,'▶   RAINY   /   EXPLAIN   3.5',ACCENT,15).pack(side='left')
        btn(top,'Загвар, хадмал',lambda:open_design(self,FADES),side='right')
        btn(top,'Хадгалах',self.save,side='right')
        btn(top,'Нээх',self.load,side='right')
        btn(top,'Шинэ',self.new,side='right')
        btn(top,'Санаанаас видео',self.quick_video,True,'right')
        bottom=frame(root)
        bottom.pack(side='bottom',fill='x',padx=20,pady=7)
        self.cancel=btn(bottom,'Цуцлах',self.stop.set,side='right')
        self.buttons.remove(self.cancel)
        self.cancel.configure(state='disabled')
        btn(bottom,'Видео гаргах  ↗',lambda:self.run(False),True,'right')
        btn(bottom,'3 харьцаа',lambda:self.run(False,batch=True),side='right')
        btn(bottom,'WAV гаргах',lambda:self.run(False,True),side='right')
        btn(bottom,'Файл нээх',self.open_output,side='right')
        self.fps=ttk.Combobox(bottom,state='readonly',values=['30 кадр/с','60 кадр/с'],width=10)
        self.fps.current(0);self.fps.pack(side='right',padx=5)
        self.status=label(bottom,'Бэлэн',ACCENT)
        self.status.pack(fill='x')
        self.bar=ttk.Progressbar(bottom)
        self.bar.pack(fill='x',pady=4)
        self.strip=tk.Canvas(root,height=66,bg=BG,cursor='hand2',highlightthickness=0)
        self.strip.pack(side='bottom',fill='x',padx=25,pady=(8,0))
        self.strip.bind('<Configure>',lambda e:self.timeline())
        self.strip.bind('<MouseWheel>',lambda e:self.strip.xview_scroll(-1 if e.delta>0 else 1,'units'))
        body=frame(root)
        body.pack(fill='both',expand=True,padx=20)
        body.grid_rowconfigure(0,weight=1)
        body.grid_columnconfigure(0,weight=4,uniform='panel')
        body.grid_columnconfigure(1,weight=6,uniform='panel')
        left,right=frame(body,PANEL),frame(body,PANEL)
        for i,p in enumerate([left,right]):p.grid(row=0,column=i,sticky='nsew',padx=5,ipadx=5)
        def heading(p,text):
            label(p,text,ACCENT,10).pack(fill='x',padx=16,pady=(7,4))
        heading(left,'01    Гарчиг')
        self.title=tk.Entry(left,bg=BG,fg=INK,insertbackground=INK,relief='flat',font=('Segoe UI',13))
        self.title.pack(fill='x',padx=16,ipady=8)
        self.title.insert(0,'Өглөөний кофе')
        heading(left,'02    Яриа     ·     Нэг мөр нэг үзэгдэл')
        self.text=tk.Text(left,height=4,width=25,wrap='word',undo=True,spacing3=8,bg=BG,fg=INK,insertbackground=ACCENT,padx=12,pady=12,relief='flat',font=('Segoe UI',12))
        self.text.insert('1.0','\n'.join(SAMPLE))
        self.text.pack(fill='both',expand=True,padx=16)
        heading(left,'03    Хэл ба дуу хоолой')
        row=frame(left,PANEL);row.pack(fill='x',padx=16)
        self.voice=ttk.Combobox(row,values=[*VOICES[:4],*VOICES[82:],*VOICES[4:82]] if DEFAULT_VOICE else VOICES,state='readonly',width=21)
        self.voice.set(VOICES[DEFAULT_VOICE]);self.voice.pack(side='left',fill='x',expand=True)
        self.speed=ttk.Combobox(row,values=[f'{i}%' for i in range(75,131,5)],state='readonly',width=7)
        self.speed.set('100%');self.speed.pack(side='right',padx=5)
        soundbar=frame(left,PANEL);soundbar.pack(fill='x',padx=13,pady=4)
        from creator_ui import voices
        btn(soundbar,'Миний хоолой',lambda:voices(self))
        self.info=label(soundbar,'',MUTED,9)
        self.info.pack(fill='x',padx=5)
        row=frame(left,PANEL);row.pack(fill='x',padx=13,pady=(0,12))
        self.musicbtn=btn(row,'+ Хөгжим',self.pick_music)
        btn(row,'Зохиох',self.make_score)
        btn(row,'×',self.clear_music)
        self.vol=tk.Scale(row,from_=0,to=40,variable=self.volume,orient='horizontal',length=110,
                bg=PANEL,fg=INK,highlightthickness=0,troughcolor=BG,activebackground=ACCENT,bd=0)
        self.vol.pack(side='right',fill='x',expand=True)
        heading(right,'Урьдчилж харах')
        settings=frame(right,PANEL);settings.pack(fill='x',padx=16)
        self.format=ttk.Combobox(settings,values=list(FORMATS),state='readonly',width=19)
        self.format.current(0);self.format.pack(side='right')
        self.style=ttk.Combobox(settings,values=list(STYLES),state='readonly',width=15)
        self.style.current(0);self.style.pack(side='left',fill='x',expand=True,padx=(0,12))
        box=frame(right,BG)
        box.pack(fill='both',expand=True,padx=16,pady=10)
        self.preview=tk.Label(box,bg=BG,fg=INK)
        self.preview.place(relwidth=1,relheight=1)
        row=frame(right,PANEL);row.pack(fill='x',padx=14)
        self.playbtn=btn(row,'▶',self.toggle)
        self.scrub=tk.Scale(row,from_=0,to=100,variable=self.position,showvalue=False,orient='horizontal',length=90,
                           command=lambda _:self.schedule() if not self.playing else None,
                           bg=PANEL,bd=0,highlightthickness=0,troughcolor=BG,activebackground=ACCENT)
        self.scrub.pack(side='left',fill='x',expand=True)
        btn(row,'‹',lambda:self.step(-1))
        self.count=label(row,'',INK);self.count.pack(side='left',padx=10)
        btn(row,'›',lambda:self.step(1))
        btn(row,'Сонсох',lambda:self.run(True),side='right')
        btn(row,'Хадмал',lambda:open_design(self,FADES,1),side='right')
        row=frame(right,PANEL);row.pack(fill='x',padx=14,pady=6)
        btn(row,'+ Дүрс',self.pick_image)
        btn(row,'SVG · 3D',self.vector_dialog)
        btn(row,'Хөдөлгөөн',self.gallery)
        btn(row,'+ Бичлэг',self.attach)
        btn(row,'Салгах',self.detach)
        self.file=label(row,'');self.file.pack(side='left',padx=5)
        row=frame(right,PANEL);row.pack(fill='x',padx=14,pady=(0,9))
        label(row,'Энэ хэсэг').pack(side='left')
        self.local=ttk.Combobox(row,values=['Нийтлэг',*STYLES],state='readonly',width=13)
        self.local.pack(side='left',fill='x',expand=True,padx=6)
        self.local.bind('<<ComboboxSelected>>',self.set_style)
        label(row,'Шилжилт').pack(side='left')
        self.fade=ttk.Combobox(row,values=list(FADES),state='readonly',width=8)
        self.fade.current(2);self.fade.pack(side='left',padx=4)
        row=frame(left,PANEL);row.pack(before=self.text,fill='x',padx=12,pady=(0,4))
        for name,op in [('↑',-1),('↓',1),('Хувилах','copy'),('Устгах','delete')]:
            btn(row,name,lambda action=op:self.edit_scene(action))
        self.index=0
        for obj,event in [(self.text,'<KeyRelease>'),(self.text,'<ButtonRelease-1>'),(self.title,'<KeyRelease>'),
                          (self.format,'<<ComboboxSelected>>'),(self.style,'<<ComboboxSelected>>'),(self.voice,'<<ComboboxSelected>>'),(self.preview,'<Configure>')]:
            obj.bind(event,self.schedule)
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.saved=self.snapshot()
        root.bind('<Control-s>',lambda event:None if self.busy else self.save())
        root.bind('<Control-o>',lambda event:None if self.busy else self.load())
        self.schedule()
        root.after(100,self.poll)

    def set_style(self,event=None):
        if self.local.current()==0:self.overrides.pop(self.index,None)
        else:
            self.overrides[self.index]=STYLES[self.local.get()]
            if self.pictures.get(self.index) in PRESETS:self.pictures.pop(self.index)
        self.refresh()

    def edit_scene(self,action):
        lines=[l for l in self.text.get('1.0','end').splitlines() if l.strip()]
        i=self.index
        if self.busy or i>=len(lines):return
        order=list(range(len(lines)))
        if action=='copy':
            if len(lines)>=60:return
            order.insert(i+1,i);i+=1
        elif action=='delete':
            if not msg.askyesno('Устгах',f'{i+1}-р хэсгийг устгах уу?'):return
            order.pop(i);i=max(0,min(i,len(order)-1))
        else:
            j=i+action
            if not 0<=j<len(order):return
            order[i],order[j]=order[j],order[i];i=j
        for field in ('records','pictures','overrides','worlds','looks'):
            data=getattr(self,field)
            setattr(self,field,{k:data[n] for k,n in enumerate(order) if n in data})
        self.text.delete('1.0','end')
        self.text.insert('1.0',chr(10).join(lines[n] for n in order))
        self.text.edit_reset()
        self.jump(i)

    def gallery(self):
        window=tk.Toplevel(self.root,bg=BG)
        window.title('Хөдөлгөөнт загвар сонгох')
        window.transient(self.root)
        window.grab_set()
        def choose(key):
            self.pictures[self.index]=key
            window.destroy()
            self.refresh()
        for n,(key,name) in enumerate(PRESETS.items()):
            card=ttk.Button(window,text=name,compound='top',command=lambda k=key:choose(k))
            card.grid(row=n//2,column=n%2,padx=10,pady=10)
            try:
                path=resolve_media(key)
                card.photo=ImageTk.PhotoImage(poster(path,(300,168),os.stat(path).st_mtime_ns))
                card.configure(image=card.photo)
            except (OSError,ValueError,subprocess.TimeoutExpired):
                card.configure(text=name+' · Олдсонгүй',state='disabled')
        window.bind('<Escape>',lambda e:window.destroy())

    def pick_image(self):
        name=fd.askopenfilename(filetypes=[('Зураг, видео','*.jpg *.jpeg *.png *.webp *.svg *.mp4 *.mov *.webm *.mkv')])
        if name:
            try:
                if name.lower().endswith('.svg'):vector_art.animation(vector_art.read(name),(240,240),4)(.5)
                elif is_video(name):poster(name,(320,180),os.stat(name).st_mtime_ns)
                else:
                    with Image.open(name) as image:image.verify()
                self.pictures[self.index]=name;self.refresh()
            except Exception:msg.showerror('Дүрс','Зураг эсвэл видеог нээж чадсангүй.')

    def detach(self):
        self.records.pop(self.index,None);self.pictures.pop(self.index,None);self.refresh()

    def make_score(self):
        menu=tk.Menu(self.root,tearoff=False)
        def choose(name):
            self.music=''
            self.score=name
            self.musicbtn.config(text='♫ '+name)
        for name in creative.MOODS:menu.add_command(label=name,command=lambda n=name:choose(n))
        menu.tk_popup(self.root.winfo_pointerx(),self.root.winfo_pointery())

    def vector_dialog(self):
        from creator_ui import vector_dialog
        vector_dialog(self)

    def pick_music(self):
        name=fd.askopenfilename(filetypes=[('Хөгжим','*.mp3 *.wav *.m4a *.ogg *.flac')])
        if name:self.score=None;self.music=name;self.musicbtn.config(text='♫ '+Path(name).stem[:12])

    def clear_music(self):
        self.score=None;self.music='';self.musicbtn.config(text='+ Хөгжим')

    def toggle(self):
        self.playing=not self.playing
        self.playbtn.config(text='Ⅱ' if self.playing else '▶')
        if self.playing:
            import time
            self.started=time.monotonic()
            self.tick()

    def tick(self):
        import time
        if not self.playing:return
        pos=(time.monotonic()-self.started)*25
        self.position.set(min(100,pos));self.refresh()
        if pos>=100:self.toggle()
        else:self.root.after(45,self.tick)

    def jump(self,i):
        if self.busy:return
        self.index=i
        rows=[j for j,line in enumerate(self.text.get('1.0','end').splitlines(),1) if line.strip()]
        if i<len(rows):
            self.text.mark_set('insert',str(rows[i])+'.0')
            self.text.see('insert')
        self.refresh()

    def timeline(self):
        lines=[l.strip() for l in self.text.get('1.0','end').splitlines() if l.strip()][:60]
        width=max(1,self.strip.winfo_width())
        title_text=self.title.get()
        key=(self.theme,self.caption,dict(self.looks),dict(self.worlds),lines,self.index,width,tuple(self.pictures.items()),tuple(self.records),tuple(self.overrides.items()),self.style.get(),self.format.get(),title_text)

        if key==self.timeline_key:return
        self.timeline_key=key
        self.strip.delete('all')
        step=max(232,min(340,width//max(1,len(lines))))
        for i,line in enumerate(lines):
            x=i*step
            tag='clip'+str(i)
            color=ACCENT if i==self.index else MUTED
            self.strip.create_rectangle(x+1,2,x+step-7,63,fill='#203d48' if i==self.index else PANEL,outline=color if i==self.index else '#2c3649',tags=tag)
            if abs(i-self.index)<=4:
                mode=self.overrides.get(i,STYLES[self.style.get()])
                ident=(self.theme,self.caption,self.looks.get(i),self.worlds.get(i),title_text,tuple(lines),line,len(lines),mode,self.pictures.get(i),self.format.get())
                try:
                    if self.thumbs.get(i,(None,))[0]!=ident:
                        image=compose(title_text,lines,i,mode,FORMATS[self.format.get()],self.pictures.get(i),theme=self.looks.get(i,{}).get("theme",self.theme),caption=self.looks.get(i,{}).get("caption",self.caption),world=self.worlds.get(i))(.55,1)
                        image.thumbnail((78,52))
                        self.thumbs[i]=(ident,ImageTk.PhotoImage(image))
                    self.strip.create_image(x+46,32,image=self.thumbs[i][1],tags=tag)
                except (OSError,ValueError,IndexError,subprocess.TimeoutExpired):pass
            else:self.strip.create_text(x+46,32,text='▶',fill=MUTED,tags=tag)
            title=f'{i+1:02d}   '+('Видео' if is_video(self.pictures.get(i)) or self.pictures.get(i) in PRESETS else 'Зураг' if i in self.pictures else 'Дүрслэл')+('  •  WAV' if i in self.records else '')
            self.strip.create_text(x+94,19,text=title,fill=color,font=('Segoe UI',9,'bold'),anchor='w',tags=tag)
            limit=max(8,(step-104)//10)
            self.strip.create_text(x+94,43,text=line[:limit]+('…' if len(line)>limit else ''),fill=INK,anchor='w',tags=tag)
            self.strip.tag_bind(tag,'<Button-1>',lambda e,j=i:self.jump(j))
        length=max(1,len(lines)*step)
        self.strip.configure(scrollregion=(0,0,length,66))
        self.strip.xview_moveto(max(0,(self.index*step-width*.42)/length))

    def schedule(self,event=None):
        if event and event.widget is self.text:
            self.index=max(0,len([s for s in self.text.get('1.0','insert lineend').splitlines() if s.strip()])-1)
        if self.pending:self.root.after_cancel(self.pending)
        self.pending=self.root.after(180,self.refresh)

    def step(self,n):
        self.jump(max(0,min(self.index+n,len([l for l in self.text.get('1.0','end').splitlines() if l.strip()])-1)))

    def values(self):
        title=self.title.get().strip()
        if not 1<=len(title)<=80:raise ValueError('Гарчигт 1–80 тэмдэгт бичнэ үү.')
        return title,check_lines(self.text.get('1.0','end')),STYLES[self.style.get()],VOICE_IDS[VOICES.index(self.voice.get())],int(self.speed.get()[:-1])

    def video_preview(self,path,size):
        key=(path,size,os.stat(path).st_mtime_ns)
        if key!=self.proxy_key:
            if self.proxy_task:self.proxy_task.cancel()
            self.proxy_key=key
            self.proxy_task=self.proxy_pool.submit(preview_frames,path,size)
            self.proxy_task.add_done_callback(lambda task:self.events.put(('proxy',task)))
        task=self.proxy_task
        def read():
            if task.done() and not task.cancelled() and not task.exception():
                return task.result()[min(31,int(self.position.get()*.32))].resize(size,Image.Resampling.BILINEAR)
            return poster(*key)
        return read

    def values_voice(self):
        return VOICE_IDS[VOICES.index(self.voice.get())]

    def refresh(self):
        self.pending=None
        voice=VOICE_IDS[VOICES.index(self.voice.get())]
        if getattr(self,'_profile_key',None)!=self.profile:
            self._profile_key=self.profile
            self._profile_label=voice_clone.listing().get(self.profile,'Олдсонгүй')
        self.info.config(text=('♫ '+self._profile_label if self.profile else
                               'Текстийг Microsoft руу илгээнэ.' if voice in ONLINE else
                               'Хэсэг бүрд бичлэг сонгоно.' if voice==3 else
                               'Дотоод дуу  •  eSpeak NG' if voice in OFFLINE else
                               'VITS   •   Интернэтгүй монгол дуу'))
        try:
            title,lines,style,*_=self.values()
            i=self.index=min(max(0,self.index),len(lines)-1)
            style=self.overrides.get(i,style)
            self.local.set(next((k for k,v in STYLES.items() if v==self.overrides.get(i)),'Нийтлэг'))
            self.timeline()
            self.count.config(text=f'{i+1} / {len(lines)}')
            self.file.config(text=Path(self.pictures.get(i) or self.records.get(i,'')).name[:18] or 'Автомат')
            size=FORMATS[self.format.get()]
            key=(self.theme,self.caption,self.looks.get(i),self.worlds.get(i),title,lines,i,style,size,self.pictures.get(i))
            if getattr(self,'frame_key',None)!=key:
                path=resolve_media(self.pictures.get(i))
                reader=self.video_preview(path,size) if is_video(path) else None
                self.draw=compose(title,lines,i,style,size,path,reader,self.looks.get(i,{}).get("theme",self.theme),self.worlds.get(i),caption=self.looks.get(i,{}).get("caption",self.caption))
                self.frame_key=key
            pic=self.draw(self.position.get()/100,1)
            pic.thumbnail((max(80,self.preview.winfo_width()-4),max(45,self.preview.winfo_height()-4)),Image.Resampling.LANCZOS)
            self.img=ImageTk.PhotoImage(pic)
            self.preview.config(image=self.img,text='')
        except Exception as e:
            self.timeline()
            self.preview.config(image='',text=str(e),wraplength=320)

    def attach(self):
        self.refresh()
        name=fd.askopenfilename(filetypes=[('Дуу','*.mp3 *.wav *.m4a *.ogg *.flac')])
        if name:
            self.records[self.index]=name
            self.profile=None;self.voice.current(3);self.refresh()

    def replace(self,title,text,voice=DEFAULT_VOICE,speed=100,style='Автомат',records=None,pictures=None,music='',volume=14,aspect=None,overrides=None,transition=12,theme=None,worlds=None,caption=None,looks=None,fps=30,score=None,profile=None):
        if profile:voice_clone.location(profile)
        self.profile=profile
        if fps not in (30,60) or (score and score not in creative.MOODS):raise ValueError()
        self.fps.current(int(fps==60))
        self.caption=captions.validate(caption)
        self.looks=scene_looks(looks or {})
        self.worlds={int(k):world_plan.check(v) for k,v in (worlds or {}).items() if 0<=int(k)<60}
        self.theme=validate(theme) if theme is not None else None
        self.overrides=overrides or {};self.thumbs.clear();self.timeline_key=None
        self.fade.set(next(k for k,v in FADES.items() if v==transition))
        self.title.delete(0,'end');self.title.insert(0,title)
        self.text.delete('1.0','end');self.text.insert('1.0',text);self.text.edit_reset()
        self.records=records or {}
        self.pictures=pictures or {}
        self.clear_music();self.volume.set(volume)
        if score and not music:self.score=score;self.musicbtn.config(text='♫ '+score)
        if music:self.music=music;self.musicbtn.config(text='♫ '+Path(music).stem[:12])
        self.format.set(aspect if aspect in FORMATS else next(iter(FORMATS)))
        self.index=0
        self.voice.set(VOICES[VOICE_IDS.index(voice)]);self.speed.set(f'{speed}%');self.style.set(style);self.refresh();self.saved=self.snapshot()

    def snapshot(self):
        data=dict(profile=self.profile,looks=self.looks,caption=self.caption,fps=30+30*self.fps.current(),score=self.score,worlds=self.worlds,theme=self.theme,title=self.title.get(),text=self.text.get('1.0','end-1c'),voice=VOICE_IDS[VOICES.index(self.voice.get())],
                  speed=int(self.speed.get()[:-1]),style=self.style.get(),records=self.records,
                  pictures=self.pictures,music=self.music,volume=self.volume.get(),aspect=self.format.get(),overrides=self.overrides,transition=FADES[self.fade.get()])
        return json.dumps(data,ensure_ascii=False)

    def leave(self):
        if self.saved==self.snapshot():return True
        answer=msg.askyesnocancel('Төсөл','Өөрчлөлтөө хадгалах уу?')
        return self.save() if answer else answer is False

    def quick_video(self):
        if self.playing:self.toggle()
        box=tk.Toplevel(self.root,bg=PANEL)
        box.title('RAINY EXPLAIN  /  Санаанаас видео')
        box.transient(self.root)
        box.columnconfigure(0,weight=1)
        box.rowconfigure(3,weight=1)
        def hint(row,text):
            tk.Label(box,text=text,bg=PANEL,fg=INK,font=('Segoe UI',11)).grid(row=row,column=0,sticky='w',padx=20,pady=9)
        hint(0,'01    Санаа, орчин, дүр, хөдөлгөөн')
        idea=tk.Entry(box,bg=BG,fg=INK,insertbackground=ACCENT,font=('Segoe UI',13),relief='flat')
        idea.grid(row=1,column=0,sticky='ew',padx=20,ipady=7)
        hint(2,'02    Яриа  •  Хоосон үлдээвэл санааг уншина')
        script=tk.Text(box,width=56,height=9,wrap='word',undo=True,bg=BG,fg=INK,
                       insertbackground=ACCENT,font=('Segoe UI',12),padx=10,pady=10,relief='flat')
        script.grid(row=3,column=0,sticky='nsew',padx=20)
        opts=tk.Frame(box,bg=PANEL)
        opts.grid(row=4,column=0,sticky='ew',padx=20,pady=12)
        ratio=ttk.Combobox(opts,values=list(FORMATS),state='readonly',width=20)
        ratio.configure(values=['Автомат',*FORMATS])
        ratio.set('Автомат');ratio.pack(side='right')
        voices=ttk.Combobox(opts,values=[v for v in self.voice['values'] if v!=VOICES[3]],state='readonly',width=26)
        voices.configure(values=['Автомат · Дотоод',*voices['values']])
        voices.current(0);voices.pack(side='left')
        controls=ttk.Frame(box)
        controls.grid(row=5,column=0,sticky='ew',padx=20)
        mode=ttk.Combobox(controls,state='readonly',width=25,
                         values=['3D ертөнц · Дотоод','3D зохиох · Ollama','Тайлбар дүрслэл'])
        mode.current(2)
        mode.pack(side='left')
        model=ttk.Entry(controls,width=24)
        model.insert(0,'qwen3:4b')
        model.configure(state='normal')
        model.pack(side='right')
        from creator_ui import script_button
        script_button(controls,box,idea,script,model,self.proxy_pool)
        bar=tk.Frame(box,bg=PANEL)
        bar.grid(row=6,column=0,sticky='ew',padx=20,pady=16)
        def create(export):
            prompt=' '.join(idea.get().split())
            selected=mode.current()
            model_name=model.get().strip()
            try:title,text,_=storyboard(prompt[:80],script.get('1.0','end-1c').strip() or prompt)
            except ValueError as exc:
                msg.showwarning('Текст',str(exc),parent=box)
                return
            if not self.leave():return
            lines=text.splitlines()
            selected_voice=voices.get()
            saved_profile=self.profile
            aspect=ratio.get()
            fallback=self.format.get()
            for button in bar.winfo_children():button.configure(state='disabled')
            status=ttk.Label(bar,text='Үзэгдэл төлөвлөж байна…')
            status.pack(side='left')
            def analyze():
                choices=settings(title,lines,fallback)
                choices["profile"]=saved_profile
                if aspect!='Автомат':choices['aspect']=aspect
                if selected_voice!='Автомат · Дотоод':
                    choices['voice']=VOICE_IDS[VOICES.index(selected_voice)]
                choices['theme']=THEMES[recommendations(title,text)[0]]
                if selected==2:
                    choices['overrides'],choices['pictures']=direct(title,lines)
                else:
                    choices['style']='3D ертөнц'
                    if selected==1:
                        try:choices['worlds']=world_plan.imagine(prompt,lines,model_name)
                        except OSError as exc:raise ValueError('Ollama ажиллаж байгаа эсэхийг шалгана уу. Эсвэл дотоод 3D горим сонгоно уу.') from exc
                    else:choices['worlds']=world_plan.story(prompt,lines)
                return choices
            future=self.proxy_pool.submit(analyze)
            def apply():
                if not future.done():
                    box.after(70,apply)
                    return
                try:choices=future.result()
                except Exception as exc:
                    status.destroy()
                    for button in bar.winfo_children():button.configure(state='normal')
                    msg.showerror('Төлөвлөлт',str(exc),parent=box)
                    return
                box.destroy()
                self.replace(title,text,**choices)
                self.saved=None
                self.status.config(text=f'{len(lines)} үзэгдэл  •  '+self.voice.get())
                if export:self.run(False)
            apply()
        for caption,export in [('Шууд MP4 гаргах',True),('Эхлээд засах',False)]:
            tk.Button(bar,text=caption,command=lambda e=export:create(e),bg=ACCENT if export else BG,
                      fg=BG if export else INK,relief='flat',padx=14,pady=9).pack(side='right',padx=4)
        box.grab_set()
        idea.focus_set()
        box.bind('<Escape>',lambda event:box.destroy())

    def new(self):
        if self.leave():self.replace('Миний видео','')

    def save(self):
        name=fd.asksaveasfilename(defaultextension='.rainy',filetypes=[('RAINY','*.rainy')])
        if not name:return False
        try:
            data=self.snapshot()
            dest=Path(name)
            with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
                pending=Path(temp)/'project.rainy'
                pending.write_text(data,encoding='utf8')
                os.replace(pending,dest)
            self.saved=data
            self.status.config(text='Төсөл хадгалагдлаа.')
            return True
        except Exception as e:
            msg.showerror('Хадгалах',str(e))
            return False

    def load(self):
        name=fd.askopenfilename(filetypes=[('Төсөл эсвэл текст','*.rainy *.txt *.srt *.vtt *.ass')])
        if not name or not self.leave():return
        try:
            if Path(name).suffix.lower() in ('.srt','.vtt','.ass'):
                self.replace(*storyboard(Path(name).stem[:80],creative.import_lines(name))[:2])
                return
            raw=Path(name).read_text(encoding='utf-8-sig')
            if name.lower().endswith('.txt'):self.replace(*storyboard(Path(name).stem[:80],raw)[:2]);return
            data=json.loads(raw)
            if data['style'] not in STYLES:data['style']='Автомат'
            if data['voice'] not in VOICE_IDS or data['speed'] not in range(75,131,5):raise ValueError()
            data['records']={int(i):v for i,v in data['records'].items() if Path(v).drive and not str(v).startswith(('\\\\','//'))}
            def local(v):return isinstance(v,str) and len(v)>3 and v[1:3] in (':/',':'+chr(92)) and v[0].isalpha()
            data['pictures']={int(i):v for i,v in data.get('pictures',{}).items() if local(v) or v in PRESETS}
            if not local(data.get('music')):data['music']=''
            data['overrides']={int(k):v for k,v in data.get('overrides',{}).items() if v in STYLES.values() and 0<=int(k)<60}
            if data.get('transition',12) not in FADES.values():raise ValueError()
            self.replace(**data)
        except Exception:msg.showerror('Нээх','Төслийн файл эсвэл UTF-8 текст сонгоно уу.')

    def open_output(self):
        if self.last and self.last.is_file():os.startfile(self.last)
        else:msg.showinfo('Видео','Эхлээд видеогоо гаргана уу.')

    def state(self,busy):
        self.busy=busy
        for b in self.buttons+[self.text,self.title]:b.config(state='disabled' if busy else 'normal')
        for box in (self.voice,self.style,self.speed,self.format,self.local,self.fade,self.fps):box.config(state='disabled' if busy else 'readonly')
        self.cancel.config(state='normal' if busy else 'disabled')

    def run(self,listen,wavonly=False,batch=False):
        if self.playing:self.toggle()
        self.refresh()
        try:title,lines,style,voice,speed=self.values()
        except ValueError as e:msg.showwarning('Тайлбар',str(e));return
        i=self.index
        if self.profile and (voice in ONLINE or voice==3):
            msg.showwarning('Миний хоолой','Дотоод уншигч сонгох эсвэл «Миний хоолой» хэсэгт үндсэн дууг идэвхжүүлнэ үү.');return
        if voice in ONLINE:
            if not msg.askyesno('Онлайн дуу','Дуу үүсгэхээр тайлбарыг Microsoft руу илгээнэ. Энэ удаагийн ажиллагаанд зөвшөөрөх үү?'):return
        size=FORMATS[self.format.get()]
        records=self.records.copy()
        if voice==3:
            for j in ([i] if listen else range(len(lines))):
                if not Path(records.get(j,'')).is_file():
                    msg.showwarning('Бичлэг',f'{j+1}-р хэсгийн дууг сонгоно уу.');return
        if not listen:
            ext='.wav' if wavonly else '.mp4'
            name=fd.asksaveasfilename(defaultextension=ext,filetypes=[('WAV' if wavonly else 'Видео','*'+ext)])
            if not name:return
            target=Path(name)
            if target.suffix.lower()!=ext:msg.showwarning('Файл',ext+' өргөтгөл сонгоно уу.');return
            related=[target.with_suffix('.srt'),target.with_suffix('.wav')]
            if batch:
                related.extend(p for p in video_targets(target,size,True).values() if p!=target)
            if any(Path(f).resolve() in [target.resolve(),*(p.resolve() for p in related)] for f in [*records.values(),self.music] if f):
                msg.showwarning('Файл','Эх бичлэгээ дарж хадгалахгүйгээр өөр нэр сонгоно уу.');return
            existing=[p.name for p in related if p!=target and p.exists()]
            if existing and not msg.askyesno('Хадгалах','Дараах файлуудыг солих уу?\n'+'\n'.join(existing)):return
        winsound.PlaySound(None,0)
        self.state(True);self.stop.clear();self.bar['value']=0
        self.status.config(text='Яриа үүсгэж байна…')
        params=dict(profile=self.profile,looks=self.looks.copy(),caption=self.caption,fps=30+30*self.fps.current(),score=self.score,worlds=self.worlds.copy(),theme=self.theme,overrides=self.overrides.copy(),transition=FADES[self.fade.get()],size=size,batch=batch,pictures=self.pictures.copy(),music=self.music,volume=self.volume.get())
        def task():
            try:
                if listen:
                    path=audio(Path(self.temp.name),i,lines[i],voice,speed,records.get(i,''),params['profile'])
                    if self.stop.is_set():raise InterruptedError()
                    self.events.put(('sound',path))
                else:
                    render(target,title,lines,style,voice,speed,records,lambda v:self.events.put(('progress',v)),self.stop.is_set,**params)
                    self.events.put(('batch' if batch else 'video',target))
            except InterruptedError:self.events.put(('stop',None))
            except Exception as e:self.events.put(('error',str(e)))
        threading.Thread(target=task,daemon=True).start()

    def poll(self):
        while not self.events.empty():
            tag,v=self.events.get()
            if tag=='proxy':
                if v is self.proxy_task and not self.playing:self.refresh()
                continue
            if tag=='progress':
                self.bar['value']=v;self.status.config(text=('Дуу боловсруулж байна' if v<=24 else 'Дүрс боловсруулж байна')+f'   {int(v)}%');continue
            self.state(False)
            self.status.config(text={'video':'Экспорт дууслаа.','sound':'Урьдчилж сонсох','stop':'Цуцлагдлаа.','error':'Алдаа гарлаа.'}[tag])
            if tag=='batch':
                self.last=v
                self.status.config(text='3 видео, WAV, SRT хадгаллаа.')
            if tag=='video':
                self.last=v
                self.status.config(text='Хадгалсан   •   '+v.name[:34])
            if tag=='sound':winsound.PlaySound(str(v),winsound.SND_FILENAME|winsound.SND_ASYNC)
            if tag=='error':msg.showerror('Дуу, дүрс боловсруулах',v[:450])
        self.root.after(100,self.poll)

    def close(self):
        if self.busy:self.stop.set();return
        if self.leave():
            self.proxy_pool.shutdown(wait=False,cancel_futures=True)
            winsound.PlaySound(None,0);self.temp.cleanup();self.root.destroy()

if __name__=='__main__':
    if '--render' in sys.argv:
        from script_render import run
        try:run(sys.argv[1:])
        except Exception:
            if sys.stderr is not None:traceback.print_exc()
            else:Path('render-error.log').write_text(traceback.format_exc(),encoding='utf8')
            sys.exit(1)
    elif '--self-test' in sys.argv:
        try:
            assert storyboard('Кофе','Шинэ амт. 20% хямдрал!')[1].splitlines()==['Шинэ амт.','20% хямдрал!']
            root=tk.Tk();app=Studio(root);root.update();app.refresh()
            from test_release import verify_install
            verify_install(app)
            assert app.img.width()>80
            assert DEFAULT_VOICE==70 and len(VOICES)==115
            from director import rank
            assert len(rank('Кофе',SAMPLE))==len(SAMPLE)
            assert settings('Кофе',SAMPLE,app.format.get())['voice']==DEFAULT_VOICE
            assert settings('Coffee',['This is our first coffee shop in the city.'],app.format.get())['voice']==82
            assert direct('Кофе',SAMPLE)[1][0]=='coffee'
            open_design(app,FADES)
            root.update()
            for window in root.winfo_children():
                if isinstance(window,tk.Toplevel):window.destroy()
            for key in PRESETS:
                path=resolve_media(key)
                assert poster(path,(320,180),0).size==(320,180)
            for j,(_,_,_,sentence) in enumerate(LANGUAGES.values()):
                audio(Path(app.temp.name),0,sentence,82+j*3,100,'')
            app.replace('Сансар','Пуужин нисэв.',style='3D ертөнц',worlds=world_plan.story('Сансар',['Пуужин нисэв.']))
            assert app.worlds[0]['actor']=='rocket'
            app.replace(**json.loads(app.snapshot()))
            assert app.worlds[0]['place']=='space'
            app.replace('Өглөөний кофе',chr(10).join(SAMPLE))
            app.pictures[0]='coffee'
            app.refresh()
            app.pictures.clear()
            app.local.set('Бүтээгдэхүүн');app.set_style()
            app.edit_scene('copy');app.edit_scene(1)
            assert app.overrides=={0:'product',2:'product'}
            app.replace('Өглөөний кофе',chr(10).join(SAMPLE))
            app.jump(1)
            app.format.current(1);app.refresh()
            assert app.img.height()>app.img.width()
            app.format.current(0);app.refresh()
            root.update()
            try:
                from PIL import ImageGrab
                im=ImageGrab.grab(window=root.winfo_id())
                if im.getextrema()[0][1]>100:im.save('studio-screen.png')
            except Exception:pass
            app.proxy_pool.shutdown()
            root.destroy()
            render('sample.mp4','Өглөөний кофе',SAMPLE,'auto',DEFAULT_VOICE,100,{})
            render('voice-test.wav','Туршилт',['Өнөөдөр сайхан өдөр байна.'],'auto',81,100,{})
            assert Path('voice-test.wav').stat().st_size>5000
            from neural import synthesize
            for speaker in range(78):
                synthesize('Сайн байна уу?',speaker,Path('probe.wav'))
                assert Path('probe.wav').stat().st_size>10000
            subprocess.run([encoder(),'-v','error','-i','sample.mp4','-map','0:v','-map','0:a','-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            assert Path('sample.srt').stat().st_size>50
            Path('passed.txt').write_text('ok')
        except Exception:
            Path('failure.txt').write_text(traceback.format_exc(),encoding='utf8')
            sys.exit(1)
    else:
        root=tk.Tk();Studio(root);root.mainloop()

