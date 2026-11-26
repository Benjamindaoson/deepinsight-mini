import fs from 'node:fs/promises';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const root='D:/deepinsight-mini';
const modules='C:/Users/Admin（无密码）/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
process.env.RUNTIME_NODE_MODULES=modules;
const require=createRequire(path.join(modules,'__resolver.cjs'));
const {Presentation,PresentationFile}=await import(pathToFileURL(require.resolve('@oai/artifact-tool')).href);
const skill='C:/Users/Admin（无密码）/.codex/plugins/cache/openai-primary-runtime/presentations/26.1017.11052/skills/presentations';
const python='C:/Users/Admin（无密码）/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe';
const out=path.join(root,'output/slides');
const build=path.join(root,'output/slide-build/business-v7');
await fs.mkdir(build,{recursive:true});
const pres=Presentation.create({slideSize:{width:1280,height:720}});
const C={navy:'#14263D',teal:'#168780',ink:'#263445',muted:'#607083',line:'#DCE3E9',pale:'#F3F7F8',white:'#FFFFFF'};
function rect(s,x,y,w,h,fill){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill:'none',width:0}});}
function text(s,value,x,y,w,h,size=25,color=C.ink,bold=false){
 const shape=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 shape.text=value;shape.text.style={fontSize:size,typeface:'Segoe UI',color,bold,insets:0,verticalAlignment:'top',autoFit:'none',wrap:'square'};return shape;
}
function base(n,title,sub){
 const s=pres.slides.add();s.background.fill=C.white;
 text(s,'DEEPINSIGHT MINI',60,32,700,26,17,C.teal,true);
 text(s,title,60,80,1160,75,43,C.navy,true);
 if(sub)text(s,sub,60,166,1160,52,23,C.muted);
 rect(s,60,672,1160,1,C.line);
 text(s,'London Office Market AI Agent   /   Business Team briefing',60,687,1080,22,13,C.muted);
 text(s,String(n),1175,684,40,24,16,C.muted);
 return s;
}
function section(s,title,body,x,y,w=350){
 rect(s,x,y,w,3,C.teal);
 text(s,title,x,y+22,w,64,29,C.navy,true);
 text(s,body,x,y+95,w,125,24,C.ink);
}


async function screenshot(s,name,x,y,w,h,alt){
 s.images.add({blob:new Uint8Array(await fs.readFile(path.join(out,'v7-screenshots',name))),contentType:'image/png',alt,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function side(s,items){
 rect(s,846,244,1,375,C.line);
 items.forEach((a,i)=>{const y=244+i*133;text(s,a[0],875,y,345,44,27,C.teal,true);text(s,a[1],875,y+47,338,82,22,C.ink);});
}
async function product(n,title,sub,image,items,caption,notes){
 const s=base(n,title,sub);rect(s,50,230,780,405,C.pale);
 await screenshot(s,image,55,234,770,397,title+' actual public application screenshot');
 side(s,items);text(s,caption,55,643,775,24,16,C.muted);s.speakerNotes.text=notes;return s;
}
{
 const s=pres.slides.add();s.background.fill=C.navy;
 text(s,'DEEPINSIGHT MINI',55,35,1000,28,18,'#64D0C8',true);
 text(s,'Less time searching.\nMore time assessing the market.',55,110,700,160,44,C.white,true);
 text(s,'A London office market research assistant designed to reduce recurring preparation work.',55,301,680,90,25,'#D2DFEA');
 await screenshot(s,'home.png',775,118,450,290,'Actual product homepage and Ask AI entry');
 text(s,'Live homepage and Ask AI entry',780,423,440,27,18,'#D2DFEA');
 const items=[['Less manual collection','Scheduled checks bring registered public sources into one place.'],['Quicker research follow-up','Ask questions, inspect evidence and keep the research context.'],['Reusable team briefings','Save HTML reports with original links and visible evidence gaps.']];
 items.forEach((a,i)=>{const x=55+i*398;rect(s,x,494,355,3,'#4CB9B1');text(s,a[0],x,515,355,66,27,C.white,true);text(s,a[1],x,586,350,75,22,'#D2DFEA');});
 text(s,'London Office Market AI Agent   /   Business Team briefing',55,689,1100,20,13,'#D2DFEA');
 s.speakerNotes.text='19 October 2026. Product homepage captured from the real public Mini deployment, not a mock-up. Benefit statements describe intended reductions in repeated tasks, not measured hours saved or ROI. Evidence: output/evidence/railway/DEPLOYMENT_RECEIPT.json. Login information is in the accompanying email. The separate Lite architecture is linked in that email.';
}
await product(2,'Ask AI: investigate and check the answer','Ask a business question, follow up and inspect the supporting source.',
 'ask-ai.png',[
 ['Ask naturally','Explore occupier demand, planning news or a specific market question.'],
 ['Check the evidence','Review source quotations and distinguish facts from interpretations.'],
 ['Add your own context','Upload a document or choose an available model for the next question.'],
 ],'Actual Ask AI response from the public demo.',
 'Actual public browser question: What could the Silk Street planning approval mean for an office occupier? Explain business implications and flag what needs checking. Screenshot and response receipt: output/slides/v7-screenshots/ask-ai.png and ask-result.json. Sources are untrusted evidence and interpretations require analyst review. File upload and model switching were separately tested in public browser acceptance. No unapproved numeric claims are asserted.');
await product(3,'Overview: inspect the market at a glance','Indicators, filters and original evidence support the same research question.',
 'overview.png',[
 ['Scan the indicators','Review rents, vacancy, leasing, supply and macro context in one view.'],
 ['Focus the comparison','Filter submarkets and periods, then inspect the available observations.'],
 ['Open the source','See the publisher, reporting period and review status behind a figure.'],
 ],'Actual dashboard in source-inspection mode. Figures remain pending review.',
 'Actual public /overview screenshot, scrolled to KPI observations and charts, source-reported inspection mode. SQL filters and evidence drilldown are live. Some office series contain only a single period; no fabricated history is plotted. 101 retained observations are pending human review; default approved analysis withholds unsupported numeric conclusions. Dedicated Canary Wharf/Midtown and hybrid-working coverage remain incomplete.');
await product(4,'Monitor: reduce repeated source checking','A scheduled research routine keeps collection results and changes visible.',
 'monitor.png',[
 ['Check on a schedule','Monitoring is configured for 08:00 and 18:00, London time.'],
 ['Focus on changes','Compare saved snapshots and separate new material from duplicates.'],
 ['See coverage gaps','Inspect source failures and incomplete checks before drawing conclusions.'],
 ],'Actual Monitor page with saved collection results and source health.',
 'Actual public /monitor page. Public sources include Savills, City of London, Bank of England and ONS. A real cloud check completed 7/7 endpoints and generated AI analysis plus HTML. A controlled real APScheduler execution also completed in an isolated persistent clone. Natural 08:00/18:00 multi-day reliability was not claimed. No approved metric change does not imply an unchanged market. External push delivery remains disabled without recipient configuration and authorization.');
await product(5,'Reports: prepare a briefing the team can review','A saved report brings findings, original sources and limitations together.',
 'report.png',[
 ['Prepare the handover','Use a structured HTML briefing for a meeting or research follow-up.'],
 ['Keep the evidence','Retain source links, research context and the limits of the analysis.'],
 ['Reuse the work','Return to saved reports instead of rebuilding the briefing from scratch.'],
 ],'Actual generated HTML report. Evidence gaps remain visible.',
 'Actual public HTML report 42c5a0ba9b58491e84e5193eb8bb2e50. Research mandate, source-linked interpretation and INSUFFICIENT_EVIDENCE status are visible in the report. This status reflects missing approved numeric evidence; collection success does not approve market conclusions. HTML reports and raw originals survived a real service restart and redeployment. PDF is paused. Screenshot: output/slides/v7-screenshots/report.png.');
{
 const s=base(6,'What the team gains, and what comes next','A repeatable research workflow today, with expansion guided by business priorities.');
 text(s,'Business advantages today',60,245,550,44,29,C.navy,true);
 text(s,'Next priorities',680,245,540,44,29,C.navy,true);
 const left=[['Evidence you can check','Original sources and quotations support faster fact checking.'],['Monitoring with memory','Snapshots and deduplication reduce repeated reading.'],['Briefings you can reuse','Dashboard views and cited HTML support review and handover.']];
 const right=[['Wider market coverage','Licensed broker data and deeper submarket history.'],['Relevant delivery','Authorized email or Teams alerts for the right people.'],['Portfolio context','Asset watchlists and connections to existing business systems.']];
 for(const [items,x] of [[left,60],[right,680]])items.forEach((a,i)=>{const y=306+i*102;rect(s,x,y,530,2,C.line);text(s,a[0],x,y+12,530,32,24,C.teal,true);text(s,a[1],x,y+46,530,52,21,C.ink);});
 text(s,'Pilot measures: preparation time, verification time, useful alerts and analyst corrections.',60,620,1160,29,21,C.ink,true);
 text(s,'Public-source PoC. Pending figures need analyst review. Wider coverage and integrations are planned.',60,650,1160,19,14,C.muted);
 s.speakerNotes.text='Benefits are qualitative and no measured percentage time saving or ROI is claimed. Proposed pilot: compare recurring briefing preparation time, evidence retrieval time, useful-alert rate and analyst corrections before and after adoption. Roadmap features, broker access, dedicated submarket history, Teams, portfolio watchlists and enterprise integrations require further development or authorization. Current Mini is a live gated demo. All five screenshots are actual public app pages from this delivery.';
}
for(const [i,s] of pres.slides.items.entries()){
 const png=await pres.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(out,`v7-business-slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(path.join(build,'deck.proto.json'),JSON.stringify(pres.toProto()));
const candidate=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(pres)).save(candidate);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const finalPath=path.join(out,'DeepInsight_Mini_Business_Team_v7_Screenshots.pptx');
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,
 pythonExecutable:python,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:6,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'design',families:['Segoe UI']},verifyArtifactToolImport:true,
 receiptPath:path.join(build,'validation.json')});
console.log(JSON.stringify(result));
