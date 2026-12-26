"""Render Mongolian text where the original demo uses Latin-only vector alphabets."""
import json
subtitles={
14:{
'Laptop too':'Зөөврийн компьютер','loud?':'чанга дуугарав уу?','But hey...':'Харин одоо…','Dead silent.':'Таг чимээгүй.','No noise.':'Дуугүй боллоо.','Genius.':'Мэргэн санаа!','OFF':'УНТР.','ON':'АСААХ','A "simple" fix':'«Хялбар» засвар','Fan off.':'Сэнс унтарлаа.','Fan on.':'Сэнс ажиллана.','One switch.':'Ганц товч.','Three problems.':'Гурван асуудал.','No airflow.':'Агаар сэлгэхгүй.','Heat builds.':'Халж эхэлнэ.','To cool off,':'Хөрөхийн тулд','the CPU slows.':'процессор удааширна.','Still hot?':'Халуун хэвээр үү?','It shuts down.':'Өөрөө унтарна.','Uh oh...':'Ээ дээ…','Hot.':'Хална.','Slow.':'Гацна.','Dead.':'Унтарна.'},
56:{
'BECOMES':'ХЭР ӨСӨХ ВЭ?','$200 BECOMES':'$200 ХЭР ӨСӨХ ВЭ?','40 YEARS AT 8% A YEAR':'ЖИЛИЙН 8 ХУВИЙН ХҮҮТЭЙ 40 ЖИЛ','HOW TO':'ХӨРӨНГӨӨ','ACTUALLY':'ХЭРХЭН','BUILD':'ӨСГӨХ','WEALTH':'ВЭ?','HOW TO ACTUALLY':'ХӨРӨНГӨӨ ХЭРХЭН','BUILD WEALTH':'ӨСГӨХ ВЭ?','ONE PAYCHECK':'НЭГ САРЫН ЦАЛИН','INVESTED':'ХАДГАЛСАН','SPENT':'ЗАРЦУУЛСАН','INTEREST EARNS INTEREST':'ХҮҮГЭЭС ХҮҮ БОДНО','INTEREST':'ХҮҮГЭЭС','EARNS INTEREST':'ХҮҮ БОДНО','AT 8% A YEAR':'ЖИЛИЙН 8%','DEPOSIT':'ХАДГАЛАМЖ','STARTING BALANCE':'ЭХНИЙ ҮЛДЭГДЭЛ','NO NEW DEPOSITS':'ДАХИН ОРЛОГО ХИЙХГҮЙ','8% A YEAR':'ЖИЛИЙН 8%','ONE $200 DEPOSIT':'АНХНЫ $200','$200 DEPOSIT':'АНХНЫ $200','START':'ЭХЛЭЛ','WHEN INTEREST':'ХҮҮ ХЭЗЭЭ','PASSES $200':'$200 ДАВАХ ВЭ?','WHEN INTEREST PASSES $200':'ХҮҮ ХЭЗЭЭ $200 ДАВАХ ВЭ?'},
57:{
'HOW THE':'ЗЭЭЛИЙН','CREDIT CYCLE':'МӨЧЛӨГ','WORKS':'ГЭЖ ЮУ ВЭ?','HOW THE CREDIT':'ЗЭЭЛИЙН МӨЧЛӨГ','CYCLE WORKS':'ГЭЖ ЮУ ВЭ?','INTEREST':'ЗЭЭЛИЙН ХҮҮ','RATES FALL':'БУУРНА','CREDIT':'ЗЭЭЛ','EXPANDS':'НЭМЭГДЭНЭ','PRICES':'ҮНЭ','CLIMB':'ӨСНӨ','RATES':'ХҮҮ','RISE':'НЭМЭГДЭНЭ','THE CREDIT CYCLE':'ЗЭЭЛИЙН МӨЧЛӨГ','SPENDING':'ЗАРДАЛ','INFLATION':'ИНФЛЯЦ','ASSETS':'ХӨРӨНГӨ'},
58:{
'RICH DAD':'ХУРИМТЛУУЛАХ','POOR DAD':'ЗАРЦУУЛАХ','ONE PAYCHECK':'НЭГ ЦАЛИН','TWO PATHS':'ХОЁР ЗАМ','CAR LOAN':'МАШИНЫ ЗЭЭЛ','CASH OUT':'ЗАРЛАГА','SHARES':'ХУВЬЦАА','CASH IN':'ОРЛОГО','DIVIDENDS':'НОГДОЛ АШИГ','REINVESTED':'ДАХИН ХӨРӨНГӨ ОРУУЛАХ','ASSETS':'ХӨРӨНГӨ','LIABILITIES':'ӨР ТӨЛБӨР'},
119:{
'DO MORE':'ИХ ҮР ДҮНД','BY':'ЯАЖ','DOING':'ХҮРЭХ','LESS':'ВЭ?','DO MORE BY':'ИХ ҮР ДҮНД ЯАЖ','OF TASKS':'АЖИЛ','OF RESULTS':'ҮР ДҮН','FOUR':'ДӨРВӨН','WEIGHTS':'АЧАА','ONE':'НЭГ','BALL':'БӨМБӨГ','MORE':'УРТ','LEVERAGE':'ХӨШҮҮРЭГ','FIND YOUR':'ГОЛ АЖЛАА ОЛ'},
124:{
'CLASSICAL PHYSICS':'СОНГОДОГ ФИЗИК','RELATIVITY':'ХАРЬЦАНГУЙН ОНОЛ','QUANTUM PHYSICS':'КВАНТ ФИЗИК','PHILOSOPHY':'ГҮН УХААН','THE FUTURE':'ИРЭЭДҮЙ','SEA OF':'ТАНИАГҮЙ','IGNORANCE':'ЕРТӨНЦ','THE':'ФИЗИК','MAP':'ШИНЖЛЭХ УХААНЫ','OF':'ГАЗРЫН','PHYSICS':'ЗУРАГ','THE MAP':'ФИЗИКИЙН'},
132:{
'GOAL!':'ГООЛ!','POSITIONAL PLAY':'БАЙРЛАЛЫН ТОГЛОЛТ','HOLD THE WIDTH':'ЖИГҮҮРЭЭ БАРЬ','DRAW THE MARKER':'ХАМГААЛАГЧИЙГ ТАТ','OPEN THE LANE':'ЗАЙ ГАРГА','THE FINISH':'ЦОХИЛТ','THE DECOY RUN':'ХУУРАМЧ ГҮЙЛТ','POSITIONAL':'БАЙРЛАЛЫН','PLAY':'ТОГЛОЛТ'}
}
# Size the new glyphs to the same boxes while retaining the scene's timing and transforms.
helper=r"""
function rainyTitle(t) {
    return rainyVectorMap[t] || t.replace(/^YEAR (\d+)$/, '$1-Р ЖИЛ')
      .replace(/ YRS$/, ' ЖИЛ').replace(/ IN INTEREST$/, ' ХҮҮ')
      .replace(/^(.+) EARNED THIS YEAR$/, 'ЭНЭ ЖИЛИЙН ХҮҮ $1');
}
function drawRainy(ctx,t,x,y,w,h,col,line='',family='Arial') {
    if(!(w>0 && h>0))return;
    ctx.save();
    ctx.translate(x,y);
    ctx.scale(h/100,h/100);
    ctx.font='900 126px "'+family+'", Arial, sans-serif';
    ctx.textAlign='center';
    ctx.textBaseline='middle';
    if(line){ctx.lineJoin='round';ctx.lineWidth=7;ctx.strokeStyle=line;ctx.strokeText(t,0,3,w*100/h)}
    ctx.fillStyle=col;
    ctx.fillText(t,0,3,w*100/h);
    ctx.restore();
}
"""
hooks={
14:('words',"""if(/[a-z]/i.test(text))return drawRainy(c,rainyTitle(text),x,y,maxW*scale,maxH*scale,col);"""),
56:('print',"""if(/[a-z]/i.test(text))return drawRainy(c,rainyTitle(text),x,y,height>0?maxWidth:0,height,color,shadow?'#071509':'');"""),
57:('lettering',"""return drawRainy(g,rainyTitle(text),x,y,maxWidth,height,color,'','Georgia');"""),
58:('word',"""const mn=rainyTitle(text), a=Math.max(3,mn.length*(bold?.96:.86));
return {ratio:a,draw(x,y,h){drawRainy(g,mn,x+a*h/2,y+h/2,a*h,h,bold?gold:'#FFFAFF')}};"""),
119:('label',"""if(/[a-z]/i.test(text)){const pop=.82+.18*spring(age,{stiffness:250,damping:19});
return drawRainy(ctx,rainyTitle(text),x,y,maxWidth*pop,maxHeight*pop,color,ink)}"""),
124:('letters',"""c.save();if(!cover)c.globalAlpha*=labelAlpha(screenBox(x,y,w+h*.24,h*1.36));
drawRainy(c,rainyTitle(text),x,y,w,h,cover?'#FFF':ink);c.restore();return;"""),
132:('printBlock',"""if(!press.has(text)){
  const mn=rainyTitle(text), paper=document.createElement('canvas');
  paper.width=Math.ceil(mn.length*148+16);paper.height=208;
  drawRainy(paper.getContext('2d'),mn,paper.width/2,104,paper.width-12,183,'#090A15');
  press.set(text,paper);
}
return press.get(text);""")
}
def localize(i,scene):
    if i not in hooks:return scene
    marker='<script type="module">'
    js='\nconst rainyVectorMap='+json.dumps(subtitles[i],ensure_ascii=False)+';\n'+helper
    scene=scene.replace(marker,marker+js,1)
    name,body=hooks[i]
    offset=scene.index('{',scene.index('function '+name+'('))+1
    return scene[:offset]+'\n{'+body+'}\n'+scene[offset:]
