"""Make a portable local VITS config without editing the upstream model cache."""
from pathlib import Path
import json

def prepare(source,dest,length=None,noise=None,rhythm=None):
    src=Path(source).absolute()
    dest=Path(dest).absolute()
    dest.mkdir(parents=True,exist_ok=True)
    for name in ['best_model.pth','speakers.pth']:
        if not (src/name).is_file():raise FileNotFoundError(name)
        (dest/name).symlink_to(src/name)
    cfg=json.loads((src/'config.json').read_text(encoding="utf-8"))
    for obj in (cfg,cfg['model_args']):
        obj['speakers_file']=str(dest/'speakers.pth')
        obj['d_vector_file']=None
    for key,value in [('length_scale',length),('inference_noise_scale',noise),('inference_noise_scale_dp',rhythm)]:
        if value is not None:cfg['model_args'][key]=value
    (dest/'config.json').write_text(json.dumps(cfg,ensure_ascii=False))
    return str(dest)

if __name__=='__main__':
    import sys
    prepare(*sys.argv[1:])
