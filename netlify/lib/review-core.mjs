import {addDownloadLibrary, initReviewCopy, initReviewDownloads} from './review-downloads.mjs';
import {isPublisherOwner,handlePublisherOwner,addPublisherNavigation} from './publisher-owner.mjs';
import {passwordGate} from './review-password.mjs';
const encoder = new TextEncoder();
const escape = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
export const hash = async s => Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', encoder.encode(s))), b=>b.toString(16).padStart(2,'0')).join('');
const random = () => Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('');
const headers = {'Cache-Control':'private, no-store','Netlify-CDN-Cache-Control':'no-store','X-Robots-Tag':'noindex, nofollow, noarchive','Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; img-src 'self'; media-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"};
const response = (body,status=200,extra={}) => new Response(body,{status,headers:{...headers,...extra}});
const cookieName = episode => `__Secure-sr_${episode.replaceAll('-','_')}`;
const cookie = (episode,token,age=28800,sameSite='Strict') => `${cookieName(episode)}=${token}; Path=/review/${episode}/; HttpOnly; Secure; SameSite=${sameSite}; Max-Age=${age}`;
const page = (episode,message='',verify=false,email='') => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Guest review | The Signal Room</title><style>*{box-sizing:border-box}body{margin:0;background:#160d24;color:#f9f6ff;font:17px/1.6 system-ui;min-height:100vh;display:grid;place-items:center;padding:24px}.card{width:min(100%,480px);background:#251936;border:1px solid #4e3b64;border-radius:18px;padding:36px}.brand{color:#edce65;font-size:14px;letter-spacing:.2em}h1{font-size:30px;line-height:1.2}p{color:#d4cadd}label{display:block;margin:20px 0 8px}input,button{font:inherit;width:100%;border-radius:8px;padding:12px}input{border:1px solid #a393b6;background:#160d24;color:white}button{background:#edce65;color:#1a1226;font-weight:700;border:0;margin-top:20px;cursor:pointer}a{color:#edce65}.message{border-left:3px solid #edce65;padding-left:14px}</style></head><body><main class="card"><div class="brand">THE SIGNAL ROOM</div><h1>${verify?'Check your email':'Your guest review room'}</h1><p>${verify?'Enter the eight-digit code sent to your approved email address. It expires in ten minutes.':'Enter the email address associated with your invitation to open your episode package.'}</p>${message?`<p class="message" role="status">${escape(message)}</p>`:''}<form method="post" action="/review/${episode}/${verify?'verify':'request'}"><label for="email">Email address</label><input id="email" name="email" type="email" autocomplete="email" required maxlength="254" value="${escape(email)}">${verify?'<label for="code">Verification code</label><input id="code" name="code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{8}" maxlength="8" required>':''}<button>${verify?'Open review room':'Email me a code'}</button></form>${verify?`<p><a href="/review/${episode}/">Request a new code</a></p>`:''}<p style="font-size:14px">Access is limited to invited reviewers.</p></main></body></html>`;
const submitScript = `document.addEventListener('submit',async event=>{const form=event.target;if(!(form instanceof HTMLFormElement)||form.hasAttribute('data-native-submit'))return;event.preventDefault();const button=form.querySelector('button');button.disabled=true;button.textContent='Please wait…';try{const result=await fetch(form.action,{method:'POST',credentials:'same-origin',body:new URLSearchParams(new FormData(form))});const text=await result.text();if(!result.headers.get('content-type')?.includes('text/html'))throw new Error('Please refresh the page and try again.');const parsed=new DOMParser().parseFromString(text,'text/html');document.head.replaceWith(parsed.head);document.body.replaceWith(parsed.body);document.dispatchEvent(new Event('sr:review-ready'));history.replaceState(null,'',location.pathname.replace(/\\/(request|verify|logout)$/, '/'));}catch(error){button.disabled=false;button.textContent='Try again';let message=document.getElementById('submit-error');if(!message){message=document.createElement('p');message.id='submit-error';message.setAttribute('role','alert');form.append(message);}message.textContent='We could not complete that request. Please try again.';}});`;
const html = (body,status=200,extra={}) => {
 const nonce=random();
 const readyScript=`${submitScript};(${initReviewCopy.toString()})();(${initReviewDownloads.toString()})();document.addEventListener('sr:review-ready',${initReviewDownloads.toString()});`;
 const script=`<script nonce="${nonce}">${readyScript}</script>`;
 const rendered=/<\/body\s*>/i.test(body)?body.replace(/<\/body\s*>/i,script+'$&'):/<\/html\s*>/i.test(body)?body.replace(/<\/html\s*>/i,script+'$&'):body+script;
 return response(rendered,status,{'Content-Type':'text/html; charset=utf-8','Content-Security-Policy':headers['Content-Security-Policy']+`; script-src 'nonce-${nonce}'; connect-src 'self'`,...extra});
};
async function count(store,key,limit,now,window=3600000){
  for(let i=0;i<5;i++){
    const prior=await store.getWithMetadata(key,{type:'json'});
    const v=prior?.data?.until>now?prior.data:{n:0,until:now+window};
    if(v.n>=limit)return false;
    const result=await store.setJSON(key,{n:v.n+1,until:v.until},prior?{onlyIfMatch:prior.etag}:{onlyIfNew:true});
    if(result.modified)return true;
  }
  return false;
}
const invitationPage=(episode,action,message='')=>response(
  page(episode,message)
    .replace(`action="/review/${episode}/request"`,`action="/review/${episode}/${action}"`)
    .replace('Email me a code','Open review room'),
  message?403:200,{'Content-Type':'text/html; charset=utf-8'}
);
const inviteEmails=invite=>Array.isArray(invite?.emails)?invite.emails:[invite?.email].filter(Boolean);
const linkAudience=invite=>invite?.audience==='anyone-with-link';
const liveInvite=(invite,episode,time)=>invite&&!invite.revoked&&invite.episode===episode&&(linkAudience(invite)&&invite.expires===null||Number.isFinite(invite.expires)&&invite.expires>time);
// Stored pages edited with the wrong encoding show a middle dot as garbled text (once or twice encoded).
const repairSeparators=page=>typeof page==='string'?page.replace(/\u00c3\u201a\u00c2\u00b7|\u00c2\u00b7/g,'\u00b7'):page;

export function createReviewHandler({state,content,sendCode,readMedia,now=()=>Date.now()}){
 return async(request,context={})=>{
  const url=new URL(request.url),m=url.pathname.match(/^\/review\/([a-z0-9-]{1,80})(?:\/(.*))?$/);
  if(!m)return response('Not found',404);
  const [,episode,rawAction='']=m;
  if(!url.pathname.endsWith('/')&&!rawAction&&request.method==='GET')return response(null,303,{Location:`/review/${episode}/`});
  let action;try{action=decodeURIComponent(rawAction);}catch{return response('Not found',404);}
  if(action.includes('..')||action.includes('\\')||action.includes('\0'))return response('Not found',404);
  const grant=await state.get(`grants/${episode}`,{type:'json'});
  if(!grant?.enabled)return response('This review room is unavailable.',404);
  // Owner tools use separate verified sessions; shared review access stays open.
  const time=now();
  if(episode==='publisher'&&(action==='owner'||action.startsWith('owner/')))return handlePublisherOwner(request,{action,state,sendCode,hash,count,html,response,now:time,ip:context.ip});
  const publisherOwner=episode==='publisher'&&await isPublisherOwner(request,{state,hash,now:time});
  const locked=await passwordGate(request,{episode,action,grant,state,hash,count,response,now:time,ip:context.ip});
  if(locked)return locked;
  // Files still have to belong to the room's published manifest.
  const sharing=await state.get('settings/sharing',{type:'json'});
  const openReview=sharing?.audience==='anyone-with-link';
  if(openReview&&(action.startsWith('access/')||['request','verify','logout'].includes(action))){
    if(!['GET','HEAD','POST'].includes(request.method))return response('Method not allowed',405);
    return response(null,303,{Location:`/review/${episode}/`});
  }
  if(openReview&&!['GET','HEAD'].includes(request.method))return response('Method not allowed',405);
  const allowed=email=>grant.emails?.includes(email);
  // Invitation links grant an episode-scoped session; link audiences need no identity.
  // Reusable until expiry so email-link scanners cannot consume the invitation.
  if(action.startsWith('access/')){
    if(!['GET','POST'].includes(request.method))return response('Method not allowed',405);
    const secret=action.slice(7);
    if(!/^[a-f0-9]{64}$/.test(secret))return response('This review link is invalid or expired.',403);
    const inviteKey=`invites/${await hash(secret)}`;
    const invite=await state.get(inviteKey,{type:'json'});
    const recipients=inviteEmails(invite);
    if(!liveInvite(invite,episode,time)||!linkAudience(invite)&&!recipients.some(allowed))return response('This review link is invalid or expired.',403);
    let email=recipients[0];
    if(!linkAudience(invite)&&(invite.requireEmail||recipients.length>1)){
      if(request.method==='GET')return invitationPage(episode,action);
      if(request.headers.get('origin')!==url.origin)return response('Request not allowed',403);
      if(Number(request.headers.get('content-length'))>2048)return response('Request too large',413);
      const body=await request.text();if(body.length>2048)return response('Request too large',413);
      email=(new URLSearchParams(body).get('email')||'').trim().toLowerCase();
      const ip=await hash(`${inviteKey}:${context.ip||'unknown'}`);
      if(!await count(state,`rate/invite/${ip}`,30,time))return response('Please wait before trying again.',429);
      if(!recipients.includes(email)||!allowed(email))return invitationPage(episode,action,'Use an email address associated with this private invitation.');
    }else if(request.method!=='GET')return response('Method not allowed',405);
    const token=random(),expires=Math.min(time+28800000,invite.expires??Infinity);
    await state.setJSON(`sessions/${await hash(token)}`,{episode,...(linkAudience(invite)?{audience:'anyone-with-link'}:{email}),expires,inviteKey});
    return response(null,303,{Location:`/review/${episode}/`,'Set-Cookie':cookie(episode,token,Math.floor((expires-time)/1000),'Lax')});
  }
  if(request.method==='POST'){
    if(request.headers.get('origin')!==url.origin)return response('Request not allowed',403);
    if(!['request','verify','logout'].includes(action))return response('Not found',404);
    if(action==='logout'){
      const token=request.headers.get('cookie')?.split(';').map(s=>s.trim()).find(s=>s.startsWith(cookieName(episode)+'='))?.split('=')[1];
      if(token&&/^[a-f0-9]{64}$/.test(token))await state.delete(`sessions/${await hash(token)}`);
      return response(null,303,{Location:`/review/${episode}/`,'Set-Cookie':cookie(episode,'',0)});
    }
    if(Number(request.headers.get('content-length'))>2048)return response('Request too large',413);
    const body=await request.text();if(body.length>2048)return response('Request too large',413);
    const form=new URLSearchParams(body),email=(form.get('email')||'').trim().toLowerCase();
    if(!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)||email.length>254)return html(page(episode,'Enter a valid email address.'),400);
    const who=await hash(`${episode}:${email}`),ip=await hash(`${episode}:${context.ip||'unknown'}`);
    const key=`otp/${who}`;
    if(action==='request'){
      if(!await count(state,`rate/ip/${ip}`,20,time)||!await count(state,`rate/email/${who}`,6,time))return html(page(episode,'Please wait before requesting another code.'),429);
      if(allowed(email)){
        const old=await state.getWithMetadata(key,{type:'json'});
        if(!old?.data?.sentAt||time-old.data.sentAt>=60000){
          const bytes=crypto.getRandomValues(new Uint32Array(1));
          const code=String(bytes[0]%100000000).padStart(8,'0');
          const salt=random();
          const next={digest:await hash(salt+code),salt,email,episode,sentAt:time,expires:time+600000,attempts:0,used:false};
          const saved=await state.setJSON(key,next,old?{onlyIfMatch:old.etag}:{onlyIfNew:true});
          if(saved.modified){
            try{await sendCode(email,code);}catch{await state.setJSON(key,{...next,used:true},{onlyIfMatch:saved.etag});return html(page(episode,'Email delivery is temporarily unavailable. Please try again shortly.'),503);}
          }
        }
      }
      return html(page(episode,'If this address is invited, a code is on its way.',true,email));
    }
    if(!await count(state,`rate/verify/${ip}`,60,time))return html(page(episode,'Please wait before trying again.',true,email),429);
    const old=await state.getWithMetadata(key,{type:'json'}),v=old?.data,code=form.get('code')||'';
    const valid=allowed(email)&&v&&!v.used&&v.expires>time&&v.attempts<5&&/^[0-9]{8}$/.test(code)&&await hash(v.salt+code)===v.digest;
    if(!v||v.used||v.expires<=time||v.attempts>=5)return html(page(episode,'That code is invalid or expired. Request a new code.',true,email),403);
    const result=await state.setJSON(key,{...v,attempts:v.attempts+1,used:valid||v.attempts+1>=5},{onlyIfMatch:old.etag});
    if(!valid||!result.modified)return html(page(episode,'That code is invalid or expired.',true,email),403);
    const token=random();
    await state.setJSON(`sessions/${await hash(token)}`,{episode,email,expires:time+28800000});
    return response(null,303,{Location:`/review/${episode}/`,'Set-Cookie':cookie(episode,token)});
  }
  if(!['GET','HEAD'].includes(request.method))return response('Method not allowed',405);
  if(!openReview&&!publisherOwner){
  const token=request.headers.get('cookie')?.split(';').map(s=>s.trim()).find(s=>s.startsWith(cookieName(episode)+'='))?.split('=')[1];
  const session=token&&/^[a-f0-9]{64}$/.test(token)?await state.get(`sessions/${await hash(token)}`,{type:'json'}):null;
  if(!session||session.episode!==episode||session.expires<=time||!(linkAudience(session)?session.inviteKey:allowed(session.email)))return action?response('Please sign in to this review room.',401):html(page(episode));
  if(session.inviteKey){
    const invite=await state.get(session.inviteKey,{type:'json'});
    if(!liveInvite(invite,episode,time)||(linkAudience(session)?!linkAudience(invite):!inviteEmails(invite).includes(session.email)))return action?response('Please sign in to this review room.',401):html(page(episode));
  }
  }
  const manifest=await content.get(`${episode}/manifest`,{type:'json'});
  if(!manifest)return response('The review package is being prepared.',503);
  const path=action===''?'index.html':action.startsWith('files/')?action.slice(6):null;
  const item=path&&manifest.files[path];
  if(!item)return response('Not found',404);
  const extra={'Content-Type':item.type,'Accept-Ranges':'bytes'};
  if(url.searchParams.has('download'))extra['Content-Disposition']=`attachment; filename="${path.split('/').pop().replace(/[^a-zA-Z0-9._-]/g,'_')}"`;
  if(request.method==='HEAD')return response(null,200,{...extra,'Content-Length':String(item.size)});
  if(path==='index.html'){
    let body=addDownloadLibrary(repairSeparators(await content.get(`${episode}/index.html`)),episode,manifest);
    if(publisherOwner)body=addPublisherNavigation(body);
    return html(body);
  }
  const range=request.headers.get('range');
  if(range&&!/^bytes=\d*-\d*$/.test(range))return response('Unsupported range',416,{'Content-Range':`bytes */${item.size}`});
  const media=await readMedia(`${episode}/${path}`,range,item.size);
  if(!media)return response('File unavailable',404);
  return response(media.body,media.status,{...extra,...media.headers});
 };
}
