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
    win=tk.Toplevel(app.root)
    win.title('Вектор зураг зохиох')
    win.transient(app.root)
    win.grab_set()
    body=ttk.Frame(win,padding=18)
    body.pack(fill='both',expand=True)
    ttk.Label(body,text='Зурах зүйлээ тайлбарлана уу').pack(anchor='w')
    idea=ttk.Entry(body,width=53)
    lines=[x for x in app.text.get('1.0','end').splitlines() if x.strip()]
    idea.insert(0,lines[app.index] if app.index<len(lines) else app.title.get())
    idea.pack(fill='x',pady=6)
    preview=ttk.Label(body,anchor='center')
    preview.pack(fill='both',expand=True)
    bar=ttk.Frame(body)
    bar.pack(pady=8)
    model=ttk.Entry(bar,width=16)
    model.insert(0,'qwen3:4b')
    model.pack(side='right')
    def show(data):
        image=vector_art.animation(data,(320,320),4)(.35)
        preview.photo=ImageTk.PhotoImage(image)
        preview.configure(image=preview.photo)
        preview.data=data
    def local():
        text=idea.get()
        name=model.get().strip()
        submit(win,app.proxy_pool,button,lambda:vector_art.local_svg(text,name),show)
    def quick():
        show(vector_art.illustration(idea.get(),app.theme[2] if app.theme else '#63edcf'))
    def save():
        dest=filedialog.asksaveasfilename(parent=win,filetypes=[('SVG','*.svg')],defaultextension='.svg')
        if not dest:return
        if Path(dest).suffix.lower()!='.svg':return messagebox.showerror('SVG','SVG өргөтгөл сонгоно уу.',parent=win)
        try:Path(dest).write_text(preview.data,encoding='utf8')
        except OSError as exc:return messagebox.showerror('SVG',str(exc),parent=win)
        app.pictures[app.index]=dest
        app.frame_key=app.timeline_key=None
        app.thumbs.pop(app.index,None)
        win.destroy()
        app.refresh()
    ttk.Button(bar,text='Сэдвээр үүсгэх',command=quick).pack(side='left')
    button=ttk.Button(bar,text='Ollama-аар зурах',command=local)
    button.pack(side='left',padx=6)
    ttk.Button(body,text='SVG хадгалж үзэгдэлд оруулах',style='Accent.TButton',command=save).pack(fill='x')
    quick()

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
