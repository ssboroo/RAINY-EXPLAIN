"""RAINY Video Studio for Windows x64."""
import json, os, sys, subprocess, tempfile, threading, queue, traceback
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog as fd, messagebox as msg
from PIL import ImageTk, Image
from demo import WATER
from engine import VOICES,STYLES,render,audio,scene,check_lines,encoder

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
BG='#0b1425'
PANEL='#14233b'
ACCENT='#6ee5cb'

class Studio:
    def __init__(self,root):
        self.root=root
        root.title('RAINY Video Studio  •  Монгол дуу оруулалт')
        root.configure(bg=BG)
        root.geometry('1120x730')
        root.minsize(880,620)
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
                       activebackground='#a2f7e6',activeforeground=BG,relief='flat',bd=0,padx=12,pady=8,cursor='hand2')
            b.pack(side=side,padx=3)
            self.buttons.append(b)
            return b
        top=frame(root)
        top.pack(fill='x',padx=20,pady=14)
        label(top,'RAINY  /  VIDEO STUDIO',ACCENT,15).pack(side='left')
        btn(top,'Төсөл хадгалах',self.save,side='right')
        btn(top,'Нээх',self.load,side='right')
        btn(top,'Шинэ',self.new,side='right')
        bottom=frame(root)
        bottom.pack(side='bottom',fill='x',padx=20,pady=15)
        self.cancel=btn(bottom,'Цуцлах',self.stop.set,side='right')
        self.buttons.remove(self.cancel)
        self.cancel.configure(state='disabled')
        btn(bottom,'MP4 + SRT гаргах',lambda:self.run(False),True,'right')
        btn(bottom,'Файл нээх',self.open_output,side='right')
        self.status=label(bottom,'Бэлэн   ·   1920 × 1080   /   24 кадр/сек',ACCENT)
        self.status.pack(fill='x')
        self.bar=ttk.Progressbar(bottom)
        self.bar.pack(fill='x',pady=4)
        body=frame(root)
        body.pack(fill='both',expand=True,padx=20)
        body.grid_rowconfigure(0,weight=1)
        for i in range(2):body.grid_columnconfigure(i,weight=1,uniform='panel')
        left,right=frame(body,PANEL),frame(body,PANEL)
        for i,p in enumerate([left,right]):p.grid(row=0,column=i,sticky='nsew',padx=5,ipadx=5)
        def heading(p,text):
            label(p,text,INK,11).pack(fill='x',padx=16,pady=(12,5))
        heading(left,'01   Видеоны гарчиг')
        self.title=tk.Entry(left,bg=BG,fg=INK,insertbackground=INK,relief='flat',font=('Segoe UI',13))
        self.title.pack(fill='x',padx=16,ipady=8)
        self.title.insert(0,'Усны эргэлт')
        heading(left,'02   Тайлбар   ·   Нэг мөр = нэг хэсэг')
        self.text=tk.Text(left,height=7,width=25,wrap='word',undo=True,spacing3=8,bg=BG,fg=INK,insertbackground=ACCENT,padx=12,pady=12,relief='flat',font=('Segoe UI',12))
        self.text.insert('1.0','\n'.join(WATER))
        self.text.pack(fill='both',expand=True,padx=16)
        heading(left,'03   Дуу оруулалт')
        row=frame(left,PANEL);row.pack(fill='x',padx=16)
        self.voice=ttk.Combobox(row,values=VOICES,state='readonly',width=21)
        self.voice.current(0);self.voice.pack(side='left',fill='x',expand=True)
        self.speed=ttk.Combobox(row,values=[f'{i}%' for i in range(75,131,5)],state='readonly',width=7)
        self.speed.set('100%');self.speed.pack(side='right',padx=5)
        self.info=label(left,'')
        self.info.pack(fill='x',padx=16,pady=(7,13))
        heading(right,'04   Дүрслэл')
        self.style=ttk.Combobox(right,values=list(STYLES),state='readonly')
        self.style.current(0);self.style.pack(fill='x',padx=16)
        box=frame(right,BG)
        box.pack(fill='both',expand=True,padx=16,pady=10)
        self.preview=tk.Label(box,bg=BG,fg=INK)
        self.preview.place(relwidth=1,relheight=1)
        row=frame(right,PANEL);row.pack(fill='x',padx=14)
        btn(row,'‹',lambda:self.step(-1))
        self.count=label(row,'',INK);self.count.pack(side='left',padx=10)
        btn(row,'›',lambda:self.step(1))
        btn(row,'Сонсох',lambda:self.run(True),side='right')
        row=frame(right,PANEL);row.pack(fill='x',padx=14,pady=12)
        btn(row,'Бичлэг сонгох',self.attach)
        self.file=label(row,'');self.file.pack(side='left',padx=5)
        self.index=0
        for obj,event in [(self.text,'<KeyRelease>'),(self.text,'<ButtonRelease-1>'),(self.title,'<KeyRelease>'),
                          (self.style,'<<ComboboxSelected>>'),(self.voice,'<<ComboboxSelected>>'),(self.preview,'<Configure>')]:
            obj.bind(event,self.schedule)
        root.protocol('WM_DELETE_WINDOW',self.close)
        self.schedule()
        root.after(100,self.poll)

    def schedule(self,event=None):
        if event and event.widget is self.text:
            self.index=max(0,len([s for s in self.text.get('1.0','insert lineend').splitlines() if s.strip()])-1)
        if self.pending:self.root.after_cancel(self.pending)
        self.pending=self.root.after(180,self.refresh)

    def step(self,n):
        self.index+=n
        self.refresh()

    def values(self):
        title=self.title.get().strip()
        if not 1<=len(title)<=80:raise ValueError('Гарчигт 1–80 тэмдэгт бичнэ үү.')
        return title,check_lines(self.text.get('1.0','end')),STYLES[self.style.get()],self.voice.current(),int(self.speed.get()[:-1])

    def refresh(self):
        self.pending=None
        self.info.config(text=['Интернэтгүй ажиллана.','Текстийг Microsoft руу илгээнэ.','Текстийг Microsoft руу илгээнэ.','Хэсэг бүрд 80 секунд хүртэлх бичлэг сонгоно.'][self.voice.current()])
        try:
            title,lines,style,*_=self.values()
            i=self.index=min(max(0,self.index),len(lines)-1)
            self.count.config(text=f'{i+1} / {len(lines)}')
            self.file.config(text=Path(self.records.get(i,'')).name[:24] or 'Бичлэггүй')
            pic=scene(title,lines,i,style)(.78,1)
            pic.thumbnail((max(80,self.preview.winfo_width()-4),max(45,self.preview.winfo_height()-4)),Image.Resampling.LANCZOS)
            self.img=ImageTk.PhotoImage(pic)
            self.preview.config(image=self.img,text='')
        except Exception as e:self.preview.config(image='',text=str(e),wraplength=320)

    def attach(self):
        self.refresh()
        name=fd.askopenfilename(filetypes=[('Дуу','*.mp3 *.wav *.m4a *.ogg *.flac')])
        if name:
            self.records[self.index]=name
            self.voice.current(3);self.refresh()

    def replace(self,title,text,voice=0,speed=100,style='Автомат',records=None):
        self.title.delete(0,'end');self.title.insert(0,title)
        self.text.delete('1.0','end');self.text.insert('1.0',text);self.text.edit_reset()
        self.records=records or {}
        self.index=0
        self.voice.current(voice);self.speed.set(f'{speed}%');self.style.set(style);self.refresh()

    def new(self):
        if msg.askyesno('Шинэ төсөл','Одоогийн засварыг хааж шинэ төсөл эхлэх үү?'):self.replace('Миний видео','')

    def save(self):
        name=fd.asksaveasfilename(defaultextension='.rainy',filetypes=[('RAINY','*.rainy')])
        if name:
            try:
                data=dict(title=self.title.get(),text=self.text.get('1.0','end-1c'),voice=self.voice.current(),
                          speed=int(self.speed.get()[:-1]),style=self.style.get(),records=self.records)
                Path(name).write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
                self.status.config(text='Төсөл хадгалагдлаа.')
            except Exception as e:msg.showerror('Хадгалах',str(e))

    def load(self):
        name=fd.askopenfilename(filetypes=[('Төсөл эсвэл текст','*.rainy *.txt')])
        if not name:return
        try:
            raw=Path(name).read_text(encoding='utf-8-sig')
            if name.lower().endswith('.txt'):self.replace(Path(name).stem,raw);return
            data=json.loads(raw)
            if data['style'] not in STYLES or data['voice'] not in range(4) or data['speed'] not in range(75,131,5):raise ValueError()
            data['records']={int(i):v for i,v in data['records'].items() if Path(v).drive and not str(v).startswith(('\\\\','//'))}
            self.replace(**data)
        except Exception:msg.showerror('Нээх','Төслийн файл эсвэл UTF-8 текст сонгоно уу.')

    def open_output(self):
        if self.last and self.last.is_file():os.startfile(self.last)
        else:msg.showinfo('Видео','Эхлээд видеогоо гаргана уу.')

    def state(self,busy):
        self.busy=busy
        for b in self.buttons+[self.text,self.title]:b.config(state='disabled' if busy else 'normal')
        for box in (self.voice,self.style,self.speed):box.config(state='disabled' if busy else 'readonly')
        self.cancel.config(state='normal' if busy else 'disabled')

    def run(self,listen):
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
            name=fd.asksaveasfilename(defaultextension='.mp4',filetypes=[('Видео','*.mp4')])
            if not name:return
            target=Path(name)
            if target.suffix.lower()!='.mp4':msg.showwarning('Файл','MP4 өргөтгөл сонгоно уу.');return
            if target.with_suffix('.srt').exists() and not msg.askyesno('Хадмал','Өмнөх SRT файлыг солих уу?'):return
        winsound.PlaySound(None,0)
        self.state(True);self.stop.clear();self.bar['value']=0
        self.status.config(text='Монгол дуу үүсгэж байна…')
        def task():
            try:
                if listen:
                    path=audio(Path(self.temp.name),i,lines[i],voice,speed,records.get(i,''))
                    if self.stop.is_set():raise InterruptedError()
                    self.events.put(('sound',path))
                else:
                    render(target,title,lines,style,voice,speed,records,lambda v:self.events.put(('progress',v)),self.stop.is_set)
                    self.events.put(('video',target))
            except InterruptedError:self.events.put(('stop',None))
            except Exception as e:self.events.put(('error',str(e)))
        threading.Thread(target=task,daemon=True).start()

    def poll(self):
        while not self.events.empty():
            tag,v=self.events.get()
            if tag=='progress':
                self.bar['value']=v;self.status.config(text=f'Видео боловсруулж байна   {int(v)}%');continue
            self.state(False)
            self.status.config(text={'video':'MP4 болон SRT хадгалагдлаа.','sound':'Урьдчилж сонсох','stop':'Цуцлагдлаа.','error':'Алдаа гарлаа.'}[tag])
            if tag=='video':self.last=v
            if tag=='sound':winsound.PlaySound(str(v),winsound.SND_FILENAME|winsound.SND_ASYNC)
            if tag=='error':msg.showerror('Дуу, дүрс боловсруулах',v[:450])
        self.root.after(100,self.poll)

    def close(self):
        if self.busy:self.stop.set();return
        winsound.PlaySound(None,0);self.temp.cleanup();self.root.destroy()

if __name__=='__main__':
    if '--self-test' in sys.argv:
        try:
            root=tk.Tk();app=Studio(root);root.update();app.refresh()
            assert app.img.width()>80
            root.destroy()
            render('sample.mp4','Усны эргэлт',['Нарны дулаанаар ус ууршина.','Уур хөрөхөд үүл үүснэ.'],'auto',0,100,{})
            subprocess.run([encoder(),'-v','error','-i','sample.mp4','-map','0:v','-map','0:a','-f','null','-'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            assert Path('sample.srt').stat().st_size>50
            Path('passed.txt').write_text('ok')
        except Exception:
            Path('failure.txt').write_text(traceback.format_exc(),encoding='utf8')
            sys.exit(1)
    else:
        root=tk.Tk();Studio(root);root.mainloop()
