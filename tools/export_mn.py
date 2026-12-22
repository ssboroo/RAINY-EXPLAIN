"""Build a CPU-only offline Mongolian voice pack, without shipping training checkpoints."""
import json,sys
from pathlib import Path
from huggingface_hub import snapshot_download
from TTS.utils.synthesizer import Synthesizer
import numpy as np
import onnxruntime as ort
sys.path.insert(0,str(Path.cwd()))
from voice_pack import prepare
rev='61ec0fb022be472719954a2ee29949da33c32cfd'
src=snapshot_download('Bokhbat/mongolian-vits-tts',revision=rev,allow_patterns=['config.json','best_model.pth','speakers.pth'])
folder=Path(prepare(src,Path('prepared')))
s=Synthesizer(*(str(folder/n) for n in ('best_model.pth','config.json','speakers.pth')),use_cuda=False)
m=s.tts_model
t=m.tokenizer
c=t.characters
sample='Нарны дулаанаар ус ууршина.'
ids=t.text_to_ids(sample)
settings=dict(rate=s.output_sample_rate,chars=c._char_to_id,blank=c.blank_id if t.add_blank else None,
              bos=c.bos_id if t.use_eos_bos else None,eos=c.eos_id if t.use_eos_bos else None,
              speakers=list(m.speaker_manager.name_to_id.values()),phonemes=t.use_phonemes,reference=ids)
print('TOKENIZER',json.dumps(settings,ensure_ascii=False)[:2200],flush=True)
out=Path('voice');out.mkdir()
(out/'voice.json').write_text(json.dumps(settings),encoding='utf8')
(out/'NOTICE.txt').write_text('Mongolian VITS TTS by Bokhbat, Apache-2.0. Converted to ONNX for CPU inference by RAINY Video Studio. Noise parameters and paths adjusted. Original model https://huggingface.co/Bokhbat/mongolian-vits-tts/tree/'+rev)
m.export_onnx(str(out/'mn.onnx'),verbose=False)
session=ort.InferenceSession(str(out/'mn.onnx'),providers=['CPUExecutionProvider'])
print('MODEL',[(x.name,x.shape) for x in session.get_inputs()])
for text in (sample,'Бороо орно.'):
    seq=t.text_to_ids(text)
    feed=dict(input=np.array([seq],dtype=np.int64),input_lengths=np.array([len(seq)],dtype=np.int64),
              scales=np.array([.5,1.,.38],dtype=np.float32),sid=np.array([settings['speakers'][0]],dtype=np.int64))
    audio=session.run(None,{x.name:feed[x.name] for x in session.get_inputs()})[0].reshape(-1)
    print('AUDIO',len(audio),float(abs(audio).max()))
    assert len(audio)>5000 and np.isfinite(audio).all() and abs(audio).max()>.01

