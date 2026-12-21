import os,sys,threading,time,secrets,socket,traceback,ctypes,json,subprocess
from pathlib import Path
root=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parents[1]))
os.chdir(root)
home=Path(os.environ['LOCALAPPDATA'])/'RainyExplain'
home.mkdir(exist_ok=True)
sys.path.insert(0,str(root))
os.environ.update(DATA_DIR=str(home/'Lessons'),TEACHER_KEY=secrets.token_urlsafe(32),
    FONT=str(Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'),
    ESPEAK_BIN=str(root/'voice'/'espeak-ng.exe'),ESPEAK_DATA_PATH=str(root/'voice'),
    PATH=str(root/'bin')+os.pathsep+os.environ['PATH'],PYTHONUTF8='1',RAINY_WINDOWS='1')
settings=home/'settings.json'
if settings.exists():
    for k,v in json.loads(settings.read_text(encoding='utf-8-sig')).items():
        if k in {'BORODUB_PYTHON','BORODUB_WORKER','VOICE_MODEL','VOICE_ENGINE','VOICE_INDEX','OLLAMA_MODEL'}:
            os.environ[k]=str(v)
base_popen=subprocess.Popen
class QuietProcess(base_popen):
    def __init__(self,*args,**kw):
        kw['creationflags']=kw.get('creationflags',0)|subprocess.CREATE_NO_WINDOW
        super().__init__(*args,**kw)
subprocess.Popen=QuietProcess

def run():
    import server,uvicorn
    if '--smoke' in sys.argv:
        from movie import render
        from pathlib import Path
        from scan import native_pdf
        from PIL import Image
        import io,tesserocr
        assert 'mon' in tesserocr.get_languages(str(root/'tessdata'))[1]
        buf=io.BytesIO()
        Image.new('RGB',(500,500),'white').save(buf,format='PDF')
        native_pdf(buf.getvalue())
        render(home/'verify','Монгол хэл',['Ус ууршиж, үүл үүсдэг.'])
        assert (home/'verify'/'lesson.mp4').stat().st_size>15000
        return
    import webview
    sock=socket.socket()
    sock.bind(('127.0.0.1',0))
    port=sock.getsockname()[1]
    config=uvicorn.Config(server.app,host='127.0.0.1',port=port,loop='asyncio',http='h11',ws='none',log_config=None,access_log=False)
    service=uvicorn.Server(config)
    thread=threading.Thread(target=service.run,kwargs={'sockets':[sock]},daemon=True)
    thread.start()
    for _ in range(200):
        if service.started:break
        time.sleep(.05)
    if not service.started:raise RuntimeError('Local server did not start')
    webview.settings['ALLOW_DOWNLOADS']=True
    url=f'http://127.0.0.1:{port}/#desktop='+os.environ['TEACHER_KEY']
    win=webview.create_window('Rainy Explain  •  Тоглоод сур',url,width=1360,height=890,min_size=(880,620),background_color='#101423')
    if '--window-test' in sys.argv:
        def verify():
            for i in range(50):
                time.sleep(.4)
                if win.evaluate_js("Boolean(document.querySelector('#title'))"):
                    (home/'window.ok').write_text('ok')
                    break
            win.destroy()
        webview.start(verify,gui='edgechromium')
    else:
        webview.start(gui='edgechromium')
    service.should_exit=True
    thread.join(4)

if __name__=='__main__':
    try:run()
    except Exception:
        (home/'startup.log').write_text(traceback.format_exc(),encoding='utf-8')
        if len(sys.argv)==1:ctypes.windll.user32.MessageBoxW(None,'Асаах үед алдаа гарлаа. '+str(home/'startup.log'),'Rainy Explain',16)
        sys.exit(1)
