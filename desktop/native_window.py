"""Desktop UI, no web server, browser profile or external browser window."""
import asyncio,json,os,sys,tempfile,threading,traceback
from pathlib import Path
from PySide6.QtCore import QObject,Signal,Slot,QUrl,QFile,QTimer,Qt
from PySide6.QtWidgets import QApplication,QMessageBox
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineScript,QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from rainy_studio import Session

ENTRY=QUrl.fromLocalFile(str(Path(__file__).with_name('web')/'index.html'))
if not Path(ENTRY.toLocalFile()).is_file():
    ENTRY=QUrl.fromLocalFile(str(Path(__file__).resolve().parent/'web'/'index.html'))

class Page(QWebEnginePage):
    def acceptNavigationRequest(self,url,kind,main):
        if url==ENTRY:
            return True
        return url.scheme() in ('http','https') and url.host() in ('127.0.0.1','localhost')

class Bridge(QObject):
    reply=Signal(str,str)
    def __init__(self,session):
        super().__init__()
        self.session=session
        self.loop=asyncio.new_event_loop()
        self.worker=threading.Thread(target=self.loop.run_forever,daemon=True)
        self.worker.start()

    async def call(self,action,args):
        s=self.session
        result=await s.handle(action,args)
        if result:
            if action=='prepare':result['audio']=s.track.resolve().as_uri()+'?v='+str(s.version)
            if action=='listen':result['url']=s.sample.resolve().as_uri()
            if action in ('image','preview') and isinstance(result,str) and result in s.clips:
                result=s.clips[result].resolve().as_uri()
        return result

    @Slot(str,str,str)
    def request(self,key,action,args):
        if action in ('microphone','referenceMic'):
            try:
                from capture import record
                name=record()
                if name:self.session.permit(name,('.wav',))
                if name and action=='referenceMic':self.session.reference=name
                result=dict(data=name)
            except Exception as exc:
                result=dict(error=str(exc)[:400])
            self.reply.emit(key,json.dumps(result))
            return
        def done(job):
            try:payload=json.dumps(dict(data=job.result()),ensure_ascii=False)
            except Exception as exc:payload=json.dumps(dict(error=str(exc)[:600] or type(exc).__name__))
            self.reply.emit(key,payload)
        asyncio.run_coroutine_threadsafe(self.call(action,json.loads(args)),self.loop).add_done_callback(done)

    def finish(self):
        self.session.stop.set()
        self.loop.call_soon_threadsafe(self.loop.stop)
        self.worker.join(3)
        if not self.worker.is_alive():self.loop.close()

class Editor(QWebEngineView):
    def closeEvent(self,event):
        if getattr(self,'testing',False):
            event.accept()
            return
        if self.session.busy:
            self.session.stop.set()
            event.ignore()
            return
        if self.dirty and QMessageBox.question(self,'RAINY EXPLAIN','Хадгалаагүй өөрчлөлтийг орхиод гарах уу?')!=QMessageBox.Yes:
            event.ignore()
            return
        event.accept()

def launch(test=False):
    app=QApplication([sys.argv[0]])
    app.setApplicationName('RAINY EXPLAIN')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        session=Session(tmp)
        window=Editor()
        window.session=session
        window.dirty=False
        window.testing=test
        window.setWindowTitle('RAINY EXPLAIN 6.0 Commercial')
        if sys.platform=='win32':
            from PySide6.QtWidgets import QFileIconProvider
            from PySide6.QtCore import QFileInfo
            import ctypes
            app.setWindowIcon(QFileIconProvider().icon(QFileInfo(sys.executable)))
            window.setWindowIcon(app.windowIcon())
            # Native dark caption on supported Windows versions, retaining snap and resize.
            hwnd=ctypes.c_void_p(int(window.winId()))
            for attr,value in [(20,1),(35,0x18100B),(36,0xD2F071)]:
                v=ctypes.c_uint(value)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd,attr,ctypes.byref(v),4)
        window.setContextMenuPolicy(Qt.NoContextMenu)
        page=Page(window)
        window.setPage(page)
        page.settings().setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture,False)
        page.settings().setAttribute(QWebEngineSettings.JavascriptCanOpenWindows,False)
        page.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls,True)
        channel=QWebChannel(page)
        bridge=Bridge(session)
        channel.registerObject('host',bridge)
        page.setWebChannel(channel)
        lib=QFile(':/qtwebchannel/qwebchannel.js')
        if not lib.open(QFile.ReadOnly):raise RuntimeError('Qt WebChannel файл олдсонгүй')
        script=QWebEngineScript()
        script.setInjectionPoint(QWebEngineScript.DocumentCreation)
        script.setWorldId(QWebEngineScript.MainWorld)
        script.setSourceCode(bytes(lib.readAll()).decode()+"""
        ;window.rainyMic=true;const hostReady=new Promise(resolve=>new QWebChannel(qt.webChannelTransport,c=>resolve(c.objects.host)));
        const queue=new Map();let serial=0;
        hostReady.then(host=>host.reply.connect((id,result)=>{
          const done=queue.get(id);queue.delete(id);if(done)done(JSON.parse(result))
        }));
        window.studio=async(action,args)=>{
          const host=await hostReady;
          return new Promise(done=>{const key=String(++serial);queue.set(key,done);
            host.request(key,action,JSON.stringify(args??null))})
        };
        """)
        page.scripts().insert(script)
        window.resize(1440,900)
        window.show() if test else window.showMaximized()
        ready=False
        played=False
        def observed(value):
            if value:value=json.loads(value)
            nonlocal ready,played
            if not value:return
            window.dirty=value.get('dirty',False)
            if value.get('ready') and not ready:
                ready=True
                if test:
                    def play():
                        window.grab().save('native-window.png')
                        page.runJavaScript("document.getElementById('prompt').value='Фотосинтез гэж юу вэ';document.getElementById('preview').click()")
                    QTimer.singleShot(700,play)
            if test and ready and value.get('playing') and not played:
                played=True
                def capture():
                    window.grab().save('native-preview.png')
                    app.quit()
                QTimer.singleShot(1250,capture)
        timer=QTimer(window)
        timer.timeout.connect(lambda:page.runJavaScript("""JSON.stringify({playing:!!document.querySelector('#previewFrame')?.src,ready:!!window.rainyReady&&document.querySelectorAll('#styleGrid .card').length>=100,dirty:false})""",observed))
        timer.start(450)
        def timeout():
            if not ready or (test and not played):app.exit(1)
        QTimer.singleShot(180000 if test else 45000,timeout)
        window.load(ENTRY)
        try:
            code=app.exec()
            if code or (test and not played):raise RuntimeError('Засварлагчийн үндсэн цонх ачаалагдсангүй.')
        finally:
            timer.stop()
            bridge.finish()
            window.hide()
            page.deleteLater()
            app.processEvents()

if __name__=='__main__':launch(True)
