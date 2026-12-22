// Native Motion Canvas 2D scene and frame clock. Bundled at build time.
import {ReadOnlyTimeEvents} from "@motion-canvas/core/lib/scenes/timeEvents";
import {
  Logger, PlaybackManager, PlaybackState, PlaybackStatus, Stage, SharedWebGLContext,
  ValueDispatcher, Vector2, easeOutCubic, easeInOutCubic
} from '@motion-canvas/core';
import {makeScene2D, Circle, Rect, Txt, Img, Node} from '@motion-canvas/2d';

window.motionPlayer = async function (canvas, movie) {
  const [w,h] = movie.size;
  const short = Math.min(w,h), wide = w > h * 1.2;
  const size = new Vector2(w,h);
  const clock = new PlaybackManager();
  const logger = new Logger();
  const stage = new Stage();
  clock.state=PlaybackState.Rendering;
  clock.fps=30;
  stage.configure({size, resolutionScale:1, background:'#091327'});
  canvas.width=w;
  canvas.height=h;
  const context=canvas.getContext('2d');
  const spec=makeScene2D(function* (view) {
    for(const [i,clip] of movie.scenes.entries()){
      const color=clip.accent;
      const group=new Node({});
      view.add(group);
      const centerX=wide?w*.235:0;
      const centerY=wide?-h*.04:-h*.19;
      const art=new Node({x:centerX,y:centerY});
      group.add(art);
      const radius=short*(wide?.205:.168);
      const ring=new Circle({size:radius*2.54,stroke:color,lineWidth:short*.012,rotation:-90,end:0});
      const disc=new Circle({size:radius*2.22,fill:color,opacity:.1});
      art.add([disc,ring]);
      if(clip.photo){
        const ratio=clip.aspect||1;
        art.add(new Img({src:clip.photo,width:radius*1.9*Math.min(1,ratio),
                         height:radius*1.9/Math.max(1,ratio)}));
      }
      const bars=[];
      if(!clip.photo){
        for(let j=0;j<7;j++){
          const bar=new Rect({fill:color,x:(j-3)*radius*.212,width:radius*.125,
                              radius:radius*.06,opacity:.45+j*.09});
          bars.push(bar);
          art.add(bar);
        }
      }
      const width=wide?w*.42:w*.86;
      const x=wide?-w*.225:0, y=wide?-h*.045:h*.15;
      function label(text,width,maxSize,lines,props) {
        const fontSize=Math.min(maxSize,width*lines/Math.max(text.length*.7,1));
        return new Txt({text,fontFamily:'Arial',fontSize,fontWeight:700,fill:'#f5f8ff',
                        width,textWrap:true,textAlign:'center',...props});
      }
      const header=label(clip.title||clip.subtitle,width,short*.101,3,{x,y});
      const counter=label(String(i+1).padStart(2,'0')+'   /   '+String(movie.scenes.length).padStart(2,'0'),
                          short*.35,short*.027,1,{x:-w*.36,y:-h*.412,fill:color});
      group.add([header,counter]);
      if(movie.captions)group.add(label(clip.subtitle,w*.87,short*.039,3,
          {y:h*.376,fontWeight:500,fill:'#d3e0f5'}));
      const line=new Rect({fill:color,y:h*.485,height:short*.008});
      group.add(line);
      for(let f=0; f<clip.frames; f++){
        const t=f/clip.frames;
        const intro=easeOutCubic(Math.min(1,t*4.8));
        header.y(y+(1-intro)*short*.067);
        header.opacity(.25+.75*intro);
        art.scale(.75+.25*intro);
        ring.end(easeInOutCubic(Math.min(1,t*1.55)));
        line.width(w*t);line.x(w*(t-1)/2);
        bars.forEach((b,j)=>b.height(radius*(.16+intro*(.55+.48*Math.sin(j*1.37+t*9)))));
        yield;
      }
      group.remove();
    }
  });
  const scene=new spec.klass({...spec,name:'Rainy',onReplaced:new ValueDispatcher(spec),
    playback:new PlaybackStatus(clock),logger,size,resolutionScale:1,timeEventsClass:ReadOnlyTimeEvents,
    sharedWebGLContext:new SharedWebGLContext(logger),experimentalFeatures:false});
  clock.setup([scene]);
  await clock.reset();
  return async frame=>{
    if(frame!==clock.frame) await clock.seek(frame);
    await stage.render(clock.currentScene,clock.previousScene);
    context.drawImage(stage.finalBuffer,0,0);
  };
};
