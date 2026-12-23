"""Standalone worker for one installed model pack. Only setup may download."""
import os
import json
from pathlib import Path
import sys

def run(request):
    setup=request.get('setup',False)
    os.environ.update(HF_HUB_DISABLE_TELEMETRY='1',HF_HUB_DISABLE_SYMLINKS_WARNING='1')
    if not setup:
        os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
    import torch
    gpu=torch.cuda.is_available()
    device='cuda:0' if gpu else 'cpu'
    torch.set_num_threads(max(1,min(8,(os.cpu_count() or 4)-1)))
    if request['pack']=='voice':
        import soundfile as sf
        from omnivoice import OmniVoice
        model=OmniVoice.from_pretrained('k2-fsa/OmniVoice',device_map=device,
            dtype=torch.float16 if gpu else torch.float32)
        if setup:return
        audio,rate=sf.read('reference.wav',dtype='float32',always_2d=True)
        voice=model.create_voice_clone_prompt(ref_audio=(torch.from_numpy(audio.T.copy()),rate),
                                             ref_text=request['transcript'],preprocess_prompt=False)
        for i,line in enumerate(request['lines']):
            with torch.inference_mode():
                out=model.generate(text=line,language='mn',voice_clone_prompt=voice)[0]
            sf.write(f'{i}.wav',out,24000,subtype='PCM_16')
            Path('progress').write_text(str(i+1))
        return

    import gc
    from transformers import M2M100ForConditionalGeneration,M2M100Tokenizer
    from diffusers import ZImagePipeline
    name='facebook/m2m100_418M'
    tok=M2M100Tokenizer.from_pretrained(name,src_lang='mn')
    mt=M2M100ForConditionalGeneration.from_pretrained(name).eval()
    prompts=[]
    for text in request.get('lines',[]):
        with torch.inference_mode():
            tokens=mt.generate(**tok(text,return_tensors='pt',truncation=True,max_length=480),
                       forced_bos_token_id=tok.get_lang_id('en'),num_beams=4,max_new_tokens=180)
        prompt=tok.batch_decode(tokens,skip_special_tokens=True)[0].strip()
        if not prompt:raise ValueError('Translation failed')
        prompts.append(prompt)
    del mt,tok
    gc.collect()
    dtype=(torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16) if gpu else torch.float32
    pipe=ZImagePipeline.from_pretrained('Tongyi-MAI/Z-Image-Turbo',torch_dtype=dtype,use_safetensors=True)
    if setup:return
    if gpu:pipe.enable_model_cpu_offload()
    for i,prompt in enumerate(prompts):
        desc=('Single detailed cinematic illustration of '+prompt+
              '. Strong foreground silhouette, atmospheric perspective, expressive lighting, coherent proportions, '
              'subject near center, no lettering, no watermark, no typography.')
        with torch.inference_mode():
            pic=pipe(prompt=desc,width=request['width'],height=request['height'],num_inference_steps=9,
                    guidance_scale=0.0,generator=torch.Generator('cpu').manual_seed(request['seed']+i)).images[0]
        pic.save(f'{i}.png')
        Path('progress').write_text(str(i+1))

if __name__=='__main__':
    run(json.loads(Path('job.json').read_text('utf8')))
