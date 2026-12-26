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
      const columns=[];
      const match=clip.subtitle.match(/(\d+(?:[.,]\d+)?)\s*%/);
      const amount=match?Math.min(1,parseFloat(match[1].replace(',','.'))/100):1;
      const recipe=clip.recipe||movie.recipe||'';
      if(recipe==='kinetic-type'||recipe==='editorial-story'||recipe==='editorial-split'||recipe==='hook-core-payoff'||recipe==='before-after'){
        view.fill(recipe==='editorial-split'?'#10243f':'#f3ead7');
      }else if(recipe==='liquid-fill'){
        view.fill('#06262c');
      }else if(recipe==='bars-3d'||recipe==='3d-orbit'||recipe==='3d-showcase'||recipe==='3d-card-stack'||recipe==='focus-week'){
        view.fill('#050814');
      }else if(recipe==='motion-timeline'||recipe==='three-step'){
        view.fill('#10160f');
      }else if(recipe==='bento-grid'||recipe==='saas-showcase'){
        view.fill('#0b1220');
      }
      if(recipe==='bars-3d'&&!clip.photo){
        disc.opacity(0);ring.opacity(0);
        const values=movie.scenes.map(scene=>{
          const metric=String(scene.metric||'');
          const found=metric.match(/(\d+(?:[.,]\d+)?)/)||String(scene.subtitle||'').match(/(\d+(?:[.,]\d+)?)\s*(?:сая|мянга|%|₮)/);
          return found?Number(found[1].replace(',','.')):1;
        });
        const peak=Math.max(...values,0.01);
        values.forEach((value,j)=>{
          const active=j===i;
          const h=radius*(.28+1.15*value/peak);
          const x=(j-(values.length-1)/2)*radius*.42;
          const side=new Rect({fill:active?'#1b2740':'#24324b',x:x+radius*.07,y:radius*.42,width:radius*.22,height:h,offset:new Vector2(0,1)});
          const top=new Rect({fill:active?'#ffffffcc':color,x:x+radius*.05,y:radius*.42-h,width:radius*.24,height:radius*.08,rotation:-18});
          const front=new Rect({fill:active?color:color,opacity:active?1:.62,x,y:radius*.42,width:radius*.24,height:h,offset:new Vector2(0,1),radius:radius*.03});
          columns.push({front,side,top,height:h});
          art.add([side,front,top]);
        });
      }else if(recipe==='liquid-fill'&&!clip.photo&&match){
        disc.opacity(0);ring.opacity(0);
        const tank=new Rect({width:radius*1.7,height:radius*1.7,stroke:color,lineWidth:short*.01,radius:radius*.12,fill:'#0d1730'});
        const wave=new Rect({width:radius*1.62,height:radius*1.62*amount,fill:color,opacity:.72,y:radius*.78,offset:new Vector2(0,1),radius:radius*.08});
        art.add([tank,wave]);
        art.add(new Txt({text:match[0],fontFamily:'Noto Sans, Segoe UI, Arial',fontSize:radius*Math.min(.62,3/match[0].length),fontWeight:700,fill:'#f9fcff'}));
        columns.push({wave,height:radius*1.62*amount});
      }else if(!clip.photo&&match){
        art.add(new Txt({text:match[0],fontFamily:'Noto Sans, Segoe UI, Arial',fontSize:radius*Math.min(.62,3/match[0].length),fontWeight:700,fill:'#f9fcff'}));
      }else if(!clip.photo&&clip.artwork&&clip.effect!=='waves'){
        art.add(new Img({src:clip.artwork,width:radius*1.28,height:radius*1.28}));
      }else if(!clip.photo){
        for(let j=0;j<7;j++){
          const bar=new Rect({fill:color,x:(j-3)*radius*.212,width:radius*.125,
                              radius:radius*.06,opacity:.45+j*.09});
          bars.push(bar);
          art.add(bar);
        }
      }
      const kinetic=recipe==='kinetic-type'||recipe==='editorial-story'||recipe==='editorial-split'||recipe==='hook-core-payoff'||recipe==='before-after';
      const stacked=recipe==='bars-3d'||recipe==='liquid-fill'||recipe==='bento-grid'||recipe==='3d-orbit'||recipe==='3d-showcase'||recipe==='motion-timeline'||recipe==='three-step';
      const width=kinetic||stacked?w*.82:(wide?w*.42:w*.86);
      const x=kinetic||stacked?0:(wide?-w*.225:0), y=kinetic?0:(stacked?-h*.38:(wide?-h*.045:h*.15));
      if(stacked){art.x(0);art.y(h*.04)}
      function label(text,width,maxSize,lines,props) {
        const fontSize=Math.min(maxSize,width*lines/Math.max(text.length*.7,1));
        return new Txt({text,fontFamily:'Noto Sans, Segoe UI, Arial',fontSize,fontWeight:700,
                        width,textWrap:true,textAlign:'center',fill:kinetic&&recipe!=='editorial-split'?'#1b2433':'#f5f8ff',...props});
      }
      const stars=[];
      for(let j=0;j<8;j++){
        const point=new Circle({size:short*(j%2?.009:.016),fill:color,opacity:.45+j*.055});
        art.add(point);stars.push(point);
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
        art.scale(.82+.18*intro);
        stars.forEach((point,j)=>{
          const a=j*Math.PI/4+t*.84,r=radius*(1.46+.085*Math.cos(t*6+j));
          point.x(Math.cos(a)*r);point.y(Math.sin(a)*r);
        });
        ring.end(amount*easeInOutCubic(Math.min(1,t*1.55)));
        line.width(w*t);line.x(w*(t-1)/2);
        bars.forEach((b,j)=>b.height(radius*(.16+intro*(.55+.48*Math.sin(j*1.37+t*9)))));
        columns.forEach(column=>{
          const grown=column.height*easeOutCubic(Math.min(1,t*1.7));
          if(column.front){column.front.height(grown);column.side.height(grown);column.top.y(radius*.42-grown)}
          if(column.wave)column.wave.height(grown);
        });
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
