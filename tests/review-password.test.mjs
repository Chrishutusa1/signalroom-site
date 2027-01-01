import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createReviewHandler} from '../netlify/lib/review-core.mjs';
import {passwordDigest} from '../netlify/lib/review-password.mjs';
class Store{
 values=new Map();n=0;
 async get(k){return structuredClone(this.values.get(k)?.data??null);}
 async getWithMetadata(k){return structuredClone(this.values.get(k)??null);}
 async setJSON(k,data,o={}){const prior=this.values.get(k);if(o.onlyIfNew&&prior||o.onlyIfMatch&&prior?.etag!==o.onlyIfMatch)return {modified:false};const etag=String(++this.n);this.values.set(k,{data:structuredClone(data),etag});return {modified:true,etag};}
}
const lock=async password=>({salt:'test-salt',iterations:1000,digest:await passwordDigest(password,'test-salt',1000)});
async function fixture(){
 const state=new Store(),content=new Store();let now=1e12;
 await state.setJSON('settings/sharing',{audience:'anyone-with-link'});
 await state.setJSON('grants/locked',{enabled:true,password:await lock('Sample42')});
 await state.setJSON('grants/open',{enabled:true});
 for(const id of ['locked','open']){await content.setJSON(id+'/manifest',{files:{'index.html':{size:7,type:'text/html'},'video.mp4':{size:7,type:'video/mp4'}}});await content.setJSON(id+'/index.html','<html><body>Secret page</body></html>');}
 const handler=createReviewHandler({state,content,now:()=>now,sendCode:async()=>assert.fail('No email'),readMedia:async()=>({body:'content',status:200,headers:{}})});
 const call=(path,{method='GET',body,cookie='',origin='https://signalroompodcast.com',ip='192.0.2.1'}={})=>handler(new Request('https://signalroompodcast.com/review/'+path,{method,headers:{cookie,origin,'content-type':'application/x-www-form-urlencoded'},body}),{ip});
 const unlock=(password,o={})=>call('locked/unlock',{method:'POST',body:new URLSearchParams({password}).toString(),...o});
 return {state,call,unlock,advance:ms=>now+=ms};
}
test('a locked room hides its page and files; other rooms stay open',async()=>{
 const f=await fixture(),text=await (await f.call('locked/')).text();
 assert.match(text,/type="password"/);assert.doesNotMatch(text,/Secret page/);
 for(const path of ['locked/files/video.mp4','locked/files/index.html','locked/request','locked/access/'+'a'.repeat(64)])assert.equal((await f.call(path)).status,401,path);
 assert.equal((await f.call('locked/files/video.mp4',{method:'HEAD'})).status,401);
 assert.match(await (await f.call('open/')).text(),/Secret page/);
});
test('the right password opens the page and files for that room only',async()=>{
 const f=await fixture(),r=await f.unlock(' Sample42 ');assert.equal(r.status,303);
 const set=r.headers.get('set-cookie');for(const flag of ['HttpOnly','Secure','SameSite=Lax','Path=/review/locked/'])assert.ok(set.includes(flag));
 const cookie=set.split(';')[0];
 assert.match(await (await f.call('locked/',{cookie})).text(),/Secret page/);assert.equal((await f.call('locked/files/video.mp4',{cookie})).status,200);
 f.advance(604800001);assert.equal((await f.call('locked/files/video.mp4',{cookie})).status,401);
});
test('wrong passwords, other sites and repeated guesses are refused',async()=>{
 const f=await fixture();
 for(const p of ['sample42','','Sample4'])assert.equal((await f.unlock(p)).status,403);
 assert.equal((await f.unlock('Sample42',{origin:'https://evil.example'})).status,403);
 for(let i=0;i<30;i++)await f.unlock('wrong',{ip:'192.0.2.9'});
 assert.equal((await f.unlock('Sample42',{ip:'192.0.2.9'})).status,429);
});
test('changing the password signs out earlier visitors, and a broken setting stays closed',async()=>{
 const f=await fixture(),cookie=(await f.unlock('Sample42')).headers.get('set-cookie').split(';')[0];
 await f.state.setJSON('grants/locked',{enabled:true,password:await lock('Other42')});
 assert.equal((await f.call('locked/files/video.mp4',{cookie})).status,401);
 await f.state.setJSON('grants/locked',{enabled:true,password:null});
 assert.equal((await f.call('locked/',{cookie})).status,503);
});
