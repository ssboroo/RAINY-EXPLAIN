"""Source integrity + actual display audit, sharded for bounded Windows CI.

A passing sample does not certify every frame, baked-in texture, or narration
quality. No audio or remote network requests occur in the sampled browser.
"""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

import explainer_video as ev
import local_runtime as rt
from explainer_localization import EXACT_CAPTIONS, prepare_localized_demo
from template_mn_extra import DISPLAY_ONLY_CANDIDATES, EXTRA_UNTIMED


def audit(shard, shards, output, strict=False):
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    ids=sorted(item["id"] for item in ev.styles().values())
    assert len(ids)==133 and 0<=shard<shards
    assert set(ids)==set(EXACT_CAPTIONS)|set(DISPLAY_ONLY_CANDIDATES)
    node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
    if node is None:raise RuntimeError("Node.js unavailable")
    web=Path(__file__).with_name("web")
    results={}
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)
        for style_id in ids[shard::shards]:
            work=root/style_id
            work.mkdir()
            row={}
            try:
                meta_path=work/"source.json"
                rt.execute([node,str(web/"template_meta.mjs"),str(ev.ROOT),style_id,str(meta_path)],
                           work,lambda:None,timeout=120,logname="meta.log")
                meta=json.loads(meta_path.read_text("utf8"))
                if style_id in DISPLAY_ONLY_CANDIDATES:
                    row["source_kind"]="display_only"
                    row["source_meta_ok"]=not meta["captions"] and not meta["chapters"] and not meta["narration"]
                elif style_id in EXTRA_UNTIMED:
                    row["source_kind"]="untimed_narration"
                    row["source_meta_ok"]=meta["narration"]==" ".join(c[2] for c in EXACT_CAPTIONS[style_id])
                else:
                    row["source_kind"]="timed_cues"
                    cues=EXACT_CAPTIONS[style_id]
                    authored=meta["chapters"] if style_id=="clean-vector-explainer" else meta["captions"]
                    row["source_meta_ok"]=len(authored)==len(cues) and all(
                        abs(src["start"]-a)<.001 and abs(src["end"]-b)<.001 and src["text"]==en
                        for src,(a,b,en,mn) in zip(authored,cues))
                    if style_id=="clean-vector-explainer":
                        row["source_meta_ok"]=row["source_meta_ok"] and meta["narration"]==" ".join(c[2] for c in cues)
                row["source_cue_count"]=len(meta["chapters"] if style_id=="clean-vector-explainer" else meta["captions"])
            except (RuntimeError,TimeoutError,OSError,ValueError) as exc:
                row["source_error"]=str(exc)[:700]
                row["source_meta_ok"]=False
            try:
                target,_=prepare_localized_demo(ev.ROOT,style_id,work/"copy")
                audit_path=work/"display.json"
                rt.execute([node,str(web/"template_labels.mjs"),str(ev.ROOT),str(target),str(audit_path)],
                           work,lambda:None,timeout=180,logname="display.log")
                row["display"]=json.loads(audit_path.read_text("utf8"))
            except (RuntimeError,TimeoutError,OSError,ValueError) as exc:
                row["display"]={"audit_error":str(exc)[:700]}
            sample=row["display"]
            row["sample_ok"]=all(isinstance(sample.get(a,{}).get("labels"),list)
                    and not sample[a]["labels"] and sample[a].get("errors")==[]
                    and not sample[a].get("audit_error") for a in ("16:9","9:16"))
            results[style_id]=row
            print("AUDIT",style_id,"metadata",row["source_meta_ok"],"sample",row["sample_ok"],flush=True)
            (output/"coverage.json").write_text(json.dumps({"shard":shard,"shards":shards,
                "styles":results},ensure_ascii=False,indent=2),"utf8")
            shutil.rmtree(work)
    if strict and not all(r["sample_ok"] and r["source_meta_ok"] for r in results.values()):
        raise SystemExit("Some source metadata or sampled display checks remain incomplete; inspect coverage.json")
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--shard",type=int,required=True)
    parser.add_argument("--shards",type=int,default=4)
    parser.add_argument("--output",required=True)
    parser.add_argument("--strict",action="store_true")
    args=parser.parse_args()
    audit(args.shard,args.shards,args.output,args.strict)
