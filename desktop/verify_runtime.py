"""Validate the installed single-model Explainer pipeline without paid services."""
from pathlib import Path
import hashlib
import json
import subprocess
import shutil
import tempfile
import wave

import local_runtime as rt
import explainer_video as ev
import explainer_director as director
from workspace import Session,normalize
from engine import RECORD_VOICE,OFFLINE_VOICE
from explainer_localization import narration_cues,localize_html

def probe(path):
    return json.loads(subprocess.check_output([str(rt.ROOT/"ffprobe.exe"),"-v","error",
        "-show_entries","stream=codec_name,width,height,nb_frames,duration,avg_frame_rate","-of","json",str(path)]))["streams"]

def verify(output):
    output=Path(output)
    output.mkdir(exist_ok=True,parents=True)
    director.require()
    with rt.GGUF.open("rb") as model:
        digest=hashlib.file_digest(model,"sha256").hexdigest()
    if digest!="7f4030143c1c477224c5434f8272c662a8b042079a0a584f0a27a1684fe2e1fa":
        raise RuntimeError("Unexpected Qwen3 0.6B model")
    if len(list(rt.ROOT.rglob("*.gguf")))!=1:
        raise RuntimeError("Expected exactly one bundled local GGUF")
    assert len(ev.styles())==133 and len({v["station"] for v in ev.styles().values()})==8
    lines=["Нар бол од.","Дэлхий нарыг тойрон эргэдэг."]
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp);session=Session(work)
        # The native editor's short single-scene prompt previously produced
        # a readable but near-static vector orbit in BOTH aspect ratios.
        # Run the exact duration and chosen style through the pinned QA gate
        # before the expensive Windows packaging stage, without weakening it.
        short=director.create_project("Нарны аймаг","Дэлхий нарыг тойрон эргэдэг.",session.check,
                                      "explainer:kurzgesagt-cosmos")
        short_shot=short["scenes"][0]["explainerShot"]
        assert short_shot["subject"]=="planet"
        target=work/"short-orbit.html"
        source=Path(ev.__file__).with_name("web")/"explainer_scene.html"
        content=json.dumps(ev.payload(short,[73],short["template"],shots=[short_shot]),ensure_ascii=False).replace("<","\\u003c")
        target.write_text(source.read_text("utf8").replace("/*RAINY_PAYLOAD*/",content),encoding="utf8")
        node=str(rt.NODE) if rt.NODE.is_file() else shutil.which("node")
        rt.execute([node,str(ev.ROOT/"core/render/readcheck.mjs"),str(target),"--aspect","both"],work,session.check,
                   timeout=300,logname="short-orbit-qa.json")
        short_qa=json.loads((work/"short-orbit-qa.json").read_text("utf8"))
        assert short_qa["passed"] and all(v["maxMotionDiff"]>=1.2 for v in short_qa["aspects"].values())
        print("Short shot QA",json.dumps(short_qa["aspects"]),flush=True)
        # Real Qwen inference, no mocked responses; Romanized Mongolian and chosen portrait aspect.
        doc=director.create_project("narny aimag 9:16","\n".join(lines),session.check)
        assert doc["size"]==[1080,1920]
        assert [s["subtitle"] for s in doc["scenes"]]==lines
        assert all(s["explainerShot"]["subject"]=="planet" for s in doc["scenes"])
        assert ev.styles()[doc["template"]]["station"]=="06-science-3d"
        # Also exercise idea-only narration with a verified local knowledge card.
        facts=director.narrate("Нарны аймаг",doc["template"],session.check)
        assert len(facts)>=4 and len(set(facts))==len(facts)
        if rt.FROZEN:
            doc["voice"]=OFFLINE_VOICE
        else:
            # The preflight precedes voice install. Use a recorded test tone,
            # not an online voice service.
            doc["voice"]=RECORD_VOICE
            for i,s in enumerate(doc["scenes"]):
                name=work/f"tone{i}.wav"
                subprocess.run([str(rt.ROOT/"ffmpeg.exe"),"-v","error","-f","lavfi","-i",
                                f"sine={440+i*110}:duration=0.65",str(name)],check=True)
                s["record"]=str(name)
        doc=normalize(doc)
        report={"styles":len(ev.styles()),"model_sha256":digest,"skill_sha256":director.fingerprint(),
                "prompt_only_script":facts,"plan":doc["scenes"],"short_orbit_qa":short_qa["aspects"],"engines":{}}
        for name,size in (("explainer-wide",[640,360]),("explainer-portrait",[360,640])):
            doc["size"]=size
            path=output/(name+".mp4")
            print("Rendering",name,flush=True)
            session.export(doc,path,"explainer-video")
            streams=probe(path)
            assert [v["codec_name"] for v in streams]==["h264","aac"],streams
            assert [streams[0]["width"],streams[0]["height"]]==size,streams
            assert streams[0]["avg_frame_rate"]=="30/1"
            with wave.open(str(path.with_suffix(".wav")),"rb") as audio:
                assert audio.getframerate()==48000 and audio.getnframes()%1600==0
                total=audio.getnframes()//1600
            assert abs(int(streams[0]["nb_frames"])-total)<=1,streams
            assert abs(float(streams[1]["duration"])-total/30)<.10,streams
            cues=path.with_suffix(".srt").read_text(encoding="utf-8-sig").strip().split("\n\n")
            assert [cue.splitlines()[-1] for cue in cues]==lines
            # A real video should contain nonempty, changing frames.
            data=subprocess.check_output([str(rt.ROOT/"ffmpeg.exe"),"-v","error","-i",str(path),
                 "-vf","scale=64:36,format=gray","-f","rawvideo","-"])
            tiles=[data[i*2304:(i+1)*2304] for i in (total//4,3*total//4)]
            assert all(len(tile)==2304 and max(tile)-min(tile)>30 for tile in tiles)
            assert tiles[0]!=tiles[1]
            report["engines"][name]=streams
        # All source HTML copies can be localized, and a fully translated
        # representative original must export actual Mongolian audio.
        coverage=[]
        for key,item in ev.styles().items():
            text=(ev.ROOT/"styles"/item["id"]/"demo/index.html").read_text("utf8")
            translated,meta=localize_html(text,item)
            assert "RAINY_MN_UNTRANSLATED" in translated
            assert meta["narration"]
            coverage.append({"id":item["id"],"source_transcript_translated":meta["source_transcript_translated"],"source_display_only_candidate":meta["source_display_only_candidate"]})
        # Compare the newly curated cues with the real upstream browser
        # metadata, not just text literals or the style catalog.
        if not rt.FROZEN:
            from template_mn_extra import PASS3_CAPTIONS,PASS4_CAPTIONS,PASS4_UNTIMED,PASS5_UNTIMED,DISPLAY_ONLY_CANDIDATES,PASS7_CAPTIONS,PASS8_CAPTIONS,PASS8_UNTIMED
            inspect=Path(ev.__file__).with_name("web")/"template_meta.mjs"
            for style_id,cues in {**PASS3_CAPTIONS,**PASS4_CAPTIONS,**PASS4_UNTIMED,**PASS5_UNTIMED,**PASS7_CAPTIONS,**PASS8_CAPTIONS,**PASS8_UNTIMED}.items():
                meta=work/(style_id+"-source-meta.json")
                rt.execute([node,str(inspect),str(ev.ROOT),style_id,str(meta)],work,session.check,
                           timeout=90,logname=style_id+"-metadata.log")
                metadata=json.loads(meta.read_text("utf8"))
                if style_id in PASS4_UNTIMED or style_id in PASS5_UNTIMED or style_id in PASS8_UNTIMED:
                    # Complete narration text, not a claim of exact timestamps.
                    assert metadata["narration"]==" ".join(c[2] for c in cues),(style_id,metadata["narration"])
                else:
                    authored=metadata["captions"]
                    assert len(authored)==len(cues),(style_id,len(authored),len(cues))
                    for original,(start,end,source_text,translation) in zip(authored,cues):
                        assert (abs(original["start"]-start)<.001 and abs(original["end"]-end)<.001
                                and original["text"]==source_text),(style_id,original,source_text)
                print("Verified source cue metadata",style_id,len(cues),flush=True)
            for style_id in DISPLAY_ONLY_CANDIDATES:
                meta=work/(style_id+"-source-meta.json")
                rt.execute([node,str(inspect),str(ev.ROOT),style_id,str(meta)],work,session.check,
                           timeout=90,logname=style_id+"-metadata.log")
                metadata=json.loads(meta.read_text("utf8"))
                assert not metadata["captions"] and not metadata["narration"],(style_id,metadata)
                print("Verified source has display text only",style_id,flush=True)
            # Collect actual suppressed text at 12 key samples in BOTH ratios.
            # This is a diagnostic queue, not a claim of full frame coverage.
            from explainer_localization import prepare_localized_demo
            audit=Path(ev.__file__).with_name("web")/"template_labels.mjs"
            queues={}
            for style_id in {**PASS4_CAPTIONS,**PASS4_UNTIMED,**PASS5_UNTIMED,**PASS7_CAPTIONS,**PASS8_CAPTIONS,**PASS8_UNTIMED,**DISPLAY_ONLY_CANDIDATES}:
                dest=work/("labels-"+style_id)
                target,_=prepare_localized_demo(ev.ROOT,style_id,dest)
                out=work/(style_id+"-labels.json")
                try:
                    args=[node,str(audit),str(ev.ROOT),str(target),str(out)]
                    if style_id in {"sports-telestrator","wealth-compounding"}:
                        args.append(str(output/"localization-frames"/style_id))
                    rt.execute(args,work,session.check,
                               timeout=180,logname=style_id+"-labels.log")
                    queues[style_id]=json.loads(out.read_text("utf8"))
                except InterruptedError:raise
                except (RuntimeError,TimeoutError,OSError,ValueError) as error:
                    queues[style_id]={"audit_error":str(error)[:500]}
                print("Mongolian display audit",style_id,json.dumps(queues[style_id],ensure_ascii=False),flush=True)
                (output/"localization-audit.json").write_text(json.dumps(queues,ensure_ascii=False,indent=2),"utf8")
            for style_id in ("sports-telestrator","wealth-compounding"):
                entry=queues[style_id]
                for aspect in ("16:9","9:16"):
                    check=entry.get(aspect,{})
                    assert not check.get("audit_error") and check.get("errors")==[] and check.get("changingFrames") and check.get("cyrillicFrames",0)>0,(style_id,aspect,check)
        report["source_display_only_candidate_count"]=sum(v["source_display_only_candidate"] for v in coverage)
        report["localized_templates"]=len(coverage)
        report["exact_source_narration_count"]=sum(v["source_transcript_translated"] for v in coverage)
        demo=output/"mongolian-template.mp4"
        template=normalize(ev.demo_project("explainer:kurzgesagt-cosmos"))
        template["size"]=[640,360]
        assert narration_cues(ev.styles()[template["template"]])[1]
        session.export(template,demo,"explainer-demo")
        report["engines"]["mongolian-template"]=probe(demo)
        assert [v["codec_name"] for v in report["engines"]["mongolian-template"]]==["h264","aac"]
        assert demo.with_suffix(".wav").is_file() and demo.with_suffix(".srt").is_file()
        assert "солонго" in demo.with_suffix(".srt").read_text("utf-8-sig").casefold()
        if rt.FROZEN:
            sample=dict(doc,size=[1920,1080])
            (output/"Rainy-Explainer.rainy").write_text(json.dumps(sample,ensure_ascii=False,indent=2),encoding="utf8")
        (output/"offline.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        print("Verified",len(ev.styles()),"styles, Qwen prompt and 2 aspect exports",flush=True)

if __name__=="__main__":
    verify(Path("preflight").resolve())
