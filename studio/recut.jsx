import React from 'react';
import {AbsoluteFill,Composition,registerRoot,staticFile,Img,Audio,useCurrentFrame} from 'remotion'
import game from './game.json'
import cues from './cues.json'

const cream='#fff2d7',red='#ff4336',gold='#ffc47d',ink='#100c12'
const clamp=x=>Math.min(1,Math.max(x,0)), smooth=x=>clamp(x)**2*(3-2*clamp(x)),pop=x=>1-(1-clamp(x))**4
const range=n=>Array.from({length:n},(_,i)=>i)
const at=(x,y,w,h)=>({position:'absolute',left:x,top:y,width:w,height:h})
const row=(y,h)=>({...at(0,y,'100%',h),display:'flex',alignItems:'center',justifyContent:'center',textAlign:'center'})
const square=s=>[(s.charCodeAt(0)-97)*108+54,(8-Number(s[1]))*108+54]
const squareId=i=>'abcdefgh'[i%8]+(8-Math.floor(i/8))
const impact=[10.45,12.54,16.42,25.56,37.50,43.14,48.03]
const lengths=[.59,.43,.64,.43,.56,.52,.63]
const src=p=>staticFile((p===p.toUpperCase()?'white':'black')+p.toLowerCase()+'.png')
const serif='Liberation Serif,serif',sans='DejaVu Sans,sans-serif'
function actors(t){
 const ps=Object.entries(game.pieces).map(([id,p])=>({id,p,s:id,u:1}))
 game.moves.forEach(({from,to},i)=>{
  let age=t-impact[i],u=smooth(1+age/lengths[i])
  if(!u)return
  const a=ps.find(p=>p.s===from&&!p.dead),capture=ps.find(p=>p.s===to&&!p.dead)
  if(capture)capture.dead=u>.6
  Object.assign(a,{s:to,from,u,age})
 })
 return ps.filter(p=>!p.dead)
}
function Piece({a,t}){
 const {id,p,s,from,u,age}=a
 const [x,y]=square(s),[ox,oy]=square(from||s)
 const leap=p==='N',jump=Math.sin(u*Math.PI),v=leap?38:9
 const dx=x-ox,dy=y-oy
 const selected=(id==='g5'&&t<9.86)||(id==='e8'&&t>=28&&t<31)||(id==='c4'&&t>18&&t<19.5)||(id==='f1'&&t>=21.8&&t<23)
 const focus=selected?.1*(1+Math.sin(t*8)):0
 const lift=leap?.32:.13
 const land=age>=0&&age<.28?.09*Math.sin(age*25)*Math.exp(-age*7):0
 return <>
 {u<1&&range(5).map(i=>{
 let q=clamp(u-(i+1)*.068)
 return <div key={i} style={{...at(ox+dx*q-16,oy+dy*q-v*Math.sin(Math.PI*q)-16,32,32),borderRadius:'50%',background:cream,boxShadow:'0 0 35px 14px #ff9f19',opacity:jump*(5-i)*.095}}/>
 })}
 <Img src={src(p)} style={{...at(ox+dx*u-54,oy+dy*u-54-jump*v,108,108),zIndex:u<1?8:3,filter:'drop-shadow(0px '+(4+10*jump)+'px 3px #20091365)',transform:'rotate('+jump*(leap?-16:3)+'deg) scale('+(1+focus+jump*lift+land)+','+(1+focus+jump*lift-land)+')'}}/>
 </>
}
function Arrow({from,to,t,start,stop,color=red,bend=0}){
 if(t<start||t>stop)return null
 const [x,y]=square(from),[a,b]=square(to),theta=Math.atan2(b-y,a-x)
 const dist=Math.hypot(a-x,b-y),d=dist-38
 const path='M34 0 Q '+(dist/2)+' '+bend+' '+d+' 0'
 const u=smooth((t-start)/.45),pulse=((t-start)*1.4)%1
 return <g opacity={clamp((stop-t)*6)} transform={'translate('+x+' '+y+') rotate('+theta*180/Math.PI+')'}>
 {[['#2b080bcc',20],[color,13]].map(([stroke,width])=><path key={stroke} d={path} fill="none" stroke={stroke} strokeWidth={width} pathLength="1" strokeDasharray={u+' 2'} strokeLinecap="round"/>)}
 <path transform={'translate('+d+' 0) rotate('+Math.atan2(-2*bend,dist-68)*180/Math.PI+') scale('+clamp((u-.75)*4)+')'} d="M15 0 L-20 -23 L-15 0 L-20 23 Z" fill={color} stroke="#391720" strokeWidth="2"/>
 {u===1&&<circle cx={34+(d-34)*pulse} cy={2*bend*pulse*(1-pulse)} r={5} fill={cream}/>}
 </g>
}
function Action({t}){
 const hits=impact.map((s,i)=>[s,game.moves[i].to])
 return <svg style={{...at(0,0,864,864),zIndex:5,overflow:'visible'}}>
 {[
 ['g5','f7',9,10.12,red,52],['f7','h8',10.52,12.05,red,-50],
 ['f7','h6',14.76,16.13,red,54],['h6','g8',16.5,21.51,red,-42],
 ['c4','g8',18.42,21.58,red,0],['f1','f8',21.84,25.35,red,0],
 ['h6','g8',38.45,41.94,red,-42],['h6','f7',46.51,47.82,red,40],['f7','h8',48.1,49.3,red,-45]
 ].map(([from,to,start,stop,color,bend])=><Arrow key={start} {...{from,to,start,stop,color,bend,t}}/>)}
 {hits.map(([s,id])=>{
 let u=(t-s)/.58;if(u<0||u>1)return null
 const [x,y]=square(id)
 return <g transform={'translate('+x+' '+y+')'} key={s} opacity={(1-u)**1.6}>
 <circle r={35+90*pop(u)} stroke="#ffefbb" strokeWidth={8-7*u} fill="none"/>
 {range(16).map(i=><path key={i} transform={'rotate('+22.5*i+')'} d={'M '+(44+u*(67+i%4*31))+' 0 h '+(32*(1-u))} stroke={i%2?cream:red} strokeWidth={4}/>)}</g>
 })}
 {['f8','g8','g7','h7'].map((s,i)=>{
 const start=i===0?22.52:45.64+i*.24
 if(t<start||t>(i===0?25.17:49.32))return null
 const [x,y]=square(s)
 return <g key={s} transform={'translate('+x+' '+y+') scale('+pop((t-start)/.24)+')'}>
 <circle r={45} fill="#580c1760" stroke={red} strokeWidth={6}/><path d="M-23 -23L23 23M-23 23L23 -23" stroke="#ff3c26" strokeWidth={10} strokeLinecap="round"/></g>
 })}
 </svg>
}
function Board({t}){
 const ps=actors(t)
 const n=impact.filter(s=>s<=t).length
 const king=ps.find(a=>a.p==='k').s
 const target=t<9.9?'g5':t>13.35&&t<15.53?'f7':t>=18&&t<20?'c4':t>21.75&&t<23?'f1':t>27.7&&t<31?'e8':t>38&&t<41?'h6':''
 const last=game.moves[n-1]
 return <div style={{...at(108,528,864,864),outline:'4px solid #ffcc87',boxShadow:'0 0 0 13px #180e10,0 0 0 15px #936139,0 32px 70px #060105'}}>
 {range(64).map(i=>{
  const x=i%8,y=Math.floor(i/8),s=squareId(i),p=s===target
  const alarm=n%2&&s===king
  const base=(x+y)%2?'#b57760':'#ffe0b0'
  const h=last?.to===s||last?.from===s
  return <div key={i} style={{...at(108*x,108*y,108,108),color:'#572d22',fontWeight:700,fontSize:17,background:alarm?red:h?last.to===s?'#ffb447':'#e39c56':base,boxShadow:alarm?'inset 0 0 '+(25+23*Math.sin(t*10))+'px #7e0000':p?'inset 0 0 0 9px #ff3d28':'none'}}>
  {x===0&&<span style={{...at(4,1)}}>{8-y}</span>}{y===7&&<span style={{position:'absolute',right:4,bottom:0}}>{s[0]}</span>}
  {p&&<div style={{...at(0,0,108,108),background:'#ff853d',opacity:.29+.22*Math.sin(7*t)}}/>}
  </div>
 })}
 {ps.map(a=><Piece key={a.id} a={a} t={t}/>)}<Action t={t}/>
 </div>
}
const shots=[
 [0,86,'crown',44],[86,200,'tower',58],[851,888,'offer',21],
 [1014,1044,'take',30],[1044,1103,'prison',32],[1183,1234,'final',26]
]
function Camera({f,shot}){
 const [start,end,key,count]=shot
 const j=(count-1)*(f-start)/(end-1-start)
 const file=i=>staticFile(key==='take'?'take'+String(i).padStart(2,'0')+'.jpg':'motion/'+key+String(i).padStart(3,'0')+'.jpg')
 return <AbsoluteFill>
 <Img src={file(Math.floor(j))} style={{...at(0,0,1080,1920),objectFit:'cover'}}/>
 {j%1!==0&&<Img src={file(Math.ceil(j))} style={{...at(0,0,1080,1920),objectFit:'cover',opacity:j%1}}/>}
 <AbsoluteFill style={{background:'linear-gradient(#070510ef,transparent 34%,transparent 60%,#0a0609de 79%,#080509)'}}/>
 </AbsoluteFill>
}
const heads=[
 [0,'FOUR MOVES','THE SENTENCE'],[3.6,'THE TRAITOR','BLACK TO DEFEND'],[6.4,'HIS OWN ROOK','THE TRAITOR'],
 [8.32,'THE KNIGHT','WHITE TO PLAY'],[10.44,'CHECK','01   /   Nf7+'],[12.54,'ONE EXIT','01   /   …Kg8'],
 [15.56,'THE LEAP','02   /   Nh6+'],[18.02,'DOUBLE CHECK','KNIGHT   +   QUEEN'],[21.76,'F8 IS COVERED','THE ROOK'],[25.56,'CORNERED','02   /   …Kh8'],
 [27,'MATE IN TWO','WHITE TO PLAY'],[35.46,'THE OFFER','SACRIFICE'],[37.53,'CHECK','03   /   Qg8+'],[39.35,'PROTECTED','THE KNIGHT'],[42.25,'FORCED','03   /   …Rxg8'],[43.5,'LOCKED IN','NO ESCAPE'],[47.21,'THE RETURN','04   /   Nf7#'],[49.29,'SMOTHERED','CHECKMATE']
]
function Header({t,macro}){
 const [s,txt,sub]=heads.filter(a=>a[0]<=t).pop()
 const u=t-s
 const size=Math.min(133,Math.floor(1400/txt.length))
 return <>
 <div style={{...row(138,54),fontWeight:800,letterSpacing:7,fontSize:27,color:cream}}>
 <span style={{paddingLeft:7}}>GAMBIT <span style={{color:red}}>NOIR</span></span></div>
 <div style={{...row(207,150),overflow:'hidden',textShadow:'0 6px 22px #030108',fontFamily:'Liberation Sans Narrow,DejaVu Sans',fontSize:size,fontWeight:900,letterSpacing:-4,transform:'scaleX(.85)'}}>
 {txt.split('').map((ch,i)=><span key={i} style={{whiteSpace:'pre',transform:'translateY('+(140*(1-pop((u-.014*i+.04)/.33)))+'px)'}}>{ch}</span>)}</div>
 <div style={{...row(375,58),opacity:pop(u/.25),fontSize:35,fontWeight:800,letterSpacing:4,color:gold,textShadow:'0 2px 10px #000'}}>
 <div style={{width:80*pop(u/.57),height:2,background:gold,marginRight:22}}/>{sub}<div style={{width:80*pop(u/.57),height:2,background:gold,marginLeft:22}}/></div>
 </>
}
const phrases=[
 ['In four moves,','this king is going','to suffocate.'],['And the piece','that seals his fate?'],['His own rook.'],['Watch the knight.','First, a check','on f7.'],['The king steps out.','Now, here’s','the clever part.'],['The knight','jumps again.','Check.'],['But look behind him.','The queen’s giving','check, too.'],['The rook covers f8.','So the king','has to go right back','into the corner.'],['You’ve got two moves.','How do you get','that rook to betray','its king?'],['Give him','your queen.'],['Check.','The knight protects her.','The king can’t touch her.'],['So the rook takes.'],['And just like that,','the last door shuts.'],['Back to f7.'],['Smothered mate.']
]
function Speech({t}){
 const n=cues.findIndex(c=>t>=c.t&&t<c.end+.24)
 if(n<0||n>=phrases.length)return null
 const c=cues[n],chunks=phrases[n],sum=chunks.reduce((a,b)=>a+b.length+6,0)
 let atTime=c.t,i=0
 while(i<chunks.length-1){
  const end=atTime+(c.end-c.t)*(chunks[i].length+6)/sum
  if(t<end)break
  atTime=end;i++
 }
 const line=chunks[i],u=t-atTime
 return <div style={{...row(1446,106),fontSize:Math.min(68,Math.floor(1320/line.length)),fontWeight:800,letterSpacing:-1,color:i===chunks.length-1?gold:cream,transform:'translateY('+(16*(1-pop(u/.18)))+'px) scale('+(1+.05*Math.sin(clamp(u/.24)*Math.PI))+')',textShadow:'0 3px 14px #000'}}>{line}</div>
}
function Clock({t}){
 const left=Math.max(.01,35-t)
 return <div style={row(1424,168)}><svg width={156} height={156}><circle cx={78} cy={78} r={69} stroke="#ffffff22" strokeWidth={7} fill="#100910"/><circle cx={78} cy={78} r={69} stroke={red} strokeWidth={9} fill="none" strokeDasharray={434*clamp(left/4)+' 500'} transform="rotate(-90 78 78)"/></svg><div style={{...row(0,168),fontSize:78,fontWeight:900,transform:'scale('+(1+.18*clamp((left%1-.75)*4))+')'}}>{Math.ceil(left)}</div></div>
}
function Recut(){
 const f=useCurrentFrame(),t=f/24,shot=shots.find(([a,b])=>f>=a&&f<b),end=f>=1234
 const glint=Math.max(0,...[6.4,10.45,16.42,18.12,25.56,35.5,37.5,43.14,48.03,51.42].map(s=>t<s?0:1-(t-s)*7))
 return <AbsoluteFill style={{background:ink,fontFamily:sans,color:cream}}>
 <Audio src={staticFile('master.wav')}/>
 <AbsoluteFill style={{background:'radial-gradient(ellipse at center,#aa3725 0,#48101b 37%,#130b13 66%,#09070a 87%)'}}/>
 {shot?<Camera f={f} shot={shot}/>:<svg style={at(0,0,1080,1920)}>
 <g transform={'rotate('+t*5+' 540 960)'} opacity={.4}>
 <circle cx={540} cy={960} r={603} fill="none" stroke="#df8248" strokeDasharray="2 14" strokeWidth={17}/>
 <circle cx={540} cy={960} r={568} fill="none" stroke="#df8248" strokeWidth={2}/>
 </g></svg>}
 {range(30).map(i=><div key={i} style={{...at(540+520*Math.sin(i*3.44+t*.25),1920-((i*137+t*(56+i%7*12))%1920),i%4+2,i%4+2),borderRadius:9,background:gold,opacity:.43+.34*Math.cos(i+t*2)}}/>)}
 {!shot&&!end&&<Board t={t}/>}
 {!end?<><Header t={t} macro={!!shot}/>{t>=31&&t<35.44?<Clock t={t}/>:<Speech t={t}/>}</>:<>
 <Img src={staticFile('logo.png')} style={{...at(310,474,460,460),borderRadius:'50%',transform:'scale('+(.48+.52*pop((t-51.4)/.48))+') rotate('+(-30+30*pop((t-51.4)/.62))+'deg)'}}/>
 <div style={{...row(954,168),fontFamily:serif,fontWeight:800,fontStyle:'italic',fontSize:143,letterSpacing:-4}}>Gambit Noir</div>
 <div style={{...row(1146,60),fontSize:34,color:gold,letterSpacing:4,opacity:smooth((t-51.62)/.53)}}>EVERY MOVE HAS A MOTIVE</div></>}
 {[86,200,851,888,1014,1103,1183,1234].map(s=>Math.abs(f-s)<6&&<AbsoluteFill key={s} style={{zIndex:9,background:'linear-gradient(90deg,#a11614,#ff4a2d 6%,#210b10 7%,#0a0709 96%,#ec9944 96%)',transform:'translateX('+((f-s)*173)+'px) skewX(-16deg)'}}/>)}
 <AbsoluteFill style={{background:cream,opacity:glint*.24,zIndex:10}}/>
 <AbsoluteFill style={{background:'black',opacity:clamp((t-53.64)*3),zIndex:11}}/>
 </AbsoluteFill>
}
registerRoot(()=> <Composition id="BetrayalV2" component={Recut} width={1080} height={1920} fps={24} durationInFrames={1296}/>)
