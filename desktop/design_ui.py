"""Visual library and subtitle inspector with one shared live render."""
import tkinter as tk
from tkinter import ttk,colorchooser,filedialog,messagebox
from PIL import ImageTk,Image
from frames import STYLES,FORMATS,compose,plan
from themes import THEMES,PATTERNS,recommendations,save_template,load_template,generate
from footage import PRESETS
import captions

def open_design(app,fades,tab=0):
    if app.playing:app.toggle()
    win=tk.Toplevel(app.root,bg='#0c1321')
    win.title('RAINY   /   Загвар ба хадмал')
    win.transient(app.root)
    win.grab_set()
    win.geometry(f'{min(1140,win.winfo_screenwidth()-35)}x{min(710,win.winfo_screenheight()-78)}')
    win.minsize(895,560)
    win.columnconfigure(0,weight=1)
    win.rowconfigure(1,weight=1)
    title=app.title.get().strip() or 'Миний видео'
    lines=[x.strip() for x in app.text.get('1.0','end').splitlines() if x.strip()] or [title]
    i=min(app.index,len(lines)-1)
    names=recommendations(title,' '.join(lines))
    selected=list(app.looks.get(i,{}).get('theme',app.theme) or THEMES[names[0]])
    sub=dict(app.looks.get(i,{}).get('caption',app.caption))
    style=app.overrides.get(i,STYLES[app.style.get()])
    media=app.pictures.get(i)
    initial_layout=style
    tk.Label(win,text=f'  Үзэгдэл   {i+1:02} / {len(lines):02}     •     '+title[:37],bg='#0c1321',fg='#70f3d1',
             font=('Segoe UI',13,'bold'),anchor='w').grid(row=0,column=0,columnspan=2,sticky='ew',padx=14,pady=11)
    canvas=tk.Label(win,bg='#070b12',fg='#fbbe93',wraplength=350)
    canvas.grid(row=1,column=0,sticky='nsew',padx=(18,8))
    controls=ttk.Notebook(win,width=425)
    controls.grid(row=1,column=1,rowspan=2,sticky='nsew',padx=(5,16))
    library,subs,palette=[ttk.Frame(controls,padding=10) for _ in range(3)]
    for panel,name in zip((library,subs,palette),('  Загвар  ','  Хадмал  ',' Өнгө ба хөдөлгөөн ')):
        controls.add(panel,text=name)
    controls.select(tab)
    def combo(parent,name,values,value):
        row=ttk.Frame(parent)
        row.pack(fill='x',pady=3)
        ttk.Label(row,text=name,width=14).pack(side='left')
        widget=ttk.Combobox(row,values=list(values),state='readonly',width=16)
        widget.set(value)
        widget.pack(side='right',expand=True,fill='x')
        return widget
    layout=combo(library,'Дүрслэл',STYLES,next(k for k,v in STYLES.items() if v==style))
    aspect=combo(palette,'Харьцаа',FORMATS,app.format.get())
    fade=combo(palette,'Шилжилт',fades,app.fade.get())
    patterns=['Цэвэр','Тор','Цагираг','Багана','Долгион','Ташуу']
    pattern=combo(palette,'Хээ',patterns,patterns[PATTERNS.index(selected[3])])
    scheme=combo(subs,'Бэлэн загвар',captions.PRESETS,'Өөрийн')
    font=combo(subs,'Фонт',captions.FONTS,sub['font'])
    position=combo(subs,'Байрлал',captions.POSITIONS,sub['position'])
    effect=combo(subs,'Хөдөлгөөн',captions.EFFECTS,sub['effect'])
    visible=tk.BooleanVar(value=sub['visible'])
    vars={}
    chips=[]
    play=ttk.Frame(win,padding=7)
    play.grid(row=2,column=0,sticky='ew',padx=(18,8))
    progress=tk.DoubleVar(value=.55)
    cached=[None,None]
    pending=[None]
    def settings():
        sub.update({key:v.get() for key,v in vars.items()})
        sub.update(visible=visible.get(),font=font.get(),position=position.get(),effect=effect.get())
        selected[3]=PATTERNS[pattern.current()]
        return dict(theme=tuple(selected),style=layout.get(),aspect=aspect.get(),transition=fades[fade.get()],caption=dict(sub))
    def refresh():
        pending[0]=None
        look=settings()
        for button,source,key in chips:
            color=source[key]
            lum=sum(int(color[k:k+2],16)*v for k,v in zip((1,3,5),(.299,.587,.114)))
            button.configure(bg=color,fg='#101820' if lum>145 else 'white')
        try:
            if cached[0]!=look:
                image_path=media if media not in PRESETS or STYLES[layout.get()]==initial_layout else None
                cached[1]=compose(title,lines,i,STYLES[layout.get()],FORMATS[aspect.get()],image_path,
                                  theme=selected,caption=sub,world=app.worlds.get(i))
                cached[0]=look
            image=cached[1](progress.get(),1)
            image.thumbnail((max(40,canvas.winfo_width()-12),max(40,canvas.winfo_height()-12)),Image.Resampling.LANCZOS)
            canvas.img=ImageTk.PhotoImage(image)
            canvas.configure(image=canvas.img,text='')
        except Exception as exc:canvas.configure(image='',text=str(exc))
    def schedule(*args):
        if pending[0]:win.after_cancel(pending[0])
        pending[0]=win.after(55,refresh)
    canvas.bind('<Configure>',schedule)
    ttk.Label(play,text='Кадр').pack(side='left')
    ttk.Scale(play,from_=0,to=1,variable=progress,command=schedule).pack(side='left',fill='x',expand=True,padx=10)
    ttk.Label(play,text='Эх дүрс хадгалагдана' if media and media not in PRESETS else 'Урьдчилж харах').pack(side='right')
    for item in [font,position,effect,aspect,pattern,layout,fade]:item.bind('<<ComboboxSelected>>',schedule)
    def slider(key,name,a,b):
        row=ttk.Frame(subs)
        row.pack(fill='x',pady=3)
        ttk.Label(row,text=name,width=14).pack(side='left')
        var=vars[key]=tk.IntVar(value=sub[key])
        ttk.Label(row,width=4,textvariable=var).pack(side='right')
        tk.Scale(row,from_=a,to=b,variable=var,showvalue=False,orient='horizontal',command=schedule,
                 bg='#202020',highlightthickness=0,troughcolor='#334252',bd=0).pack(side='left',fill='x',expand=True,padx=4)
    slider('size','Хэмжээ',26,108)
    slider('stroke','Хүрээ',0,9)
    slider('opacity','Дэвсгэр %',0,100)
    def swatches(panel,source,entries):
        row=ttk.Frame(panel)
        row.pack(fill='x',pady=8)
        def choose(key):
            color=colorchooser.askcolor(source[key],parent=win)[1]
            if color:source[key]=color;schedule()
        for key,title_ in entries:
            button=tk.Button(row,text=title_,command=lambda k=key:choose(k),relief='flat',pady=7,bd=0,cursor='hand2')
            button.pack(side='left',expand=True,fill='x',padx=2)
            chips.append((button,source,key))
    swatches(subs,sub,[('color','Бичиг'),('edge','Хүрээ'),('bg','Суурь'),('highlight','Тодруулах')])
    swatches(palette,selected,[(0,'Суурь'),(1,'Уусгалт'),(2,'Тодруулга')])
    ttk.Checkbutton(subs,text='Видеон дээр хадмал харуулах',variable=visible,command=schedule).pack(anchor='w',pady=3)
    ttk.Label(subs,text='Үг тодруулах хугацааг мөрийн нийт уртаар тооцно.\nSRT файлыг тусад нь хадгална.',wraplength=386).pack(anchor='w',pady=8)
    def set_sub(data):
        sub.update(data)
        for key,var in vars.items():var.set(sub[key])
        visible.set(sub['visible'])
        font.set(sub['font']);position.set(sub['position']);effect.set(sub['effect'])
        schedule()
    scheme.bind('<<ComboboxSelected>>',lambda e:set_sub(captions.PRESETS[scheme.get()]))
    def set_theme(theme):
        selected[:]=theme
        pattern.current(PATTERNS.index(theme[3]))
        schedule()
    number=[0]
    def variant():
        number[0]+=1
        set_theme(generate(title,lines[i],number[0]))
    ttk.Button(palette,text='Текстээс шинэ өнгө, хээ үүсгэх',command=variant).pack(fill='x',pady=8)
    ttk.Label(palette,text='Харьцаа болон шилжилт бүх видеонд үйлчилнэ. Өнгө, хадмал, дүрслэлийг нэг үзэгдэлд тусад нь тохируулж болно.',wraplength=365).pack(anchor='w',pady=10)
    search=tk.StringVar()
    entry=ttk.Entry(library,textvariable=search)
    entry.pack(fill='x',pady=4)
    result=ttk.Label(library,text='Санал болгох загварууд')
    result.pack(anchor='w',pady=(1,3))
    cards=ttk.Frame(library)
    cards.pack(fill='both',expand=True)
    for n in range(2):cards.columnconfigure(n,weight=1,uniform='card')
    for n in range(3):cards.rowconfigure(n,weight=1)
    page=[0]
    def listing(offset=0):
        matches=[n for n in names if search.get().strip().casefold() in n.casefold()]
        pages=max(1,(len(matches)+5)//6)
        page[0]=(page[0]+offset)%pages
        result.configure(text=f'Хайлт   •   {len(matches)} загвар     /     {page[0]+1}–{pages} хуудас')
        for b in cards.winfo_children():b.destroy()
        for j,name in enumerate(matches[page[0]*6:page[0]*6+6]):
            theme=THEMES[name]
            mode=plan(title,lines[i],i,len(lines))
            thumb=compose(title,lines,i,mode,(1920,1080),theme=theme,caption=sub)(.65,1)
            thumb.thumbnail((138,74))
            button=tk.Button(cards,text=name,compound='top',relief='flat',cursor='hand2',bg='#242d40',fg='#f3f6ff',
                             activebackground='#335867',activeforeground='#ffffff',bd=0,command=lambda t=theme:set_theme(t))
            button.photo=ImageTk.PhotoImage(thumb)
            button.configure(image=button.photo)
            button.grid(row=j//2,column=j%2,sticky='nsew',padx=3,pady=2)
    search.trace_add('write',lambda *args:(page.__setitem__(0,0),listing()))
    nav=ttk.Frame(library)
    nav.pack(fill='x',pady=(6,0))
    ttk.Button(nav,text='‹',width=4,command=lambda:listing(-1)).pack(side='left')
    ttk.Button(nav,text='›',width=4,command=lambda:listing(1)).pack(side='right')
    def suggest():
        layout.set('Автомат')
        set_theme(THEMES[names[0]])
    ttk.Button(nav,text='Текстэд тааруулах',command=suggest).pack(fill='x',padx=4)
    def save():
        path=filedialog.asksaveasfilename(parent=win,defaultextension='.rainytheme',filetypes=[('RAINY','*.rainytheme')])
        if path:
            try:save_template(path,settings())
            except (OSError,ValueError) as exc:messagebox.showerror('Хадгалах',str(exc),parent=win)
    def load():
        path=filedialog.askopenfilename(parent=win,filetypes=[('RAINY','*.rainytheme')])
        if not path:return
        try:value=load_template(path)
        except (TypeError,KeyError,OSError,ValueError):
            messagebox.showerror('Нээх','Загварын файл буруу байна.',parent=win)
            return
        set_theme(value['theme'])
        layout.set(value['style']);aspect.set(value['aspect'])
        fade.set(next(k for k,v in fades.items() if v==value['transition']))
        set_sub(value.get('caption',captions.BASE));scheme.set('Өөрийн')
    def apply(all_scenes):
        look=settings()
        if controls.index('current')==1:
            if all_scenes:
                app.caption=look['caption']
                app.looks={idx:dict(item,caption=app.caption) for idx,item in app.looks.items()}
            else:
                app.looks[i]=dict(theme=app.looks.get(i,{}).get('theme',app.theme) or tuple(selected),caption=look['caption'])
            win.destroy()
            app.refresh()
            return
        if all_scenes:
            if (app.overrides or app.looks or any(v in PRESETS for v in app.pictures.values())) and not messagebox.askyesno(
                    'Бүх үзэгдэл','Тусгай загварууд болон бэлэн хөдөлгөөнүүдийг шинэ загвараар солих уу? Оруулсан зураг, видео хэвээр үлдэнэ.',parent=win):return
            app.theme=look['theme'];app.caption=look['caption']
            app.style.set(layout.get())
            app.looks={};app.overrides={}
            app.pictures={k:v for k,v in app.pictures.items() if v not in PRESETS}
        else:
            app.looks[i]=dict(theme=look['theme'],caption=look['caption'])
            app.overrides[i]=STYLES[layout.get()]
            if app.pictures.get(i) in PRESETS and STYLES[layout.get()]!=initial_layout:app.pictures.pop(i)
        app.format.set(aspect.get());app.fade.set(fade.get())
        win.destroy()
        app.refresh()
    footer=ttk.Frame(win,padding=9)
    footer.grid(row=3,column=0,columnspan=2,sticky='ew',pady=(9,0))
    for name,cmd in [('Загвар нээх',load),('Загвар хадгалах',save)]:
        ttk.Button(footer,text=name,command=cmd).pack(side='left',padx=4)
    ttk.Button(footer,text='Бүгдэд хэрэглэх',style='Accent.TButton',command=lambda:apply(True)).pack(side='right',padx=4)
    ttk.Button(footer,text='Энэ үзэгдэлд',command=lambda:apply(False)).pack(side='right',padx=4)
    def tab_changed(event=None):
        text='Зөвхөн хадмал' if controls.index('current')==1 else 'Загвар ба хадмал'
        win.title('RAINY  /  '+text)
    controls.bind('<<NotebookTabChanged>>',tab_changed)
    tab_changed()
    listing()
    schedule()
    win.bind('<Escape>',lambda e:win.destroy())
    return win
