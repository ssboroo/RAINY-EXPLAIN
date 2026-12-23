"""Device-bound Windows licensing. Only the verification key is packaged."""
import os,time,sys,json
from pathlib import Path

def directory():
    return Path(os.environ['LOCALAPPDATA'])/'RainyExplain'/'Commercial6'

def check(serial=None,now=None,folder=None,public=None,device=None):
    from serial6 import verify,pc,save
    if public is None:
        from trust6 import PUBLIC
        public=PUBLIC
    if device is None:device=pc()
    root=directory() if folder is None else folder
    file=root/'license.json'
    now=int(time.time()) if now is None else now
    state={}
    if file.exists():
        try:
            state=json.loads(file.read_text('utf8'))
            if not isinstance(state,dict) or type(state['seen'])!=int:raise ValueError()
        except (ValueError,KeyError,TypeError):
            if not serial:raise ValueError('Лицензийн файлыг дахин оруулна уу.')
            state={}
    if now+300<state.get('seen',0):raise ValueError('Системийн цаг ухарсан байна. Windows цагийг тохируулна уу.')
    token=serial if serial is not None else state.get('token')
    if not token:raise ValueError('Хүчинтэй сериал кодоо оруулна уу.')
    info=verify(token,public,device,now)
    if serial and state.get('token'):
        try:old=verify(state['token'],public,device,now)
        except ValueError:old=None
        if old and old['expires']>info['expires']:raise ValueError('Одоогийн лиценз илүү урт хугацаатай байна.')
    if serial or now-state.get('seen',0)>=60:
        save(file,json.dumps(dict(token=''.join(token.split()),seen=max(state.get('seen',0),now))).encode())
    return info

def enforce():
    if getattr(sys,'frozen',False):return check()

def summary():
    if not getattr(sys,'frozen',False):return dict(device='Development',until='Хөгжүүлэлт')
    from serial6 import display,pc
    data=check()
    return dict(device=pc(),until=display(data['expires']),months=data['months'])

def gate():
    import tkinter as tk
    from tkinter import filedialog as fd,messagebox as msg
    from serial6 import display,pc
    root=tk.Tk()
    root.title('RAINY EXPLAIN 6.0 Commercial')
    root.configure(bg='#101825')
    root.resizable(False,False)
    bg='#101825'
    def label(t,c='#dce7fa',size=11):
        tk.Label(root,text=t,bg=bg,fg=c,font=('Segoe UI',size),anchor='w',justify='left').pack(fill='x',padx=24,pady=6)
    label('RAINY   /   EXPLAIN 6.0', '#71ead3',20)
    label('Лиценз идэвхжүүлэх    •    1, 6 эсвэл 12 сар')
    from trust6 import ORIGIN
    label('Wire.mn дээр төлбөрөө хийнэ. Админ зөвшөөрөхөд энэ компьютер дээр\nлиценз автоматаар идэвхжинэ. Тусламж • apple.ssboroo@gmail.com',size=10)
    device=pc()
    label(device,'#71ead3',13)
    def copy():
        root.clipboard_clear();root.clipboard_append(device);note.set('Компьютерийн код хууллаа.')
    def button(parent,t,fn):
        b=tk.Button(parent,text=t,command=fn,relief='flat',bg='#244259',fg='white',padx=14,pady=8)
        b.pack(side='left',padx=5)
    row=tk.Frame(root,bg=bg);row.pack(anchor='w',padx=19)
    def wire():
        nonlocal active
        from wire6 import checkout
        checkout(root,ORIGIN)
        try:info=check()
        except (ValueError,OSError):return
        active=True
        root.destroy()
    if ORIGIN:button(row,'Wire.mn • Төлөх / шалгах',wire)
    button(row,'PC6 код хуулах',copy)
    label('Нөөц идэвхжүүлэлт • RE6 сериал код')
    entry=tk.Text(root,width=64,height=5,wrap='char',font=('Consolas',11),bg='#1c293a',fg='white',insertbackground='white')
    entry.pack(padx=24,pady=5)
    active=False
    note=tk.StringVar()
    try:
        data=check()
        note.set('Хүчинтэй хугацаа '+display(data['expires']))
        active=True
    except (ValueError,OSError) as exc:note.set(str(exc))
    def load():
        name=fd.askopenfilename(filetypes=[('RAINY license','*.rainylic')])
        if name:
            try:
                with open(name,'r',encoding='utf-8-sig') as f:code=f.read(2048)
                entry.delete('1.0','end');entry.insert('1.0',code)
            except (ValueError,OSError):note.set('Файлыг уншиж чадсангүй.')
    def confirm():
        nonlocal active
        try:
            info=check(entry.get('1.0','end').strip())
            active=True
            msg.showinfo('RAINY EXPLAIN','Идэвхжлээ. '+display(info['expires'])+' хүртэл хүчинтэй.')
            root.destroy()
        except (ValueError,OSError) as exc:note.set(str(exc))
    tk.Label(root,textvariable=note,wraplength=520,fg='#ffd186',bg=bg).pack(pady=8)
    buttons=tk.Frame(root,bg=bg);buttons.pack(pady=18)
    button(buttons,'Файл сонгох',load)
    button(buttons,'Идэвхжүүлэх',confirm)
    button(buttons,'Үргэлжлүүлэх' if active else 'Гарах',root.destroy)
    root.mainloop()
    return active

def startup():
    if not getattr(sys,'frozen',False):return
    quiet=any(a in sys.argv for a in ('--mcp-render','--self-test','--window-test','--offline-test','--license-check'))
    try:
        check()
        valid=True
    except Exception:valid=False
    if quiet:
        if not valid:
            if '--mcp-render' in sys.argv:
                import rainy_mcp as m
                job=sys.argv[-1]
                m.write(m.folder(job)/'status.json',dict(job=job,state='error',reason='RAINY лиценз идэвхгүй байна.'))
            raise SystemExit(6)
        if '--license-check' in sys.argv:raise SystemExit(0)
    elif not valid or '--license' in sys.argv:
        if not gate():raise SystemExit(0)
        check()
