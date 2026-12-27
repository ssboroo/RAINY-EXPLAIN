window.rainyWeather=function(g,W,H,sky,seconds){
  const rain=/бороо|rainfall|raining/i.test(sky),snow=/цас ор|цас буд|цасан ширхэг|snowfall/i.test(sky);
  const stars=/одод|одтой|starry/i.test(sky);
  if(rain||snow||stars){
    g.save();g.fillStyle=g.strokeStyle='#fff';
    for(let k=0;k<115;k++){
      const d=.35+.65*((k*79)%113)/113;
      const drift=rain?-120: snow?25+10*Math.sin(seconds+k):0;
      const x=((k*.618034*W+drift*d*seconds)%W+W)%W;
      const y=(k*.414214*H+(rain?980:snow?110:0)*seconds*d)%H;
      g.globalAlpha=rain?.18*d:snow?.64*d:.6*d*(.5+.5*Math.sin(seconds*2+k));
      g.beginPath();
      if(rain){g.lineWidth=d;g.moveTo(x,y);g.lineTo(x-3*d,y+24*d);g.stroke()}
      else{g.arc(x,snow?y:y*.45,(snow?3:1.8)*d,0,Math.PI*2);g.fill()}
    }
    g.restore();
  }
};
