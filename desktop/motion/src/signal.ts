import {makeScene2D, Circle, Rect} from '@motion-canvas/2d';
import {tween} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  view.fill('#0b132a');
  const bars = Array.from({length:65}, (_,i) => {
    const bar=new Rect({x:(i-32)*20,width:10,radius:5,fill:i%5?'#56ddd3':'#ffb87b'});
    view.add(bar);
    return bar;
  });
  const pulse=new Circle({size:22,fill:'#fffbe8'});
  view.add(pulse);
  yield* tween(4,t=>{
    const phase=t*Math.PI*2;
    bars.forEach((bar,i)=>{
      const envelope=Math.exp(-Math.pow((i-32)/19,2));
      bar.height(10+envelope*(190+110*Math.cos(i*.27+phase)+73*Math.sin(i*.74-phase*2)));
      bar.opacity(.28+envelope*.68);
    });
    pulse.position([Math.sin(phase)*250,Math.cos(phase)*210]);
  });
});
