"""QPay checkout opens on the payment website. Never expose merchant credentials."""
import threading,queue,urllib.request,urllib.error,webbrowser,json,secrets,re
from pathlib import Path

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a):return None

def request(origin,action,payload=None):
    if not re.fullmatch(r'https://[a-z0-9.-]+(?::\d{1,5})?',origin):raise ValueError('Server')
    headers={'Content-Type':'application/json'}
    try:
        from google6 import load_account
        token=load_account().get('token') or ''
        if token:headers['Authorization']='Bearer '+token
    except Exception:
        pass
    req=urllib.request.Request(origin+'/v6/'+action,json.dumps(payload).encode() if payload else None,headers)
    with urllib.request.build_opener(NoRedirect).open(req,timeout=20) as response:
        return json.loads(response.read(32768))

def checkout(parent,origin):
    import tkinter as tk
    from tkinter import ttk,messagebox
    from serial6 import pc,save,display,PLAN_LABEL
    from licensing6 import directory,check
    from trust6 import PUBLIC
    dlg=tk.Toplevel(parent)
    dlg.title('RAINY EXPLAIN • QPay')
    dlg.transient(parent);dlg.grab_set()
    p=ttk.Frame(dlg,padding=24);p.pack()
    text=tk.StringVar(value='Үнэ шалгаж байна…')
    ttk.Label(p,text='RAINY EXPLAIN 6.0  /  QPay',font=('Segoe UI',16,'bold')).pack(anchor='w')
    ttk.Label(p,textvariable=text,wraplength=440,width=57).pack(pady=12)
    body=ttk.Frame(p);body.pack(fill='x')
    events=queue.Queue()
    path=directory()/'order.json'
    def clear():
        for b in body.winfo_children():b.destroy()
    def ask(action,payload=None):
        def worker():
            try:events.put((action,request(origin,action,payload)))
            except Exception:events.put(('error',None))
        threading.Thread(target=worker,daemon=True).start()
    def load():return json.loads(path.read_text('utf8'))
    def pay(m,amount):
        clear();text.set('QPay нэхэмжлэх үүсгэж байна…')
        data=dict(claim=secrets.token_hex(32),device=pc(),months=m,amount=amount)
        save(path,json.dumps(data).encode())
        ask('start',data)
    def probe():
        if dlg.winfo_exists() and path.exists():ask('status',dict(claim=load()['claim']))
    def reset():
        if messagebox.askyesno('RAINY','Өмнөх захиалгадаа төлбөр хийгээгүй бол шинэ захиалга эхлүүлнэ үү. Үргэлжлүүлэх үү?',parent=dlg):
            path.unlink(missing_ok=True);clear();ask('plans')
    def resume():
        clear()
        try:
            from google6 import load_account,sign_in
            if not load_account().get('token'):
                text.set('QPay төлбөрийн өмнө Google-ээр нэвтэрнэ үү.')
                def login():
                    clear();text.set('Google нэвтрэлт хүлээж байна…')
                    def worker():
                        try:events.put(('google',sign_in(origin)))
                        except Exception:events.put(('error',None))
                    threading.Thread(target=worker,daemon=True).start()
                button('Google-ээр нэвтрэх',login)
                return
        except Exception:
            pass
        if path.exists():
            data=load()
            if 'url' in data:
                probe()
            else:ask('start',data)
        else:ask('plans')
    def launch(url):
        if re.fullmatch(r'https://pay\.wire\.mn/c/[A-Za-z0-9_-]+',url):webbrowser.open(url)
    def button(label,fn):ttk.Button(body,text=label,command=fn).pack(fill='x',pady=4)
    def tick():
        if not dlg.winfo_exists():return
        if not events.empty():
            action,result=events.get()
            clear()
            if action=='google':
                text.set((result.get('email') or 'Google')+' · нэвтэрлээ')
                resume();return
            if action=='plans':
                if result['public']!=PUBLIC.hex():text.set('Суулгацын түлхүүр сервертэй таарахгүй байна.')
                else:
                    text.set('Лицензийн хугацааг сонгоно уу. Төлбөрийг QPay-ээр хийнэ.')
                    for m in (1,6,12):
                        a=int(result['prices'][str(m)])
                        button(f'{PLAN_LABEL[m]}    •    {a:,} ₮',lambda m=m,a=a:pay(m,a))
            elif action=='start':
                data=load();data['url']=result['url'];save(path,json.dumps(data).encode())
                launch(data['url']);probe()
            elif action=='status':
                state=result['state']
                if state=='active':
                    try:info=check(result['serial'])
                    except ValueError as exc:text.set(str(exc));button('Шинэ захиалга',reset)
                    else:
                        path.unlink(missing_ok=True)
                        messagebox.showinfo('RAINY','Лиценз идэвхжлээ. '+display(info['expires'])+' хүртэл.',parent=dlg)
                        dlg.destroy();return
                elif state=='canceled':text.set('Нэхэмжлэх цуцлагдсан байна.');button('Шинэ захиалга',reset)
                else:
                    if state=='paid':text.set('QPay төлбөр баталгаажлаа. Лиценз автоматаар идэвхжиж байна.')
                    else:
                        text.set('QPay төлбөр хүлээж байна. Төлбөрөө давхар хийхгүй байгаарай.')
                        button('QPay дахин нээх',lambda:launch(load()['url']))
                    dlg.after(4000,probe)
            else:
                text.set('Холбогдож чадсангүй. Төлбөр хийсэн бол шинэ захиалга үүсгэлгүй дахин шалгаарай.')
                button('Дахин шалгах',resume)
                if path.exists():button('Төлөөгүй захиалгыг солих',reset)
        dlg.after(250,tick)
    resume();tick();parent.wait_window(dlg)
