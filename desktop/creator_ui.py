"""Non-blocking writing and illustration tools. Local AI is always opt-in."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from PIL import ImageTk
import creative,vector_art

def submit(window,pool,button,job,done):
    caption=button['text']
    button.configure(state='disabled',text='Боловсруулж байна…')
    future=pool.submit(job)
    def poll():
        if not future.done():
            window.after(150,poll)
            return
        button.configure(state='normal',text=caption)
        try:done(future.result())
        except Exception as exc:
            messagebox.showerror('Үүсгэх','Загвар, өгөгдлөө шалгана уу.\n'+str(exc)[:220],parent=window)
    poll()

def script_button(parent,box,idea,script,model,pool):
    def generate():
        title=idea.get().strip()
        name=model.get().strip()
        if not title:return messagebox.showinfo('Зохиол','Санаагаа оруулна уу.',parent=box)
        def done(text):
            if script.get('1.0','end-1c').strip() and not messagebox.askyesno('Зохиол','Одоогийн текстийг шинэ нооргоор солих уу?',parent=box):return
            script.delete('1.0','end')
            script.insert('1.0',text)
        submit(box,pool,button,lambda:creative.write_script(title,name),done)
    button=ttk.Button(parent,text='Ноорог · Ollama',command=generate)
    button.pack(side='left',padx=6)

def vector_dialog(app):
    import object_ai as ai
    from world import scene3d
    from PIL import Image
    win=tk.Toplevel(app.root)
    win.title('Дүрс зохиох  ·  SVG / 3D')
    win.transient(app.root)
    win.grab_set()
    body=ttk.Frame(win,padding=16)
    body.pack(fill='both',expand=True)
    ttk.Label(body,text='Юу дүрслэх вэ?',font=('Segoe UI',14,'bold')).pack(anchor='w')
    idea=ttk.Entry(body,width=58)
    lines=[x for x in app.text.get('1.0','end').splitlines() if x.strip()]
    idea.insert(0,lines[app.index] if app.index<len(lines) else app.title.get())
    idea.pack(fill='x',pady=7)
    controls=ttk.Frame(body)
    controls.pack(fill='x')
    kind=ttk.Combobox(controls,state='readonly',values=['Автомат',*ai.LABELS],width=18)
    kind.current(0)
    kind.pack(side='left')
    preview=ttk.Label(body,anchor='center')
    preview.pack(pady=9)
    status=ttk.Label(body,text='Зүүн талд SVG, баруун талд 3D дүрс харагдана.')
    status.pack()
    actions=ttk.Frame(body)
    actions.pack(pady=8)
    state={'variant':0}
    def show(result):
        name,data,spec,image=result
        state.update(data=data,spec=spec)
        preview.photo=ImageTk.PhotoImage(image)
        preview.configure(image=preview.photo)
        status.configure(text=name+('    ·    SVG     /     3D' if spec else '    ·    SVG'))
        save_svg.configure(state='normal')
        for b in (save_model,insert):b.configure(state='normal' if spec else 'disabled')
    def build():
        text=idea.get().strip()
        choice=kind.get()
        number=state['variant']
        state['variant']+=1
        def job():
            label,spec=ai.generate(text,number,choice)
            data=ai.svg(spec)
            image=Image.new('RGB',(500,230),'#182336')
            art=vector_art.animation(data,(224,224),4)(0)
            image.paste(art,(10,3),art)
            frame=scene3d(text,[text],0,(504,460),spec)(.81)
            image.paste(frame.resize((252,230),Image.Resampling.LANCZOS),(248,0))
            return label,data,spec,image
        submit(win,app.proxy_pool,button,job,show)
    def apply(path=None):
        i=app.index
        if path:
            app.pictures[i]=path
            app.overrides[i]='vector'
        else:
            app.worlds[i]=state['spec']
            app.pictures.pop(i,None)
            app.overrides[i]='world'
        app.frame_key=app.timeline_key=None
        app.thumbs.pop(i,None)
        win.destroy()
        app.refresh()
    def save(ext):
        path=filedialog.asksaveasfilename(parent=win,filetypes=[(ext.upper(),'*.'+ext)],defaultextension='.'+ext)
        if not path:return
        try:
            if Path(path).suffix.lower()!='.'+ext:raise ValueError('Файлын өргөтгөл буруу байна.')
            if ext=='glb':Path(path).write_bytes(ai.glb(state['spec']))
            else:
                Path(path).write_text(state['data'],encoding='utf8')
                apply(path)
        except (OSError,ValueError) as exc:messagebox.showerror('Хадгалах',str(exc),parent=win)
    button=ttk.Button(controls,text='Дотоод AI · Үүсгэх',style='Accent.TButton',command=build)
    button.pack(side='right')
    save_svg=ttk.Button(actions,text='SVG хадгалж оруулах',command=lambda:save('svg'),state='disabled')
    save_model=ttk.Button(actions,text='GLB хадгалах',command=lambda:save('glb'),state='disabled')
    insert=ttk.Button(actions,text='3D оруулах',command=apply,state='disabled',style='Accent.TButton')
    for b in (save_svg,save_model,insert):b.pack(side='left',padx=4)
    bar=ttk.Frame(body)
    bar.pack(fill='x',pady=5)
    model=ttk.Entry(bar,width=15)
    model.insert(0,'qwen3:4b')
    model.pack(side='right')
    def single(data):
        show(('Вектор',data,None,vector_art.animation(data,(230,230),4)(.35)))
    def local():
        text,name=idea.get(),model.get().strip()
        submit(win,app.proxy_pool,other,lambda:vector_art.local_svg(text,name),single)
    def quick():
        single(vector_art.illustration(idea.get(),app.theme[2] if app.theme else '#63edcf'))
    ttk.Button(bar,text='Сэдвийн SVG',command=quick).pack(side='left')
    other=ttk.Button(bar,text='SVG · Ollama',command=local)
    other.pack(side='right',padx=6)
    if idea.get().strip():build()

def voices(app):
    import voice_clone
    from engine import encoder,DEFAULT_VOICE,VOICES
    from languages import ONLINE
    from tkinter import simpledialog
    win=tk.Toplevel(app.root)
    win.title('Миний хоолой')
    win.transient(app.root)
    win.grab_set()
    panel=ttk.Frame(win,padding=20)
    panel.pack(fill='both',expand=True)
    ttk.Label(panel,text='Миний хоолой',font=('Segoe UI',16,'bold')).pack(anchor='w')
    ttk.Label(panel,text='Нэг хүний 5–30 секундийн цэвэр яриа сонгоно уу. Хоолойн онцлогийг энэ компьютерт хадгална. Эх бичлэгийг хуулж хадгалахгүй.',wraplength=455).pack(pady=9)
    items=tk.Listbox(panel,bg='#101925',fg='#ffffff',bd=0,highlightthickness=0,height=6,selectbackground='#196765',exportselection=False)
    items.pack(fill='x')
    keys=[]
    def refresh(selected):
        keys.clear()
        items.delete(0,'end')
        keys.append(None);items.insert('end','  Үндсэн дуугаар унших')
        for key,name in voice_clone.listing().items():
            keys.append(key);items.insert('end','  '+name)
        items.selection_set(keys.index(selected) if selected in keys else 0)
    refresh(app.profile)
    def choose():
        if not items.curselection():return
        app.profile=keys[items.curselection()[0]]
        if app.profile and (app.values_voice() in ONLINE or app.values_voice()==3):app.voice.set(VOICES[DEFAULT_VOICE])
        win.destroy()
        app.refresh()
    def add():
        path=filedialog.askopenfilename(parent=win,filetypes=[('Дуу','*.wav *.mp3 *.m4a *.ogg *.flac *.mp4')])
        if not path:return
        name=simpledialog.askstring('Миний хоолой','Хоолойн нэр',parent=win)
        if not name:return
        if not messagebox.askyesno('Хоолой хадгалах','Та өөрийн эсвэл ашиглах зөвшөөрөлтэй бичлэг сонгосон уу?',parent=win):return
        submit(win,app.proxy_pool,button,lambda:voice_clone.create(name,path,encoder()),refresh)
    def remove():
        if not items.curselection():return
        key=keys[items.curselection()[0]]
        if key and messagebox.askyesno('Устгах','Хадгалсан хоолойг энэ компьютероос устгах уу?',parent=win):
            voice_clone.location(key).unlink(missing_ok=True)
            if app.profile==key:app.profile=None;app.refresh()
            refresh(app.profile)
    row=ttk.Frame(panel);row.pack(fill='x',pady=12)
    button=ttk.Button(row,text='Бичлэг нэмэх',command=add)
    button.pack(side='left')
    ttk.Button(row,text='Устгах',command=remove).pack(side='left',padx=6)
    ttk.Button(row,text='Сонгох',command=choose,style='Accent.TButton').pack(side='right')
    ttk.Label(panel,text='Сонгосны дараа «Сонсох» товчоор шинэ текстээ туршина. Үндсэн дууны хэл, уншлагын хэмнэл хадгалагдана.',wraplength=455).pack(anchor='w')
