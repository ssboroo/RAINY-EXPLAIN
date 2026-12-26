"""Device-bound Windows licensing. Only the verification key is packaged."""
import os,time,sys,json
from pathlib import Path

def directory():
    base=os.environ.get('LOCALAPPDATA') or str(Path.home()/'.local'/'share')
    return Path(base)/'RainyExplain'/'Commercial6'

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

def access(serial=None,now=None,folder=None,public=None,device=None):
    from serial6 import display,pc
    from trial6 import ensure
    if public is None:
        try:
            from trust6 import PUBLIC
            public=PUBLIC
        except ImportError:
            public=b''
    if device is None:
        try:device=pc()
        except Exception:device='Development'
    root=directory() if folder is None else folder
    if serial:
        info=check(serial,now=now,folder=root,public=public or None,device=None if device=='Development' else device)
        return dict(kind='license',until=display(info['expires']),**info)
    try:
        info=check(now=now,folder=root,public=public or None,device=None if device=='Development' else device)
        return dict(kind='license',until=display(info['expires']),**info)
    except (ValueError,OSError):
        trial=ensure(root,device,public or b'',now)
        if trial['active']:
            return trial
        raise ValueError('1 хоногийн үнэгүй хугацаа дууссан. Лиценз оруулах эсвэл QPay-ээр авна уу.')

def enforce():
    if getattr(sys,'frozen',False):return access()

def summary():
    from serial6 import pc
    try:
        data=access()
    except (ValueError,OSError) as exc:
        device='Development'
        try:device=pc()
        except Exception:pass
        return dict(device=device,until=str(exc),kind='expired',remaining='',email=_email())
    if data.get('kind')=='trial':
        device='Development'
        try:device=pc()
        except Exception:pass
        return dict(device=device,until='1 хоног үнэгүй · үлдсэн '+data['until'],kind='trial',remaining=data['until'],email=_email())
    if not getattr(sys,'frozen',False) and data.get('kind')!='license':
        return dict(device='Development',until='Хөгжүүлэлт',kind='dev')
    device=data.get('device')
    try:device=pc()
    except Exception:device=device or 'Development'
    return dict(device=device,until=data['until'],months=data.get('months'),kind='license',email=_email())

def _email():
    try:
        from google6 import summary
        return summary().get('email') or ''
    except Exception:
        return ''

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
    label('1 хоног үнэгүй ашиглах  •  дараа нь 1 сар, 6 сар эсвэл 1 жилийн лиценз')
    from trust6 import ORIGIN
    label('Туршилт дууссан бол RE6 код оруулах эсвэл QPay-ээр төлнө.\nТөлбөр баталгаажмагц лиценз энэ компьютерт автоматаар идэвхжинэ.',size=10)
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
    def google():
        nonlocal active
        from google6 import sign_in
        try:
            data=sign_in(ORIGIN)
        except Exception as exc:
            note.set(str(exc) or 'Google нэвтрэлт амжилтгүй.')
            return
        if data.get('serial'):
            active=True
            msg.showinfo('RAINY EXPLAIN','Лиценз идэвхжлээ. '+data.get('until',''))
            root.destroy();return
        note.set((data.get('email') or '')+' · '+('Энэ компьютерт лиценз алга' if not data.get('other_device') else 'Лиценз өөр компьютерт бүртгэлтэй'))
    if ORIGIN:button(row,'Google-ээр нэвтрэх',google)
    if ORIGIN:button(row,'QPay-ээр төлөх / шалгах',wire)
    button(row,'PC6 код хуулах',copy)
    label('Нөөц идэвхжүүлэлт • RE6 сериал код')
    entry=tk.Text(root,width=64,height=5,wrap='char',font=('Consolas',11),bg='#1c293a',fg='white',insertbackground='white')
    entry.pack(padx=24,pady=5)
    active=False
    note=tk.StringVar()
    try:
        data=access()
        note.set(('1 хоног үнэгүй · үлдсэн '+data['until']) if data.get('kind')=='trial' else 'Хүчинтэй хугацаа '+data['until'])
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
        access()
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
        access()
