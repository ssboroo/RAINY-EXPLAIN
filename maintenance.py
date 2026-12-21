"""Verified local classroom snapshots. Restore only into a new directory."""
import logging
import os
from pathlib import Path
import re
import shutil
import sqlite3
import tempfile
import threading
import time
import zipfile
from contextlib import closing

lock=threading.Lock()
media=('lesson.mp4','lesson.srt','cues.json')

def location(root):
    return Path(os.environ.get('BACKUP_DIR') or root/'backups')

def archives(root):
    return sorted(location(root).glob('classroom-*.zip'),reverse=True)

def snapshot(root):
    folder=location(root)
    folder.mkdir(mode=0o700,parents=True,exist_ok=True)
    stamp=time.strftime('%Y%m%d-%H%M%S',time.gmtime())
    name=f'classroom-{stamp}-{time.time_ns()%1000000000:09}.zip'
    # Pin the active media before a new render can replace it.
    with tempfile.TemporaryDirectory(dir=root) as tmp, tempfile.TemporaryDirectory(dir=folder) as staging:
        scratch=Path(tmp)
        db=scratch/'lessons.db'
        with closing(sqlite3.connect(root/'lessons.db',timeout=10)) as src, closing(sqlite3.connect(db)) as dst:
            src.execute('BEGIN')
            src.execute('SELECT count(*) FROM lesson').fetchone()
            src.backup(dst)
            for lid,slot in dst.execute("SELECT id,media FROM lesson WHERE state IN ('ready','revoicing')"):
                if not re.fullmatch('[0-9a-f]{20}',lid) or slot not in ('','voice-a','voice-b'):
                    raise ValueError('Invalid media directory')
                relative=Path(lid)/slot
                (scratch/relative).mkdir(parents=True)
                for item in media:
                    source=root/relative/item
                    if item=='lesson.mp4' or source.exists():
                        os.link(source,scratch/relative/item)
            src.rollback()
            if dst.execute('PRAGMA integrity_check').fetchone()[0]!='ok':
                raise ValueError('Inconsistent classroom database')
        archive=Path(staging)/name
        with zipfile.ZipFile(archive,'w',allowZip64=True) as out:
            for path in scratch.rglob('*'):
                if path.is_file():out.write(path,path.relative_to(scratch))
        archive.chmod(0o600)
        with zipfile.ZipFile(archive) as data:
            if data.testzip():raise ValueError('Snapshot verification failed')
        archive.replace(folder/name)
    for old in archives(root)[7:]:
        if re.fullmatch(r'classroom-\d{8}-\d{6}-\d{9}\.zip',old.name):old.unlink()
    return name

def restore(archive,dest):
    dest=Path(dest).resolve()
    if dest.exists():raise FileExistsError(dest)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp, zipfile.ZipFile(archive) as z:
        stage=Path(tmp)/'restored'
        stage.mkdir()
        for item in z.infolist():
            if not re.fullmatch(r'lessons\.db|[0-9a-f]{20}/(?:voice-[ab]/)?(?:lesson\.(?:mp4|srt)|cues\.json)',item.filename):
                raise ValueError('Invalid snapshot member')
            with z.open(item) as source:
                target=stage/item.filename
                target.parent.mkdir(parents=True,exist_ok=True)
                with target.open('xb') as output:shutil.copyfileobj(source,output)
        if not (stage/'lessons.db').exists():raise ValueError('Missing database')
        with closing(sqlite3.connect(stage/'lessons.db')) as con:
            if con.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise ValueError('Database check failed')
            for lid,slot in con.execute("SELECT id,media FROM lesson WHERE state IN ('ready','revoicing')"):
                if not (stage/lid/slot/'lesson.mp4').is_file():raise ValueError('Missing video')
        stage.chmod(0o700)
        stage.rename(dest)

def schedule(root,stop):
    while not stop.wait(30):
        try:
            with lock:
                existing=archives(root)
                if not existing or time.time()-existing[0].stat().st_mtime>=86400:
                    snapshot(root)
        except Exception:
            logging.exception('Classroom backup failed')
        if stop.wait(3570):break

if __name__=='__main__':
    import sys
    if len(sys.argv)==4 and sys.argv[1]=='restore':restore(sys.argv[2],sys.argv[3])
    else:raise SystemExit('python maintenance.py restore SNAPSHOT NEW_DIRECTORY')
