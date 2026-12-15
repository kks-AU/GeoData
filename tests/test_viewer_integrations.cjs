const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('index.html','utf8'),template=fs.readFileSync('template.html','utf8'),data=JSON.parse(fs.readFileSync('data.json','utf8'));
const records=data.points.concat(data.unlocated).flatMap(p=>p.rows.triaxial_response||[]);
assert(records.length>0,'Expected numerical triaxial records');
for(const r of records)assert(fs.existsSync(r.curve_url),'Missing numerical curve asset: '+r.curve_url);
for(const [name,text]of [['template',template],['generated viewer',html]]){
 assert(/<script src="lab-response\.js(?:\?[^"]*)?"><\/script>/.test(text),name+' must load the laboratory viewer when numerical curve records exist');
 assert(text.includes('initLabResponses();'),name+' must register laboratory profiles and controls');
}
const main=html.split('<script>').at(-1).split('</script>')[0];
function section(start,end){let a=main.indexOf(start),b=main.indexOf(end,a+start.length);assert(a>=0&&b>a);return main.slice(a,b);}
// Exercise dispatch through the actual integrated viewer functions, rather than only testing the standalone laboratory module.
const rows=[{location:'TSH.B1-C'}],elements={};let collected=0,drawn=0,tables=0,exportCount=0;
const ctx=vm.createContext({mode:'triaxial_pq',profiles:{triaxial_pq:{response:true}},responseEpoch:0,topicCollectRows:()=>{throw Error('wrong route');},responseCollectRows:()=>{collected++;return rows;},filteredRows:()=>({rows,numeric:rows,excluded:{},duplicates:0,min:0,max:10}),drawResponseProfile:()=>drawn++,renderResponseTable:()=>tables++,exportResponseCSV:()=>exportCount++,$:s=>elements[s]??(elements[s]={})});
vm.runInContext(section('function collectRows(){','function refreshFilters(){'),ctx);
assert.equal(ctx.collectRows().rows,rows);assert.equal(collected,1);
vm.runInContext(section('function drawProfile(){','function drawLog('),ctx);ctx.drawProfile();assert.equal(drawn,1);
vm.runInContext(section('function renderTable(){','function renderFiles(){'),ctx);ctx.renderTable();assert.equal(tables,1);
vm.runInContext(section("$('#plot-export').onclick=", "$('#plot-svg').onclick="),ctx);elements['#plot-export'].onclick();assert.equal(exportCount,1);
const embedded=html.match(/<script id="site-data" type="application\/json">([\s\S]*?)<\/script>/)[1];assert.deepEqual(JSON.parse(embedded),data,'Generated viewer data must match data.json');
console.log('Integrated laboratory registration, plot/table/CSV dispatch and curve assets verified.');
