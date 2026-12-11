const fs=require('node:fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const html=fs.readFileSync('index.html','utf8'),server=fs.readFileSync('serve.py','utf8');
for(const [,url] of html.matchAll(/<script src="([^"]+)"/g)){
 const src=url.split('?')[0];
 const version=new URL(url,'https://viewer.test/').searchParams.get('v');if(version)assert.equal(version,crypto.createHash('sha256').update(fs.readFileSync(src)).digest('hex').slice(0,12),src+' version must match content');
 assert(fs.existsSync(src),src+' missing');
 assert(server.includes("'/"+src+"'"),src+' not allowed by local server');
}
console.log('All page scripts exist and are allowlisted by the local server.');
