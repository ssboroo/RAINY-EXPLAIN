"""Visual template picker and reusable project design editor."""
import tkinter as tk
from tkinter import ttk,colorchooser,filedialog,messagebox
from PIL import ImageTk
from frames import STYLES,FORMATS,compose
from themes import THEMES,PATTERNS,recommendations,save_template,load_template

def open_design(app,fades):
    if app.playing:app.toggle()
    window=tk.Toplevel(app.root,bg='#15191f')
    window.title('Загварын сан   /   Өөрийн загвар')
    window.transient(app.root)
    window.grab_set()
    panel=ttk.Frame(window,padding=14)
    panel.pack(fill='both',expand=True)
    title=app.title.get().strip() or 'Миний видео'
    lines=[s.strip() for s in app.text.get('1.0','end').splitlines() if s.strip()] or [title]
    i=min(app.index,len(lines)-1)
    names=recommendations(title,' '.join(lines))
    ttk.Label(panel,text='Санал болгох загварууд',font=('Segoe UI',12,'bold')).grid(row=0,column=0,columnspan=3,sticky='w')
    selected=list(app.theme or THEMES[names[0]])
    layout=ttk.Combobox(panel,values=list(STYLES),width=16,state='readonly')
    layout.set(app.style.get())
    aspect=ttk.Combobox(panel,values=list(FORMATS),width=18,state='readonly')
    aspect.set(app.format.get())
    fade=ttk.Combobox(panel,values=list(fades),width=10,state='readonly')
    fade.set(app.fade.get())
    pattern=ttk.Combobox(panel,values=['Цэвэр','Тор','Цагираг','Багана','Долгион','Ташуу'],width=10,state='readonly')
    pattern.current(PATTERNS.index(selected[3]))
    preview=ttk.Label(panel,anchor='center')
    preview.grid(row=1,column=3,rowspan=4,padx=10)
    controls=ttk.Frame(panel)
    controls.grid(row=5,column=0,columnspan=4,pady=8)
    colors=[]
    def refresh(event=None):
        selected[3]=PATTERNS[pattern.current()]
        for j,button in enumerate(colors):button.configure(bg=selected[j])
        im=compose(title,lines,i,STYLES[layout.get()],FORMATS[aspect.get()],theme=selected)(.67,1)
        im.thumbnail((342,318))
        preview.img=ImageTk.PhotoImage(im)
        preview.configure(image=preview.img)
    def select(name):
        selected[:]=THEMES[name]
        pattern.current(PATTERNS.index(selected[3]))
        refresh()
    for j,name in enumerate(names):
        im=compose(title,lines,i,'auto',(1920,1080),theme=THEMES[name])(.62,1)
        im.thumbnail((125,70))
        card=ttk.Button(panel,text=name,compound='top',command=lambda n=name:select(n))
        card.img=ImageTk.PhotoImage(im)
        card.configure(image=card.img)
        card.grid(row=1+j//3,column=j%3,padx=3,pady=3)
    def pick(j):
        color=colorchooser.askcolor(selected[j],parent=window)[1]
        if color:
            selected[j]=color
            refresh()
    for j,name in enumerate(['Суурь','Уусгалт','Тодруулга']):
        button=tk.Button(controls,text=name,command=lambda k=j:pick(k),relief='flat',
                         fg='#fff' if j<2 else '#111',padx=7,pady=5)
        button.pack(side='left',padx=3)
        colors.append(button)
    for j,widget in enumerate((layout,aspect,fade,pattern)):
        widget.grid(row=6,column=j,padx=3,sticky='ew')
        widget.bind('<<ComboboxSelected>>',refresh)
    def save():
        path=filedialog.asksaveasfilename(parent=window,defaultextension='.rainytheme',filetypes=[('RAINY','*.rainytheme')])
        if path:
            try:save_template(path,dict(theme=selected,style=layout.get(),aspect=aspect.get(),transition=fades[fade.get()]))
            except (ValueError,OSError) as e:messagebox.showerror('Хадгалах',str(e),parent=window)
    def load():
        path=filedialog.askopenfilename(parent=window,filetypes=[('RAINY','*.rainytheme')])
        if not path:return
        try:settings=load_template(path)
        except (TypeError,KeyError,ValueError,OSError):
            messagebox.showerror('Нээх','Загварын файл буруу байна.',parent=window)
            return
        selected[:]=settings['theme']
        pattern.current(PATTERNS.index(selected[3]))
        layout.set(settings['style'])
        aspect.set(settings['aspect'])
        fade.set(next(k for k,v in fades.items() if v==settings['transition']))
        refresh()
    def apply():
        app.theme=tuple(selected)
        app.style.set(layout.get())
        app.format.set(aspect.get())
        app.fade.set(fade.get())
        window.destroy()
        app.refresh()
    actions=ttk.Frame(panel)
    actions.grid(row=7,column=0,columnspan=4,pady=(12,0))
    for name,cmd in [('Загвар нээх',load),('Загвар хадгалах',save),('Төсөлд хэрэглэх',apply)]:
        ttk.Button(actions,text=name,command=cmd).pack(side='left',padx=5)
    refresh()
    window.bind('<Escape>',lambda e:window.destroy())
