import os,threading,queue,tkinter as tk
from tkinter import ttk,messagebox as msg,filedialog
from issuer6 import ROOT,issue,connect,unlock,deliver,display
from pathlib import Path

def main():
    root=tk.Tk()
    root.title('RAINY 6.0  /  Борлуулагч')
    root.geometry('830x720')
    root.minsize(725,650)
    panel=ttk.Frame(root,padding=16)
    panel.pack(fill='both',expand=True)
    panel.columnconfigure(1,weight=1)
    panel.columnconfigure(3,weight=1)
    ttk.Label(panel,text='RAINY  /  Лицензийн удирдлага',font=('Segoe UI',16,'bold')).grid(row=0,column=0,columnspan=4,sticky='w',pady=8)
    def field(r,c,label,initial='',mask=False):
        ttk.Label(panel,text=label).grid(row=r,column=c,sticky='w',pady=6)
        v=tk.StringVar(value=initial)
        ttk.Entry(panel,textvariable=v,show='*' if mask else '').grid(row=r,column=c+1,sticky='ew',padx=8)
        return v
    def button(r,c,label,fn,span=1):
        def run():
            try:fn()
            except Exception as e:msg.showerror('RAINY',str(e))
        b=ttk.Button(panel,text=label,command=run)
        b.grid(row=r,column=c,columnspan=span,sticky='ew',padx=3,pady=6)
        return b
    owner=field(1,0,'Түлхүүрийн нууц үг','',True)
    repeat=field(1,2,'Шинэ үгээ давтах','',True)
    def create():
        if owner.get()!=repeat.get():raise ValueError('Нууц үг таарахгүй байна.')
        unlock(ROOT,owner.get(),True)
        repeat.set('')
        msg.showinfo('Нийтийн түлхүүр','Зөвхөн rainy-public.txt файлыг программ угсрахад хэрэглэнэ. Нууц .pem файл болон нууц үгээ дамжуулахгүй. Хавтсаа найдвартай газар нөөцлөөрэй.')
        os.startfile(ROOT)
    button(2,0,'Анхны түлхүүр үүсгэх',create,2)
    button(2,2,'Хавтас нээх',lambda:os.startfile(ROOT))
    def copy_public():
        k=unlock(ROOT,owner.get())
        root.clipboard_clear();root.clipboard_append(k.public_key().public_bytes_raw().hex())
        status.set('Нийтийн түлхүүр хууллаа. Нууц түлхүүрийг хуваалцахгүй.')
    button(2,3,'Нийтийн код хуулах',copy_public)
    ref=field(3,0,'Гүйлгээний №')
    email=field(3,2,'Худалдан авагч')
    device=field(4,0,'PC6 код')
    months=tk.StringVar(value='1')
    ttk.Label(panel,text='Сарын тоо').grid(row=4,column=2,sticky='w')
    ttk.Combobox(panel,textvariable=months,state='readonly',values=['1','6','12']).grid(row=4,column=3,sticky='ew',padx=8)
    paid=tk.BooleanVar()
    for v in (ref,email,device,months):v.trace_add('write',lambda *a:paid.set(False))
    ttk.Checkbutton(panel,variable=paid,text='Төлбөр орсныг банкны хуулгаар шалгаж баталгаажуулсан').grid(row=5,column=0,columnspan=4,sticky='w')
    host=field(6,0,'SMTP сервер','smtp.gmail.com')
    port=field(6,2,'TLS порт','465')
    user=field(7,0,'Илгээгч','apple.ssboroo@gmail.com')
    password=field(7,2,'SMTP нууц үг','',True)
    status=tk.StringVar(value='Сериал үүсгэхэд захиалга бүртгэгдэнэ. SMTP нууц үгийг дискэнд бичихгүй.')
    ttk.Label(panel,textvariable=status,wraplength=690).grid(row=9,column=0,columnspan=4,sticky='w',pady=6)
    view=ttk.Treeview(panel,columns=('ref','email','months','end','status'),show='headings',height=8)
    for k,title,w in zip(view['columns'],('Гүйлгээ','Имэйл','Сар','Дуусах хугацаа','SMTP'),(105,200,45,185,100)):
        view.heading(k,text=title);view.column(k,width=w)
    view.grid(row=10,column=0,columnspan=4,sticky='nsew')
    panel.rowconfigure(10,weight=1)
    orders={}
    def reload():
        view.delete(*view.get_children());orders.clear()
        if not (ROOT/'sales.sqlite').exists():return
        db=connect(ROOT)
        try:
            for o in db.execute('SELECT * FROM orders ORDER BY rowid DESC'):
                orders[o['ref']]=dict(o)
                view.insert('','end',iid=o['ref'],values=(o['ref'],o['email'],o['months'],display(o['expires']),'Хүлээн авсан' if o['sent'] else 'Илгээгүй'))
        finally:db.close()
    def selected():
        if not view.selection():raise ValueError('Захиалгаа сонгоно уу.')
        return orders[view.selection()[0]]
    def export():
        unlock(ROOT,owner.get())
        o=selected()
        path=filedialog.asksaveasfilename(initialfile='RAINY-6.rainylic',defaultextension='.rainylic')
        if path:Path(path).write_text(o['serial'],encoding='ascii')
    inbox=queue.Queue()
    def poll():
        if inbox.empty():root.after(250,poll);return
        status.set(inbox.get());reload()
        for b in controls:b.state(['!disabled'])
    def mail(o):
        unlock(ROOT,owner.get())
        settings=(host.get().strip(),int(port.get()),user.get().strip(),password.get())
        if not msg.askyesno('Имэйл илгээх',f"{o['email']} • {o['months']} сар\n{o['pc']}\n{display(o['expires'])} хүртэл\nЛиценз илгээх үү?"):return
        for b in controls:b.state(['disabled'])
        def send():
            try:deliver(ROOT,o,*settings);inbox.put('SMTP сервер имэйлийг хүлээн авлаа.')
            except Exception as e:inbox.put('Илгээснийг баталгаажуулж чадсангүй. '+type(e).__name__+'. SMTP тохиргоогоо шалгаад захиалгаа сонгон дахин илгээнэ үү.')
        status.set('Илгээж байна…');threading.Thread(target=send,daemon=True).start();poll()
    def submit(send):
        if not paid.get():raise ValueError('Төлбөрөө баталгаажуулна уу.')
        k=unlock(ROOT,owner.get())
        if not msg.askyesno('Захиалга бүртгэх',f'{ref.get()} • {email.get()} • {months.get()} сар\n{device.get()}\nБаталгаажуулбал лицензийн хугацаа тооцогдож эхэлнэ. Үргэлжлүүлэх үү?'):return
        o=issue(ROOT,k,ref.get(),email.get(),device.get(),int(months.get()),paid.get())
        reload();view.selection_set(o['ref']);paid.set(False)
        status.set('Хүчинтэй хугацаа '+display(o['expires'])+' хүртэл')
        if send:mail(o)
    def copy():
        unlock(ROOT,owner.get());o=selected();root.clipboard_clear();root.clipboard_append(o['serial']);status.set('Сериал хууллаа.')
    controls=[button(8,0,'Бүртгээд имэйлээр илгээх',lambda:submit(True),2),button(8,2,'Зөвхөн сериал үүсгэх',lambda:submit(False),2),
              button(11,0,'Дахин илгээх',lambda:mail(selected()),2)]
    button(11,2,'Сериал хуулах',copy);button(11,3,'Файл хадгалах',export)
    ROOT.mkdir(parents=True,exist_ok=True);reload();root.mainloop()
if __name__=='__main__':main()
