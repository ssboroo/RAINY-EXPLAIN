"""Run after the Windows voice artifact has been staged."""
if __name__=='__main__':
    from pathlib import Path
    import sys,tempfile,subprocess
    sys.path.insert(0,str(Path.cwd()))
    import neural,ai_worker,sonur
    from engine import encoder
    from generation import verify_wav
    sonur.PACK=Path('dist/voice')
    with tempfile.TemporaryDirectory() as root:
        p=Path(root)
        for i,text in enumerate(['Тал нутагт хавар ирж, ногоо ургаж эхэллээ.','Өнөөдөр бид уулын орой дээр нар мандахыг харлаа.']):
            neural.synthesize(text,[0,3][i],p/'raw.wav','clear')
            subprocess.run([encoder(),'-y','-v','error','-i',str(p/'raw.wav'),'-ar','22050','-ac','1',str(p/f'{i}.wav')],check=True)
        ai_worker.convert(Path('dist/tone'),p/'0.wav',[(p/'1.wav',p/'out.wav')],lambda:None,print)
        verify_wav(p/'out.wav')
        assert (p/'out.wav').read_bytes() not in [(p/f'{i}.wav').read_bytes() for i in range(2)]
        Path('samples').mkdir(exist_ok=True)
        for name,label in [('0','reference'),('1','source'),('out','converted')]:
            (Path('samples')/('Tone-'+label+'.wav')).write_bytes((p/(name+'.wav')).read_bytes())
