"""Render each installed engine without PATH tools, external services or credentials."""
from pathlib import Path
import hashlib
import json
import subprocess
import tempfile
import wave

import creative_engine as creative
import local_runtime as rt
from workspace import Session, fresh, normalize
from media_assets import LAYERS

from director import MODES
KINDS=(*MODES,"motion-canvas","manim","code2video","hyperframes","givemotion")


def verify(output):
    output.mkdir(exist_ok=True,parents=True)
    status=creative.engine_status()
    print(status,flush=True)
    if not all(status[k] for k in (*KINDS,"canvas")):
        raise RuntimeError(str(status))
    if rt.FROZEN and not rt.LLAMA.is_file():
        raise RuntimeError("Missing llama-completion.exe")
    if rt.GGUF.is_file():
        raise RuntimeError("Installer must not bundle a Qwen GGUF")
    digest=""
    model=rt.selected_model()
    if model:
        with model.open("rb") as stream:
            digest=hashlib.file_digest(stream,"sha256").hexdigest()
    lines=["Өглөөний кофе.", "Хямдрал 20%."]
    plan=creative.local_plan("Кофе",lines) if rt.installed_model() else creative.heuristic_plan("Кофе",lines)
    assert [s["subtitle"] for s in plan]==lines and plan[1]["title"]=="20%"
    doc=fresh("Кофе",lines)
    doc["scenes"]=plan
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        session=Session(work)
        if rt.FROZEN:
            from engine import OFFLINE_VOICE
            from sonur import ready
            pack = doc["voice"] - OFFLINE_VOICE if OFFLINE_VOICE <= doc["voice"] < OFFLINE_VOICE + 6 else 0
            if not ready(pack):
                raise RuntimeError("Missing installed Rainy Mongolian voice")
        else:
            # Preflight runs before the voice pack is added to the installer.
            from engine import RECORD_VOICE
            doc["voice"]=RECORD_VOICE
            for i,s in enumerate(doc["scenes"]):
                name=work/f"tone{i}.wav"
                subprocess.run([str(rt.ROOT/"ffmpeg.exe"),"-v","error","-f","lavfi","-i",
                                f"sine={440+i*110}:duration=0.65",str(name)],check=True)
                s["record"]=str(name)
        # Check imported SVG and an icon through every rendering path.
        badge=work/"badge.svg"
        badge.write_text('<svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">'
                         '<circle cx="50" cy="50" r="45" fill="#ffad52"/>'
                         '<path d="M39 30L72 50L39 70Z" fill="#1c1937"/></svg>',encoding="utf8")
        doc["scenes"][0].update(asset=str(badge),anchor=2,scale=14,endAnchor=0,ease=1,cue=70,gain=95)
        doc["scenes"][1].update(symbol="gift",anchor=2,scale=14,opacity=85)
        doc.update(profile="clear",pitch=1,pause=6)
        doc=normalize(doc)
        doc["size"]=[640,360]
        sample=session.preview_voice(doc,0)
        with wave.open(str(session.sample),"rb") as wave_in:
            preview_frames=wave_in.getnframes()
            preview=wave_in.readframes(preview_frames)
        report={"preview_seconds":sample["seconds"],"model":plan,"qwen_sha256":digest,"voice":doc["voice"],"engines":{}}
        errors=[]
        for kind in ("mp4",*KINDS,"auto-film"):
            try:
                path=output/(kind+".mp4")
                print("Rendering",kind,flush=True)
                session.export(doc,path,kind)
                streams=json.loads(subprocess.check_output([
                    str(rt.ROOT/"ffprobe.exe"),"-v","error","-show_entries",
                    "stream=codec_name,width,height,nb_frames,duration,avg_frame_rate","-of","json",str(path)]))["streams"]
                assert [v["codec_name"] for v in streams]==["h264","aac"],streams
                assert streams[0]["avg_frame_rate"]=="30/1",streams
                with wave.open(str(path.with_suffix(".wav")),"rb") as audio:
                    assert audio.getframerate()==48000 and audio.getnframes()%1600==0
                    total=audio.getnframes()//1600
                    assert any(preview) and audio.readframes(preview_frames)==preview, "Preview mismatch"
                assert abs(int(streams[0]["nb_frames"])-total)<=1,streams
                assert abs(float(streams[1]["duration"])-total/30)<.06,streams
                captions=path.with_suffix(".srt").read_text(encoding="utf-8-sig").strip().split("\n\n")
                assert [cue.splitlines()[-1] for cue in captions]==lines
                assert streams[0]["width"]==640 and streams[0]["height"]==360
                # Verify actual frames and a visible cut, not only a playable container.
                data=subprocess.check_output([str(rt.ROOT/"ffmpeg.exe"),"-v","error","-i",str(path),
                        "-vf","scale=64:36,format=gray","-f","rawvideo","-"])
                tiles=[data[i*2304:(i+1)*2304] for i in (total//4,3*total//4)]
                assert all(max(tile)-min(tile)>30 for tile in tiles) and tiles[0]!=tiles[1]
                if kind=="motion-canvas":
                    session.permit(path,LAYERS)
                    assert session.visual(str(path)).startswith("clips/")
                preview_file=session.clips[session.playable(path)]
                codecs=subprocess.check_output([str(rt.ROOT/'ffprobe.exe'),'-v','error','-show_entries',
                            'stream=codec_name','-of','csv=p=0',str(preview_file)]).decode()
                assert 'vp8' in codecs and 'opus' in codecs,codecs
                report["engines"][kind]=streams
                print(kind,streams,flush=True)
            except Exception as e:
                errors.append(kind+" "+repr(e))
                print(errors[-1],flush=True)
        from objects3d import generate,export_glb
        parts=generate('A blue toy truck with box body and four black wheels',session.check)
        export_glb('custom',parts,output/'truck.glb')
        report['generated_parts']=len(parts)
        if rt.FROZEN:
            # Ship a portable editable example alongside the installed-app report.
            sample_doc=fresh("Ачааны машин",["Ачааны машин барааг нэг газраас нөгөө газарт хүргэдэг.",
                                             "Эхний алхам бол ачаагаа тэвшин дээр зөв байрлуулах юм."])
            sample_doc.update(profile="clear",pause=10)
            sample_doc["scenes"][0].update(action58='drive',model3d="custom",parts=parts,effect="route")
            sample_doc["scenes"][1].update(effect="flow",title="Ачаагаа байрлуулах")
            sample_doc=normalize(sample_doc)
            sample_doc["size"]=[1280,720]
            (output/"Rainy-Truck.rainy").write_text(json.dumps(sample_doc,ensure_ascii=False,indent=2),encoding="utf8")
            session.export(sample_doc,output/"Rainy-Truck.mp4","auto-film")
            import generation
            reference=work/'ref58.wav'
            subprocess.run([str(rt.ROOT/'ffmpeg.exe'),'-y','-nostdin','-v','error','-i',str(output/'Rainy-Truck.wav'),'-af','apad','-t','5','-ac','1','-ar','22050',str(reference)],check=True)
            session.reference=str(reference)
            voice_test=normalize(fresh('Дотоод уншлага',['Энэ бол өөр өгүүлбэрийн туршилт.']))
            voice_test['scenes'][0]['speaker']=1
            converted=generation.generate(session,voice_test,dict(consent=True,reference=str(reference)),'voice')
            via=Path(converted[0][1])
            generation.verify_wav(via)
            assert via.read_bytes()!=reference.read_bytes()
            (output/'Rainy-Voice-5.8.wav').write_bytes(via.read_bytes())
            report['local_timbre']=True
            import autodirect
            demo=fresh('Монгол орны дөрвөн улирал',[
                'Хавар талд цэцэг дэлгэрнэ.',
                'Зуны ногоон талд малчин айл зусна.',
                'Намар модны навч шарлана.',
                'Өвөл уулын орой цасанд хучигдана.'])
            shots=[{} for _ in demo['scenes']]
            result=autodirect.design(demo,shots,session.check,session.progress_to)
            assert result['created']==4,result
            for s,plan in zip(demo['scenes'],shots):
                s.update(plan)
            demo['size']=[1280,720]
            demo['profile']='clear'
            demo=normalize(demo)
            (output/'Rainy-Seasons-5.8.rainy').write_text(json.dumps(demo,ensure_ascii=False,indent=2),'utf8')
            session.export(demo,output/'Rainy-Seasons-5.8.mp4','auto-film')
            report['seasonal_scenes']=len(shots)
        report["errors"]=errors
        (output/"offline.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        if errors:
            raise RuntimeError("\n".join(errors))


if __name__=="__main__":
    verify(Path("preflight").resolve())
