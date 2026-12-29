import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createReviewHandler} from '../netlify/lib/review-core.mjs';

test('garbled middle dots in stored review pages are served as middle dots; other text is unchanged',async()=>{
 const page='<!doctype html><html><head><title>Library</title></head><body><p>Revision 02 \u00c3\u201a\u00c2\u00b7 MP3 \u00c2\u00b7 Captions \u00b7 Posts</p><p>\u00c2ngela \u2014 S\u00c3O \u2197</p></body></html>';
 const state={get:async k=>k==='settings/sharing'?{audience:'anyone-with-link'}:k==='grants/publisher'?{enabled:true,emails:[]}:null};
 const content={get:async k=>k==='publisher/manifest'?{files:{'index.html':{size:page.length,type:'text/html'}}}:k==='publisher/index.html'?page:null};
 const handler=createReviewHandler({state,content,sendCode:async()=>{},readMedia:async()=>null});
 const r=await handler(new Request('https://signalroompodcast.com/review/publisher/'),{ip:'192.0.2.1'}),text=await r.text();
 assert.equal(r.status,200);
 assert.match(text,/Revision 02 \u00b7 MP3 \u00b7 Captions \u00b7 Posts/);
 assert.match(text,/\u00c2ngela \u2014 S\u00c3O \u2197/);
});
