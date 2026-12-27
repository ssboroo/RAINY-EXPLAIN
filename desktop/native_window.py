"""Desktop UI, no web server, browser profile or external browser window."""
import asyncio,json,os,sys,tempfile,threading,traceback
from pathlib import Path
from PySide6.QtCore import QObject,Signal,Slot,QUrl,QFile,QTimer,Qt
from PySide6.QtWidgets import QApplication,QMessageBox
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage,QWebEngineScript,QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from workspace import Session,creative

ENTRY=QUrl.fromLocalFile(str(creative.WEB/'index.html'))

class Page(QWebEnginePage):
    def __init__(self, parent, diagnostic=None):
        super().__init__(parent)
        self.diagnostic=diagnostic

    def javaScriptConsoleMessage(self, level, message, line, source):
        if self.diagnostic:self.diagnostic(f"JS {level}: {message} ({source}:{line})")

    def acceptNavigationRequest(self,url,kind,main):
        return main and url==ENTRY

class Bridge(QObject):
    reply=Signal(str,str)
    def __init__(self,session,diagnostic=None):
        super().__init__()
        self.session=session
        self.diagnostic=diagnostic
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
        if self.diagnostic and action!="progress":self.diagnostic(f"bridge start: {action}")
        def done(job):
            try:
                payload=json.dumps(dict(data=job.result()),ensure_ascii=False)
                if self.diagnostic and action!="progress":self.diagnostic(f"bridge OK: {action}")
            except Exception as exc:
                payload=json.dumps(dict(error=str(exc)[:600] or type(exc).__name__))
                if self.diagnostic:self.diagnostic(f"bridge failed: {action}: {exc}")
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
        window.setWindowTitle('RAINY EXPLAIN 6.1 · Obsidian Lime')
        if sys.platform=='win32':
            from PySide6.QtWidgets import QFileIconProvider
            from PySide6.QtCore import QFileInfo
            import ctypes
            app.setWindowIcon(QFileIconProvider().icon(QFileInfo(sys.executable)))
            window.setWindowIcon(app.windowIcon())
            # Native dark caption on supported Windows versions, retaining snap and resize.
            hwnd=ctypes.c_void_p(int(window.winId()))
            for attr,value in [(20,1),(35,0x171210),(36,0x42F5D5)]:
                v=ctypes.c_uint(value)
                ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd,attr,ctypes.byref(v),4)
        window.setContextMenuPolicy(Qt.NoContextMenu)
        diagnostic=None
        if test:
            for name in ('native-window.png','native-preview.png','window-diagnostic.txt','window-error.txt'):
                Path(name).unlink(missing_ok=True)
            lock=threading.Lock()
            def diagnostic(message):
                from datetime import datetime
                with lock,Path('window-diagnostic.txt').open('a',encoding='utf8') as log:
                    log.write(f"{datetime.now().isoformat(timespec='seconds')} {message}\n")
        page=Page(window,diagnostic)
        if test:
            page.loadFinished.connect(lambda ok:diagnostic(f"page loaded: {ok}"))
            page.renderProcessTerminated.connect(lambda status,code:diagnostic(f"renderer terminated: {status} {code}"))
        window.setPage(page)
        page.settings().setAttribute(QWebEngineSettings.PlaybackRequiresUserGesture,False)
        page.settings().setAttribute(QWebEngineSettings.JavascriptCanOpenWindows,False)
        page.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls,False)
        channel=QWebChannel(page)
        bridge=Bridge(session,diagnostic)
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
        stage='loading'
        last_state=None
        failure=None
        ready=False
        played=False
        def fail(message):
            nonlocal failure
            failure=message
            if diagnostic:diagnostic(message)
            app.exit(1)
        def observed(value):
            nonlocal ready,played,stage,last_state
            if not value:return
            value=json.loads(value)
            window.dirty=value.get('dirty',False)
            if test:
                # Record transitions rather than poll spam, including bridge errors,
                # dialog state and decoded video independently of UI readiness.
                state={k:v for k,v in value.items() if k!='time'}
                if state!=last_state:
                    diagnostic(json.dumps(state,ensure_ascii=False))
                    last_state=state
            if value.get('ready') and not ready:
                ready=True
                if test:
                    stage='planning'
                    window.grab().save('native-window.png')
                    page.runJavaScript("""document.getElementById('new').click();
                        document.getElementById('idea').value='Нарны аймаг';
                        document.getElementById('scriptBody').value='Дэлхий нарыг тойрон эргэдэг.';
                        document.getElementById('templateChoice').value='explainer:kurzgesagt-cosmos';
                        document.getElementById('autoPlan').checked=true;
                        document.getElementById('autoFilm').checked=false;
                        document.getElementById('previewSize').value='360';
                        document.getElementById('create').click();""")
            if test and stage in ('planning','rendering') and value.get('actionError'):
                fail(f"Native {stage} failed: {value['actionError']}")
                return
            if test and stage=='planning' and value.get('planned') and not value.get('work') and not value.get('importing'):
                stage='rendering'
                page.runJavaScript("document.getElementById('oneWatch').click()")
            if test and stage=='rendering' and value.get('videoError'):
                fail('Native WebM playback failed: '+str(value['videoError']))
            if test and stage=='rendering' and value.get('playing') and not played:
                played=True
                stage='played'
                def capture():
                    window.grab().save('native-preview.png')
                    app.quit()
                QTimer.singleShot(800,capture)
        timer=QTimer(window)
        timer.timeout.connect(lambda:page.runJavaScript("""(()=>{
            const v=document.querySelector('#watchVideo');
            return JSON.stringify({
                playing:!!v&&v.currentTime>0.12, time:v?.currentTime,
                videoError:v?.error?{code:v.error.code,message:v.error.message}:null,
                mediaState:v?.readyState, hasSource:!!v?.getAttribute('src'),
                ready:!!document.querySelector('#engines button')&&!!document.querySelector('#add'),
                planned:typeof doc!=='undefined'&&!!doc?.scenes?.length&&doc.scenes.every(s=>s.explainerShot?.source===s.subtitle&&s.explainerShot?.style===doc.template),
                actionError:window.rainyActionError||null,
                work:!!document.querySelector('#work')?.open,
                importing:!!document.querySelector('#importBox')?.open,
                watching:!!document.querySelector('#watchBox')?.open,
                status:document.querySelector('#status')?.textContent,
                dirty:!!document.querySelector('#dirty')?.textContent})
            })()""",observed))
        timer.start(450)
        def timeout():
            if not ready or (test and not played):
                fail(f"Засварлагчийн шалгалтын хугацаа хэтэрлээ: {stage}, ready={ready}, played={played}")
        # A CPU-only skill render includes local inference and dual-aspect QA.
        # Use a separate short startup deadline and bounded full render deadline.
        QTimer.singleShot(60000,lambda:fail("Засварлагчийн үндсэн цонх ачаалагдсангүй.") if not ready else None)
        if test:QTimer.singleShot(480000,timeout)
        window.load(ENTRY)
        try:
            code=app.exec()
            if code or (test and not played):raise RuntimeError(failure or f'Засварлагчийн шалгалт амжилтгүй: {stage}')
        finally:
            timer.stop()
            bridge.finish()
            window.hide()
            page.deleteLater()
            app.processEvents()

if __name__=='__main__':launch(True)
