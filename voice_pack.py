"""Make a portable local VITS config without editing the upstream model cache."""
from pathlib import Path
import json

def prepare(source,dest):
    src=Path(source).absolute()
    dest=Path(dest).absolute()
    dest.mkdir(parents=True,exist_ok=True)
    for name in ['best_model.pth','speakers.pth']:
        if not (src/name).is_file():raise FileNotFoundError(name)
        (dest/name).symlink_to(src/name)
    cfg=json.loads((src/'config.json').read_text())
    for obj in (cfg,cfg['model_args']):
        obj['speakers_file']=str(dest/'speakers.pth')
        obj['d_vector_file']=None
        # Reduce random duration drift when a lesson is regenerated.
        for name,limit in [('inference_noise_scale_dp',0.45),('inference_noise_scale',0.55)]:
            if isinstance(obj.get(name),(int,float)):
                obj[name]=min(obj[name],limit)
    (dest/'config.json').write_text(json.dumps(cfg,ensure_ascii=False))
    return str(dest)

if __name__=='__main__':
    import sys
    prepare(*sys.argv[1:])
