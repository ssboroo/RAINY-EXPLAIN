"""Local microphone capture on the Qt GUI thread. Save only approved takes."""
import subprocess
import tempfile
import wave
from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QElapsedTimer
from PySide6.QtMultimedia import QAudioSource, QAudioFormat, QMediaDevices
from PySide6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QFileDialog, QComboBox
from engine import encoder
from pro import atomic

def record():
    devices=QMediaDevices.audioInputs()
    if not devices:
        raise ValueError('Микрофон олдсонгүй. Windows-ийн Microphone access тохиргоог шалгана уу.')
    dlg=QDialog()
    dlg.setWindowModality(Qt.ApplicationModal)
    dlg.setWindowTitle('RAINY · Микрофон')
    dlg.setMinimumWidth(400)
    layout=QVBoxLayout(dlg)
    combo=QComboBox(dlg)
    combo.addItems([d.description() for d in devices])
    combo.setCurrentIndex(next((i for i,d in enumerate(devices) if d.isDefault()),0))
    label=QLabel('Үзэгдэл бүрд 65 секунд хүртэл бичнэ.')
    start=QPushButton('●  Бичиж эхлэх')
    finish=QPushButton('Зогсоож хадгалах')
    cancel=QPushButton('Цуцлах')
    for w in (combo,label,start,finish,cancel):
        layout.addWidget(w)
    finish.setEnabled(False)
    data=bytearray()
    timer=QTimer(dlg)
    clock=QElapsedTimer()
    source=stream=fmt=None
    def drain():
        if stream is not None:
            data.extend(bytes(stream.readAll()))
    def tick():
        drain()
        elapsed=clock.elapsed()
        label.setText(f'●  {elapsed/1000:.1f} с   ·   {len(data)//1024} КБ')
        if elapsed>=65000:
            dlg.accept()
        elif elapsed>2500 and not data:
            dlg.done(2)
    def begin():
        nonlocal source,stream,fmt
        device=devices[combo.currentIndex()]
        fmt=device.preferredFormat()
        source=QAudioSource(device,fmt,dlg)
        stream=source.start()
        if stream is None:
            dlg.done(2)
            return
        stream.readyRead.connect(drain)
        clock.start()
        timer.start(100)
        combo.setEnabled(False)
        start.setEnabled(False)
        finish.setEnabled(True)
    start.clicked.connect(begin)
    finish.clicked.connect(dlg.accept)
    cancel.clicked.connect(dlg.reject)
    timer.timeout.connect(tick)
    status=dlg.exec()
    timer.stop()
    if source is not None:
        drain()
        source.stop()
    if not status:
        return
    if status!=1 or not data:
        raise ValueError('Дуу орсонгүй. Микрофон болон Windows-ийн зөвшөөрлөө шалгана уу.')
    sample={QAudioFormat.SampleFormat.UInt8:'u8',QAudioFormat.SampleFormat.Int16:'s16le',
            QAudioFormat.SampleFormat.Int32:'s32le',QAudioFormat.SampleFormat.Float:'f32le'}[fmt.sampleFormat()]
    with tempfile.TemporaryDirectory() as tmp:
        wav=Path(tmp)/'take.wav'
        subprocess.run([encoder(),'-loglevel','error','-f',sample,'-ar',str(fmt.sampleRate()),
                        '-ac',str(fmt.channelCount()),'-i','pipe:0','-ar','48000','-ac','1',
                        '-c:a','pcm_s16le',str(wav)],input=data,check=True,timeout=30)
        with wave.open(str(wav)) as w:
            buf=memoryview(w.readframes(w.getnframes())).cast('h')
            if len(buf)<12000 or max(map(abs,buf),default=0)<40:
                raise ValueError('Бичлэг хэт богино эсвэл чимээгүй байна. Дахин бичнэ үү.')
        dialog=QFileDialog(parent,'Бичлэг хадгалах',str(Path.home()/'voice.wav'),'WAV (*.wav)')
        dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)
        dialog.setDefaultSuffix('wav')
        if not dialog.exec():
            return
        dest=Path(dialog.selectedFiles()[0])
        if dest.suffix.lower()!='.wav' or str(dest).startswith(('\\\\','//')):
            raise ValueError('Дотоод WAV файл сонгоно уу.')
        atomic(dest,wav.read_bytes())
        return str(dest)
