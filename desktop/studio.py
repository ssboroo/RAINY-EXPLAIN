"""RAINY EXPLAIN for Windows x64."""
import json, os, sys, subprocess, tempfile, threading, queue, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as msg
from PIL import ImageTk, Image
SAMPLE=['Шинэхэн кофе таны өглөөг эхлүүлнэ.', 'Утасныхаа апп дээр дуртай амтаа сонгоно.', 'Эхний захиалгад 20% хөнгөлөлттэй.', 'Бид таны гэрт хүргэнэ.', 'Яг одоо захиалаарай.']
from engine import DEFAULT_VOICE,VOICES,STYLES,render,audio,compose,FORMATS,check_lines,encoder
from timeline_panel import TimelinePanel
from creative_engine import export_canvas_html, local_plan, heuristic_plan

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
        theme.theme_use('clam')
        theme.configure('TCombobox',padding=5,arrowsize=14,arrowcolor=ACCENT,bordercolor='#34405a',background=PANEL)
        theme.map('TCombobox',fieldbackground=[('readonly',BG)],foreground=[('readonly',INK)],selectbackground=[('readonly',BG)],selectforeground=[('readonly',INK)])
        theme.configure('Horizontal.TProgressbar',troughcolor='#2b394e',background=ACCENT,borderwidth=0,thickness=6)
        root.option_add('*TCombobox*Listbox.background',PANEL)
        root.option_add('*TCombobox*Listbox.foreground',INK)
        self.pictures={}
        self.music=''
        self.position=tk.DoubleVar(value=62)
        self.volume=tk.IntVar(value=14)
        self.timeline_key=None;self.overrides={};self.thumbs={}
        self.playing=False
        root.minsize(960,640)
        root.option_add('*Font','{Segoe UI} 10')
        self.busy=False
        self.records={}
        self.stop=threading.Event()
        self.events=queue.Queue()
        self.temp=tempfile.TemporaryDirectory()
        self.pending=None
        self.last=None
        self.online_ok=False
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
        label(top,'▶   RAINY   /   EXPLAIN   6.0  ·  Classic',ACCENT,15).pack(side='left')
        btn(top,'Төсөл хадгалах',self.save,side='right')
        btn(top,'Canvas HTML',self.export_canvas,side='right')
        btn(top,'AI дүрслэл',self.ai_scene_plan,side='right')
        btn(top,'Нээх',self.load,side='right')
        btn(top,'Шинэ',self.new,side='right')
        btn(top,'Санаанаас видео',self.quick_video,True,'right')
        bottom=frame(root)
        bottom.pack(side='bottom',fill='x',padx=20,pady=7)
        self.cancel=btn(bottom,'Цуцлах',self.stop.set,side='right')
        self.buttons.remove(self.cancel)
        self.cancel.configure(state='disabled')
        btn(bottom,'Видео гаргах  ↗',lambda:self.run(False),True,'right')
        btn(bottom,'WAV гаргах',lambda:self.run(False,True),side='right')
        btn(bottom,'Файл нээх',self.open_output,side='right')
        self.status=label(bottom,'Бэлэн   ·   1920 × 1080   /   30 кадр/сек',ACCENT)
        self.status.pack(fill='x')
        self.bar=ttk.Progressbar(bottom)
        self.bar.pack(fill='x',pady=4)
        self.strip=TimelinePanel(root,self.jump)
        self.strip.pack(side='bottom',fill='x',padx=18,pady=(8,0))
        body=frame(root)
        body.pack(fill='both',expand=True,padx=20)
        body.grid_rowconfigure(0,weight=1)
        body.grid_columnconfigure(0,weight=4,uniform='panel')
        body.grid_columnconfigure(1,weight=6,uniform='panel')
        left,right=frame(body,PANEL),frame(body,PANEL)
        for i,p in enumerate([left,right]):p.grid(row=0,column=i,sticky='nsew',padx=5,ipadx=5)
        def heading(p,text):
            label(p,text,INK,11).pack(fill='x',padx=16,pady=(7,4))
        heading(left,'01    САНАА БА ГАРЧИГ')
        self.title=tk.Entry(left,bg=BG,fg=INK,insertbackground=INK,relief='flat',font=('Segoe UI',13))
        self.title.pack(fill='x',padx=16,ipady=8)
        self.title.insert(0,'Өглөөний кофе')
        heading(left,'02    ЗОХИОЛ    /    Нэг мөр = нэг хэсэг')
        self.text=tk.Text(left,height=4,width=25,wrap='word',undo=True,spacing3=8,bg=BG,fg=INK,insertbackground=ACCENT,padx=12,pady=12,relief='flat',font=('Segoe UI',12))
        self.text.insert('1.0','\n'.join(SAMPLE))
        self.text.pack(fill='both',expand=True,padx=16)
        heading(left,'03    МОНГОЛ ДУУ')
        row=frame(left,PANEL);row.pack(fill='x',padx=16)
        self.voice=ttk.Combobox(row,values=VOICES,state='readonly',width=21)
        self.voice.current(DEFAULT_VOICE);self.voice.pack(side='left',fill='x',expand=True)
        self.speed=ttk.Combobox(row,values=[f'{i}%' for i in range(75,131,5)],state='readonly',width=7)
        self.speed.set('100%');self.speed.pack(side='right',padx=5)
        self.info=label(left,'')
        self.info.pack(fill='x',padx=16,pady=(4,5))
        row=frame(left,PANEL);row.pack(fill='x',padx=13,pady=(0,12))
        self.musicbtn=btn(row,'+ Хөгжим',self.pick_music)
        btn(row,'×',self.clear_music)
        self.vol=tk.Scale(row,from_=0,to=40,variable=self.volume,orient='horizontal',length=110,
                bg=PANEL,fg=INK,highlightthickness=0,troughcolor=BG,activebackground=ACCENT,bd=0)
        self.vol.pack(side='right',fill='x',expand=True)
        heading(right,'04    УРЬДЧИЛЖ ХАРАХ')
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
        row=frame(right,PANEL);row.pack(fill='x',padx=14,pady=6)
        btn(row,'+ Зураг',self.pick_image)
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
        else:self.overrides[self.index]=STYLES[self.local.get()]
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
        for field in ('records','pictures','overrides'):
            data=getattr(self,field)
            setattr(self,field,{k:data[n] for k,n in enumerate(order) if n in data})
        self.text.delete('1.0','end')
        self.text.insert('1.0',chr(10).join(lines[n] for n in order))
        self.text.edit_reset()
        self.jump(i)

    def pick_image(self):
        name=fd.askopenfilename(filetypes=[('Зураг','*.jpg *.jpeg *.png *.webp')])
        if name:
            try:
                with Image.open(name) as image:image.verify()
                self.pictures[self.index]=name;self.refresh()
            except Exception:msg.showerror('Зураг','Зургийг нээж чадсангүй.')

    def detach(self):
        self.records.pop(self.index,None);self.pictures.pop(self.index,None);self.refresh()

    def pick_music(self):
        name=fd.askopenfilename(filetypes=[('Хөгжим','*.mp3 *.wav *.m4a *.ogg *.flac')])
        if name:
            self.music=name;self.musicbtn.config(text='♫ '+Path(name).stem[:12]);self.timeline_key=None;self.timeline()

    def clear_music(self):
        self.music='';self.musicbtn.config(text='+ Хөгжим');self.timeline_key=None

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
        lines=[line.strip() for line in self.text.get('1.0','end').splitlines() if line.strip()][:60]
        key=(tuple(lines),self.index,tuple(self.pictures.items()),
             tuple(self.records.items()),self.music)
        if key==self.timeline_key:return
        self.timeline_key=key
        self.strip.update(lines,self.pictures,self.records,self.music,self.index)

    def export_canvas(self):
        import licensing6
        try:licensing6.enforce()
        except (OSError,ValueError) as exc:
            msg.showerror('RAINY',str(exc))
            return
        try:
            title,lines,*_=self.values()
            name=fd.asksaveasfilename(defaultextension='.html',
                                      filetypes=[('Offline Canvas видео','*.html')])
            if not name:return
            export_canvas_html(name,title,lines)
            self.status.config(text='Canvas HTML хадгаллаа: '+Path(name).name)
        except Exception as exc:
            msg.showerror('Canvas дүрслэл',str(exc))

    def ai_scene_plan(self):
        try:
            title,lines,*_=self.values()
        except Exception as exc:
            msg.showwarning('Текст',str(exc));return
        dialog=tk.Toplevel(self.root,bg=PANEL)
        dialog.title('Локал AI дүрслэлийн төлөвлөгөө')
        dialog.geometry('680x480')
        content=tk.Text(dialog,bg=BG,fg=INK,insertbackground=ACCENT,
                        wrap='word',font=('Segoe UI',11))
        content.pack(fill='both',expand=True,padx=14,pady=12)
        content.insert('1.0','Qwen2.5 Coder өнгө, хөдөлгөөн сонгоно. Офлайн суулгацад загвар багтсан.\n'
                       'Загвар ажиллахгүй бол түлхүүр үгээр дүрслэл сонгоно.\n\n')
        def run_plan():
            try:
                scenes=local_plan(title,lines)
                source='Локал Qwen2.5 Coder'
            except Exception:
                scenes=heuristic_plan(title,lines)
                source='Дүрмийн хөдөлгүүр (AI холбогдоогүй)'
            content.after(0,lambda:show(scenes,source))
        def show(scenes,source):
            content.delete('1.0','end')
            content.insert('1.0',source+'\n\n'+json.dumps(scenes,ensure_ascii=False,indent=2))
            self.ai_plan=scenes
        def save_html():
            if not hasattr(self,'ai_plan'):
                msg.showwarning('Дүрслэл','Эхлээд төлөвлөгөө үүсгэнэ үү.',parent=dialog);return
            name=fd.asksaveasfilename(defaultextension='.html',
                                      filetypes=[('Canvas видео','*.html')],parent=dialog)
            if name:
                export_canvas_html(name,title,lines,self.ai_plan)
                self.status.config(text='AI Canvas HTML хадгаллаа: '+Path(name).name)
        actions=tk.Frame(dialog,bg=PANEL);actions.pack(fill='x',padx=14,pady=12)
        tk.Button(actions,text='Canvas HTML хадгалах',command=save_html,bg=ACCENT,
                  fg=BG,relief='flat',padx=12,pady=8).pack(side='right')
        tk.Button(actions,text='Төлөвлөгөө үүсгэх',command=lambda:threading.Thread(
            target=run_plan,daemon=True).start(),bg='#233853',fg=INK,
            relief='flat',padx=12,pady=8).pack(side='left')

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
        return title,check_lines(self.text.get('1.0','end')),STYLES[self.style.get()],self.voice.current(),int(self.speed.get()[:-1])

    def refresh(self):
        self.pending=None
        self.info.config(text={0:'Дотоод энгийн дуу',1:'Текстийг Microsoft руу илгээнэ.',2:'Текстийг Microsoft руу илгээнэ.',3:'Хэсэг бүрд бичлэг сонгоно.'}.get(self.voice.current(),'VITS   •   Интернэтгүй монгол дуу'))
        try:
            title,lines,style,*_=self.values()
            i=self.index=min(max(0,self.index),len(lines)-1)
            style=self.overrides.get(i,style)
            self.local.set(next((k for k,v in STYLES.items() if v==self.overrides.get(i)),'Нийтлэг'))
            self.timeline()
            self.count.config(text=f'{i+1} / {len(lines)}')
            self.file.config(text=Path(self.pictures.get(i) or self.records.get(i,'')).name[:18] or 'Автомат')
            size=FORMATS[self.format.get()]
            key=(title,lines,i,style,size,self.pictures.get(i))
            if getattr(self,'frame_key',None)!=key:
                self.draw=compose(title,lines,i,style,size,self.pictures.get(i));self.frame_key=key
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
            self.voice.current(3);self.refresh()

    def replace(self,title,text,voice=DEFAULT_VOICE,speed=100,style='Автомат',records=None,pictures=None,music='',volume=14,aspect=None,overrides=None,transition=12):
        self.overrides=overrides or {};self.thumbs.clear();self.timeline_key=None
        self.fade.set(next(k for k,v in FADES.items() if v==transition))
        self.title.delete(0,'end');self.title.insert(0,title)
        self.text.delete('1.0','end');self.text.insert('1.0',text);self.text.edit_reset()
        self.records=records or {}
        self.pictures=pictures or {}
        self.clear_music();self.volume.set(volume)
        if music:self.music=music;self.musicbtn.config(text='♫ '+Path(music).stem[:12])
        self.format.set(aspect if aspect in FORMATS else next(iter(FORMATS)))
        self.index=0
        self.voice.current(voice);self.speed.set(f'{speed}%');self.style.set(style);self.refresh();self.saved=self.snapshot()

    def snapshot(self):
        data=dict(title=self.title.get(),text=self.text.get('1.0','end-1c'),voice=self.voice.current(),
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
        hint(0,'01    Санаа буюу видеоны гарчиг')
        idea=tk.Entry(box,bg=BG,fg=INK,insertbackground=ACCENT,font=('Segoe UI',13),relief='flat')
        idea.grid(row=1,column=0,sticky='ew',padx=20,ipady=7)
        hint(2,'02    Ярих текстээ бүтнээр нь оруулна уу')
        script=tk.Text(box,width=56,height=9,wrap='word',undo=True,bg=BG,fg=INK,
                       insertbackground=ACCENT,font=('Segoe UI',12),padx=10,pady=10,relief='flat')
        script.grid(row=3,column=0,sticky='nsew',padx=20)
        voice=self.voice.current()
        if voice==3:voice=DEFAULT_VOICE
        opts=tk.Frame(box,bg=PANEL)
        opts.grid(row=4,column=0,sticky='ew',padx=20,pady=12)
        ratio=ttk.Combobox(opts,values=list(FORMATS),state='readonly',width=20)
        ratio.set(self.format.get());ratio.pack(side='right')
        voices=ttk.Combobox(opts,values=[v for j,v in enumerate(VOICES) if j!=3],state='readonly',width=26)
        voices.set(VOICES[voice]);voices.pack(side='left')
        bar=tk.Frame(box,bg=PANEL)
        bar.grid(row=5,column=0,sticky='ew',padx=20,pady=16)
        def create(export):
            try:title,text,modes=storyboard(idea.get(),script.get('1.0','end-1c'))
            except ValueError as exc:
                msg.showwarning('Текст',str(exc),parent=box)
                return
            if not self.leave():return
            speaker=VOICES.index(voices.get())
            aspect=ratio.get()
            box.destroy()
            self.replace(title,text,voice=speaker,speed=int(self.speed.get()[:-1]),
                         aspect=aspect,overrides=modes,transition=FADES[self.fade.get()])
            self.saved=None
            if export:self.run(False)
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
        name=fd.askopenfilename(filetypes=[('Төсөл эсвэл текст','*.rainy *.txt')])
        if not name or not self.leave():return
        try:
            raw=Path(name).read_text(encoding='utf-8-sig')
            if name.lower().endswith('.txt'):self.replace(*storyboard(Path(name).stem[:80],raw)[:2]);return
            data=json.loads(raw)
            if data['style'] not in STYLES:data['style']='Автомат'
            if data['voice'] not in range(len(VOICES)) or data['speed'] not in range(75,131,5):raise ValueError()
            data['records']={int(i):v for i,v in data['records'].items() if Path(v).drive and not str(v).startswith(('\\\\','//'))}
            def local(v):return isinstance(v,str) and len(v)>3 and v[1:3] in (':/',':'+chr(92)) and v[0].isalpha()
            data['pictures']={int(i):v for i,v in data.get('pictures',{}).items() if local(v)}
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
        for box in (self.voice,self.style,self.speed,self.format,self.local,self.fade):box.config(state='disabled' if busy else 'readonly')
        self.cancel.config(state='normal' if busy else 'disabled')

    def run(self,listen,wavonly=False):
        import licensing6
        try:licensing6.enforce()
        except (OSError,ValueError) as exc:
            msg.showerror('RAINY',str(exc))
            return
        if self.playing:self.toggle()
        self.refresh()
        try:title,lines,style,voice,speed=self.values()
        except ValueError as e:msg.showwarning('Тайлбар',str(e));return
        i=self.index
        if voice in [1,2] and not self.online_ok:
            if not msg.askyesno('Онлайн дуу','Дуу үүсгэхээр тайлбарыг Microsoft руу илгээнэ. Энэ удаагийн ажиллагаанд зөвшөөрөх үү?'):return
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
            if any(Path(f).resolve() in [target.resolve(),*(p.resolve() for p in related)] for f in [*records.values(),self.music] if f):
                msg.showwarning('Файл','Эх бичлэгээ дарж хадгалахгүйгээр өөр нэр сонгоно уу.');return
            if any(p.exists() and p!=target for p in related) and not msg.askyesno('Хадгалах','Ижил нэртэй WAV эсвэл SRT файлыг солих уу?'):return
        winsound.PlaySound(None,0)
        self.state(True);self.stop.clear();self.bar['value']=0
        self.status.config(text='Монгол дуу үүсгэж байна…')
        params=dict(overrides=self.overrides.copy(),transition=FADES[self.fade.get()],size=FORMATS[self.format.get()],pictures=self.pictures.copy(),music=self.music,volume=self.volume.get())
        def task():
            try:
                if listen:
                    path=audio(Path(self.temp.name),i,lines[i],voice,speed,records.get(i,''))
                    if self.stop.is_set():raise InterruptedError()
                    self.events.put(('sound',path))
                else:
                    render(target,title,lines,style,voice,speed,records,lambda v:self.events.put(('progress',v)),self.stop.is_set,**params)
                    self.events.put(('video',target))
            except InterruptedError:self.events.put(('stop',None))
            except Exception as e:self.events.put(('error',str(e)))
        threading.Thread(target=task,daemon=True).start()

    def poll(self):
        while not self.events.empty():
            tag,v=self.events.get()
            if tag=='progress':
                self.bar['value']=v;self.status.config(text=('Дуу боловсруулж байна' if v<=24 else 'Дүрс боловсруулж байна')+f'   {int(v)}%');continue
            self.state(False)
            self.status.config(text={'video':'Экспорт дууслаа.','sound':'Урьдчилж сонсох','stop':'Цуцлагдлаа.','error':'Алдаа гарлаа.'}[tag])
            if tag=='video':
                self.last=v
                self.status.config(text='Хадгалсан   •   '+v.name[:34])
            if tag=='sound':winsound.PlaySound(str(v),winsound.SND_FILENAME|winsound.SND_ASYNC)
            if tag=='error':msg.showerror('Дуу, дүрс боловсруулах',v[:450])
        self.root.after(100,self.poll)

    def close(self):
        if self.busy:self.stop.set();return
        if self.leave():
            winsound.PlaySound(None,0);self.temp.cleanup();self.root.destroy()

if __name__=='__main__':
    import licensing6
    licensing6.startup()
    if '--mcp-render' in sys.argv:
        import rainy_mcp
        rainy_mcp.render_job(sys.argv[-1])
        sys.exit(0)
    if '--window-test' in sys.argv:
        try:
            from native_window import launch
            launch(True)
        except Exception:
            Path('window-error.txt').write_text(traceback.format_exc(),encoding='utf8')
            sys.exit(1)
        sys.exit(0)
    if '--offline-test' in sys.argv:
        try:
            import verify_runtime
            verify_runtime.verify(Path('samples/engines').resolve())
        except Exception:
            Path('offline-failure.txt').write_text(traceback.format_exc(),encoding='utf8')
            sys.exit(1)
        sys.exit(0)
    if '--self-test' in sys.argv:
        try:
            assert storyboard('Кофе','Шинэ амт. 20% хямдрал!')[1].splitlines()==['Шинэ амт.','20% хямдрал!']
            root=tk.Tk();app=Studio(root);root.update();app.refresh()
            assert app.img.width()>80
            from engine import CHIMEGE
            assert DEFAULT_VOICE==70 and len(VOICES)==91
            assert len(VOICES[4:82])==78 and set(CHIMEGE)==set(range(82,91))
            assert all(VOICES[i].startswith("Чимэгэ") for i in CHIMEGE)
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
            root.destroy()
            import asyncio, workspace
            asyncio.run(workspace.run_editor(test=True))
            render('sample.mp4','Өглөөний кофе',SAMPLE,'auto',DEFAULT_VOICE,100,{},
                   canvas_plan=heuristic_plan('Өглөөний кофе',SAMPLE))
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
        if '--classic' not in sys.argv:
            try:
                from native_window import launch
                launch()
                sys.exit(0)
            except Exception as exc:
                log=Path(os.getenv('LOCALAPPDATA',tempfile.gettempdir()))/'RainyExplain'
                log.mkdir(parents=True,exist_ok=True)
                (log/'startup.log').write_text(traceback.format_exc(),encoding='utf8')
                msg.showwarning('RAINY EXPLAIN','Шинэ засварлагчийг нээж чадсангүй. Хуучин горимд шилжинэ.\n'+str(exc)[:240])
        root=tk.Tk();Studio(root);root.mainloop()
