"""Bounded, page-by-page fallback for scanned handouts."""
import os
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
from fastapi import HTTPException

def read_pdf(raw):
    if not raw.startswith(b'%PDF-'):
        raise HTTPException(422,'PDF файл сонгоно уу.')
    if os.getenv('RAINY_WINDOWS'):
        try:return native_pdf(raw)
        except HTTPException:raise
        except Exception:raise HTTPException(422,'PDF уншигдсангүй.')
    def run(args,limit):
        return sp.run(args,stdout=sp.PIPE,stderr=sp.DEVNULL,check=True,timeout=limit).stdout
    with TemporaryDirectory() as tmp:
        source=Path(tmp)/'input.pdf'
        source.write_bytes(raw)
        try:
            result=run(['pdftotext','-f','1','-l','40','-enc','UTF-8',source,'-'],15).decode()
            pages=result.split('\f')
            if not pages[-1].strip(): pages.pop()
            pending=[i for i,s in enumerate(pages) if len(s.strip())<12]
            if len(pending)>12:
                raise HTTPException(422,'Скан хийсэн хэсгийг 12 хүртэл хуудсаар хуваана уу.')
            for i in pending:
                page=str(i+1)
                run(['pdftoppm','-f',page,'-l',page,'-singlefile','-scale-to','2100','-gray',source,Path(tmp)/'page'],15)
                pages[i]=run(['tesseract',Path(tmp)/'page.pgm','stdout','-l',os.getenv('OCR_LANG','mon+eng'),'--psm','6'],25).decode()
            return '\n'.join(pages).strip()[:24000]
        except (sp.SubprocessError,OSError,UnicodeError):
            raise HTTPException(422,'PDF уншигдсангүй. Нууцлал эсвэл бичвэр таних загварыг шалгана уу.')

def native_pdf(raw):
    import pypdfium2 as pdf
    import tesserocr
    pages=[]
    from contextlib import closing
    with closing(pdf.PdfDocument(raw)) as document:
        pending=0
        for i in range(min(len(document),40)):
            page=document[i]
            text=page.get_textpage().get_text_range()
            if len(text.strip())<12:
                pending+=1
                if pending>12:raise HTTPException(422,'Скан PDF файлаа 12 хүртэл хуудсаар хуваана уу.')
                img=page.render(scale=1800/max(page.get_size())).to_pil().convert('L')
                text=tesserocr.image_to_text(img,lang='mon+eng',path=str(Path('tessdata').resolve()))
            pages.append(text)
            page.close()
    return '\n'.join(pages).strip()[:24000]
