// Optional password for one review room, set by `password` on the room's grant record.
// Only a salted PBKDF2 digest is stored; changing it signs everyone out of that room.
const AGE=604800,MAX_BODY=2048;
const encoder=new TextEncoder();
const hex=bytes=>Array.from(new Uint8Array(bytes),b=>b.toString(16).padStart(2,'0')).join('');
const random=()=>hex(crypto.getRandomValues(new Uint8Array(32)));
const cookieName=episode=>`__Secure-sr_pw_${episode.replaceAll('-','_')}`;
export async function passwordDigest(password,salt,iterations){
 const key=await crypto.subtle.importKey('raw',encoder.encode(password),'PBKDF2',false,['deriveBits']);
 return hex(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:encoder.encode(salt),iterations},key,256));
}
const same=(a,b)=>{if(typeof a!=='string'||typeof b!=='string'||a.length!==b.length)return false;let d=0;for(let i=0;i<a.length;i++)d|=a.charCodeAt(i)^b.charCodeAt(i);return d===0;};
const form=(episode,message='')=>`<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Password required | The Signal Room</title><style>*{box-sizing:border-box}body{margin:0;background:#160d24;color:#f9f6ff;font:17px/1.6 system-ui;min-height:100vh;display:grid;place-items:center;padding:24px}.card{width:min(100%,480px);background:#251936;border:1px solid #4e3b64;border-radius:18px;padding:36px}.brand{color:#edce65;font-size:14px;letter-spacing:.2em}h1{font-size:30px;line-height:1.2}p{color:#d4cadd}label{display:block;margin:20px 0 8px}input,button{font:inherit;width:100%;border-radius:8px;padding:12px}input{border:1px solid #a393b6;background:#160d24;color:white}button{background:#edce65;color:#1a1226;font-weight:700;border:0;margin-top:20px;cursor:pointer}.message{border-left:3px solid #edce65;padding-left:14px}</style></head><body><main class="card"><div class="brand">THE SIGNAL ROOM</div><h1>Private review page</h1><p>Enter the password you were given to open this page. Capital letters matter.</p>${message?`<p class="message" role="alert">${message}</p>`:''}<form method="post" action="/review/${episode}/unlock"><label for="password">Password</label><input id="password" name="password" type="password" autocomplete="current-password" autocapitalize="none" spellcheck="false" required maxlength="200" autofocus><button>Open page</button></form></main></body></html>`;

// Returns a response while the room is locked, or null once the visitor may continue.
export async function passwordGate(request,{episode,action,grant,state,hash,count,response,now,ip}){
 if(!('password' in grant))return null;
 const url=new URL(request.url),home=`/review/${episode}/`,p=grant.password;
 // same-origin lets browsers send a real Origin header with the plain form post.
 const show=(message,status)=>response(request.method==='HEAD'?null:form(episode,message),status,{'Content-Type':'text/html; charset=utf-8','Referrer-Policy':'same-origin'});
 if(!p?.salt||!p?.digest||!Number.isInteger(p.iterations))return response('This review room is unavailable.',503);
 if(action==='unlock'){
  if(['GET','HEAD'].includes(request.method))return response(null,303,{Location:home});
  if(request.method!=='POST')return response('Method not allowed',405);
  if(request.headers.get('origin')!==url.origin)return response('Request not allowed',403);
  if(Number(request.headers.get('content-length'))>MAX_BODY)return response('Request too large',413);
  const body=await request.text();if(body.length>MAX_BODY)return response('Request too large',413);
  if(!await count(state,`rate/password/${await hash(`${episode}:${ip||'unknown'}`)}`,30,now))return show('Too many attempts. Please try again in an hour.',429);
  const entered=(new URLSearchParams(body).get('password')||'').trim();
  if(!entered||!same(await passwordDigest(entered,p.salt,p.iterations),p.digest))return show('That password is not correct. Please try again.',403);
  const token=random();
  await state.setJSON(`password-sessions/${await hash(token)}`,{episode,digest:p.digest,expires:now+AGE*1000});
  return response(null,303,{Location:home,'Set-Cookie':`${cookieName(episode)}=${token}; Path=${home}; HttpOnly; Secure; SameSite=Lax; Max-Age=${AGE}`});
 }
 const token=request.headers.get('cookie')?.split(';').map(s=>s.trim()).find(s=>s.startsWith(cookieName(episode)+'='))?.split('=')[1];
 const session=token&&/^[a-f0-9]{64}$/.test(token)?await state.get(`password-sessions/${await hash(token)}`,{type:'json'}):null;
 if(session?.episode===episode&&session.expires>now&&same(session.digest,p.digest))return null;
 return action?response('This page needs a password.',401):show('',200);
}
