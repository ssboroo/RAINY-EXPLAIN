// Static sky plates are built once per shot. All dimensions are canvas-relative.
export function sky(w,h,x,y,s,accent){
 const canvas=document.createElement('canvas')
 canvas.width=w;canvas.height=h
 const g=canvas.getContext('2d'),u=Math.min(w,h),tau=2*Math.PI
 const planet=['satellite','saturn'].includes(s.model)||(!s.model&&[1,16].includes(s.obj))
 const hills=['wind','solar','forest','castle'].includes(s.model)
 const urban=s.model==='city'
 function bloom(x,y,r,color){
   const grad=g.createRadialGradient(x,y,0,x,y,r)
   grad.addColorStop(0,color);grad.addColorStop(1,color.slice(0,7)+'00')
   g.fillStyle=grad;g.fillRect(x-r,y-r,r*2,r*2)
 }
 function dot(x,y,r,c){g.beginPath();g.arc(x,y,r,0,tau);g.fillStyle=c;g.fill()}
 const bg=g.createLinearGradient(0,0,0,h)
 const tone=hills?['#123342','#327577','#121f33']:planet?['#090e2c','#192651','#060a1f']:urban?['#101630','#483762','#0c172d']:['#101b35','#192942','#081427']
 bg.addColorStop(0,tone[0]);bg.addColorStop(.55,tone[1]);bg.addColorStop(1,tone[2])
 g.fillStyle=bg;g.fillRect(0,0,w,h)
 bloom(x,y,u*.69,accent+'46')
 let seed=931
 function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
 if(planet){
   for(let i=0;i<650;i++){
     const a=rnd()*w,b=rnd()*h,r=.0004+.00145*rnd()**6
     if(r>.00155)bloom(a,b,r*u*7,'#7ecfffad')
     dot(a,b,u*r,'#dff7ffb0')
   }
   if(s.model==='satellite'){
     const r=w*1.12,cx=w*.97,cy=h*.69+r
     const a=g.createRadialGradient(cx,cy,r*.78,cx,cy,r*1.025)
     ;[[0,'#030919'],[.78,'#133876'],[.88,'#267bc4'],[.897,'#b1faff'],[.91,'#359aff77'],[1,'#3288ff00']].forEach(([p,c])=>a.addColorStop(p,c))
     dot(cx,cy,r*1.025,a)
   }
 }else if(hills||urban){
   const sunX=x+u*.24,sunY=y-u*.192
   bloom(sunX,sunY,u*.33,urban?'#ff73886a':'#ffca795f')
   if(s.model!=='solar')dot(sunX,sunY,u*.083,urban?'#ffb39687':'#ffe5afaa')
   for(let j=0;j<4;j++){
     g.fillStyle=(urban?['#34345c','#23234a','#1a2041','#10192f']:['#407780','#326675','#1b4757','#123342'])[j]
     const base=y+u*(j*.077-.02)
     if(urban){
       for(let a=0;a<w;){
         const width=u*(.014+.039*rnd()),top=base-u*rnd()*.175
         g.fillRect(a,top,width,h);a+=width+.7
       }
     }else{
       g.beginPath();g.moveTo(0,h)
       for(let a=0;a<=w+u*.016;a+=u*.016)
         g.lineTo(a,base-u*(.057*Math.sin(a/u*9+j*1.2)+.025*Math.cos(a/u*17+j)+.014*rnd()))
       g.lineTo(w,h);g.closePath();g.fill()
     }
   }
 }else{
   for(let i=0;i<180;i++)dot(rnd()*w,rnd()*h,u*.0012,accent+'38')
 }
 const shade=g.createLinearGradient(0,0,w>h*1.24?w*.7:0,w>h*1.24?0:h)
 if(w>h*1.24){shade.addColorStop(0,'#060f20ff');shade.addColorStop(.5,'#081324e0');shade.addColorStop(1,'#06132700')}
 else {shade.addColorStop(0,'#06132740');shade.addColorStop(.42,'#08132400');shade.addColorStop(.66,'#071326eb');shade.addColorStop(1,'#061327')}
 g.fillStyle=shade;g.fillRect(0,0,w,h)
 return canvas
}
