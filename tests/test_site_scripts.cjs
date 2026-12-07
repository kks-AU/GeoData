const fs=require('node:fs'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8'),server=fs.readFileSync('serve.py','utf8');
for(const [,src] of html.matchAll(/<script src="([^"]+)"/g)){
 assert(fs.existsSync(src),src+' missing');
 assert(server.includes("'/"+src+"'"),src+' not allowed by local server');
}
console.log('All page scripts exist and are allowlisted by the local server.');
