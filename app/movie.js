// One AVC track, length-prefixed NAL units, no B-frame reordering.
function mp4(samples,config,w,h,fps){
  const bytes=(...n)=>new Uint8Array(n);
  const u16=n=>bytes(n>>>8,n);
  const u32=n=>bytes(n>>>24,n>>>16,n>>>8,n);
  const zero=n=>new Uint8Array(n);
  const txt=s=>new TextEncoder().encode(s);
  function join(...arr){const b=new Uint8Array(arr.reduce((v,x)=>v+x.length,0));let i=0;for(const x of arr){b.set(x,i);i+=x.length}return b}
  const box=(name,...data)=>join(u32(8+data.reduce((s,v)=>s+v.length,0)),txt(name),...data);
  const full=(name,flag,...data)=>box(name,u32(flag),...data);
  const one=u32(1),nil=u32(0);
  const ftyp=box('ftyp',txt('isom'),u32(512),txt('isomiso2avc1mp41'));
  const matrix=join(u32(65536),zero(12),u32(65536),zero(12),u32(1073741824));
  const t=u32(samples.length);
  const mvhd=full('mvhd',0,zero(8),u32(fps),t,u32(65536),u16(256),zero(10),matrix,zero(24),u32(2));
  const tkhd=full('tkhd',7,zero(8),one,nil,t,zero(16),matrix,u32(w<<16),u32(h<<16));
  const mdhd=full('mdhd',0,zero(8),u32(fps),t,u16(0x35ee),zero(2));
  const hdlr=full('hdlr',0,nil,txt('vide'),zero(12),txt('Rainy Explain\0'));
  const dinf=box('dinf',full('dref',0,one,full('url ',1)));
  const avc=box('avc1',zero(6),u16(1),zero(16),u16(w),u16(h),u32(72<<16),u32(72<<16),nil,u16(1),zero(32),u16(24),u16(65535),box('avcC',new Uint8Array(config)));
  const keys=samples.flatMap((s,i)=>s.key?[u32(i+1)]:[]);
  const stbl=box('stbl',full('stsd',0,one,avc),full('stts',0,one,t,one),
    full('stss',0,u32(keys.length),...keys),full('stsc',0,one,one,t,one),
    full('stsz',0,nil,t,...samples.map(s=>u32(s.data.length))),full('stco',0,one,u32(ftyp.length+8)));
  const minf=box('minf',full('vmhd',1,zero(8)),dinf,stbl);
  const moov=box('moov',mvhd,box('trak',tkhd,box('mdia',mdhd,hdlr,minf)));
  return new Blob([ftyp,u32(8+samples.reduce((a,b)=>a+b.data.length,0)),txt('mdat'),...samples.map(s=>s.data),moov],{type:'video/mp4'});
}
async function encode(canvas,duration,draw,progress,aborted){
  const w=canvas.width,h=canvas.height,fps=30,n=Math.round(duration*fps),samples=[];
  let config,error;
  const opts={codec:'avc1.420028',width:w,height:h,framerate:fps,bitrate:8000000,latencyMode:'quality',avc:{format:'avc'}};
  if(!window.VideoEncoder||!(await VideoEncoder.isConfigSupported(opts)).supported)throw Error('MP4 кодлогч олдсонгүй. Windows хувилбарыг ашиглана уу.');
  const enc=new VideoEncoder({output(chunk,meta){
    config=meta.decoderConfig?.description||config;
    const data=new Uint8Array(chunk.byteLength);chunk.copyTo(data);
    samples.push({key:chunk.type==='key',data});
  },error:e=>error=e});
  try{
    enc.configure(opts);
    for(let i=0;i<n;i++){
      if(aborted())return;
      if(error)throw error;
      await draw(i/fps);
      const frame=new VideoFrame(canvas,{timestamp:Math.round(i*1e6/fps)});
      enc.encode(frame,{keyFrame:i%60===0});frame.close();
      if(i%4===0||enc.encodeQueueSize>5){progress(i/n); do{await new Promise(r=>setTimeout(r,4))}while(enc.encodeQueueSize>5&&!error&&!aborted())}
    }
    await enc.flush();
    if(error||samples.length!==n||!config)throw Error('Видеог бүрэн кодолж чадсангүй.');
    return mp4(samples,config,w,h,fps);
  }finally{if(enc.state!=='closed')enc.close()}
}
