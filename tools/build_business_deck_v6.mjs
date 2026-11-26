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
const build=path.join(root,'output/slide-build/business-v6');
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
 text(s,title,60,84,1160,112,45,C.navy,true);
 if(sub)text(s,sub,60,194,1160,58,23,C.muted);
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

// 1. Business problem and value proposition, without invented ROI.
{
 const s=pres.slides.add();s.background.fill=C.navy;
 text(s,'DEEPINSIGHT MINI',60,34,1100,26,18,'#64D0C8',true);
 text(s,'Less time gathering data.\nMore time understanding the market.',60,100,1160,145,49,C.white,true);
 text(s,'A shared research workflow for London office market analysts, asset managers and business teams.',60,272,1080,76,26,'#D2DFEA');
 const items=[
  ['Less repeated searching','Scheduled checks bring registered research, planning and macro sources into one place.'],
  ['Less reading of duplicates','Saved history separates newly found material from changes that need attention.'],
  ['Less briefing preparation','Questions, source links and reusable HTML reports support the same daily workflow.'],
 ];
 items.forEach((a,i)=>{const x=60+i*397;rect(s,x,394,355,3,'#4CB9B1');text(s,a[0],x,418,355,75,29,C.white,true);text(s,a[1],x,510,350,108,23,'#D2DFEA');});
 text(s,'The business goal: give analysts more time for interpretation, decisions and follow-up.',60,653,1150,32,22,'#83DDD5',true);
 s.speakerNotes.text='Business audience, 19 October 2026. Benefits describe intended reductions in repeated tasks, not measured productivity or ROI. The PoC automates registered public-source collection, retained history, tool-assisted questions and HTML reporting. It does not replace analyst judgement or comprehensive market subscriptions. Deployment evidence: output/evidence/railway/DEPLOYMENT_RECEIPT.json.';
}

// 2. An actual product example, linked to business questions.
{
 const s=base(2,'One place to scan, question and explain the market','The dashboard gives the starting point. Ask AI carries the research forward.');
 rect(s,60,273,720,340,C.pale);
 s.images.add({blob:new Uint8Array(await fs.readFile(path.join(out,'business-v6-actual-chart.png'))),contentType:'image/png',alt:'Actual public dashboard CPI chart with retained source, period and pending-review label',fit:'contain',position:{left:72,top:280,width:696,height:326}});
 text(s,'Actual public demo: source-reported CPI history, pending review.',60,624,720,35,17,C.muted);
 const items=[
  ['Scan the market','Rent, vacancy, take-up, supply and macro indicators, with available periods and sources.'],
  ['Investigate a question','Filter a submarket, ask follow-ups, inspect original evidence or add a document.'],
  ['Share the findings','Generate an HTML briefing with citations and visible evidence gaps.'],
 ];
 items.forEach((a,i)=>{const y=266+i*132;text(s,a[0],830,y,380,44,28,C.teal,true);text(s,a[1],830,y+47,375,82,23,C.ink);});
 s.speakerNotes.text='Screenshot captured from the actual Railway public application on 19 October 2026, /overview, metric cpi_inflation, last 12 saved months, source-reported inspection mode. Image: output/slides/business-v6-actual-chart.png. Charts show retained observations rather than an assurance of current publication coverage. Office series often have only a single retained period. Source periods and review status are visible. Live browser checks verified SQL filters, evidence drilldown, document upload and follow-up chat. Dedicated Canary Wharf/Midtown coverage remains incomplete.';
}

// 3. Business operating rhythm and division of work.
{
 const s=base(3,'A repeatable briefing before the next meeting','The agent handles recurring preparation. Analysts review implications and decide what matters.');
 const stages=[
  ['01','Collect updates','Check registered sources on a London-time schedule.'],
  ['02','Review changes','Compare saved snapshots and remove repeated material.'],
  ['03','Investigate','Ask targeted questions and inspect the cited evidence.'],
  ['04','Brief the team','Save an HTML report for a meeting or follow-up.'],
 ];
 stages.forEach((a,i)=>{const x=60+i*298;rect(s,x,287,260,3,C.line);text(s,a[0],x,310,260,53,40,C.teal,true);text(s,a[1],x,380,267,44,28,C.navy,true);text(s,a[2],x,440,260,105,24,C.ink);});
 rect(s,60,575,1160,72,C.pale);
 text(s,'08:00 / 18:00',80,591,260,39,28,C.teal,true);
 text(s,'London time. Monitoring runs independently of the browser.',365,592,825,42,24,C.ink);
 s.speakerNotes.text='Deployment uses a web process and an independent scheduler with shared persistent SQLite, originals and reports. The 08:00 and 18:00 Europe/London preferences survived an actual Railway restart. Real cloud controlled APScheduler execution in an isolated persistent clone completed 7/7 source checks, AI analysis and HTML reporting. Natural daily clock executions and multi-day reliability were not observed during acceptance. External push delivery remains disabled pending recipient details and sending authorization. Collection success and absence of approved metric changes do not establish that the market is unchanged.';
}

// 4. Specific differentiators translated into operational benefits.
{
 const s=base(4,'Built for research the team can check and reuse','The difference is a repeatable evidence workflow around the conversation.');
 const items=[
  [60,278,'Faster fact checking','Every supported claim leads back to the original source, quotation and reporting context.'],
  [670,278,'Clearer comparisons','Structured calculations check definitions, units and periods before releasing numeric conclusions.'],
  [60,460,'Less repeated reading','Retained snapshots and deduplication help the team focus on updates between briefings.'],
  [670,460,'Easier handover','Dashboard views and cited HTML reports make the same evidence easier to share and revisit.'],
 ];
 items.forEach(([x,y,title,body])=>{rect(s,x,y,550,3,C.teal);text(s,title,x,y+20,550,47,30,C.navy,true);text(s,body,x,y+77,535,94,24,C.ink);});
 s.speakerNotes.text='These are qualitative business benefits enabled by implemented mechanisms; no measured hours saved or ROI is claimed. The numeric evidence gate checks document integrity, review approval, compatible definitions/units/periods and conflicting observations. Agent tools cannot approve evidence. Original raw files and evidence hashes persist. Four real cloud model connections were tested, but model variety is an implementation option rather than proof of business impact. Records: output/evidence/railway/DEPLOYMENT_RECEIPT.json, final-source-verification.json and 07-persistence-result.json. The PoC currently has zero approved numeric observations; candidate figures are explicitly pending inspection.';
}

// 5. A business-owned expansion plan and an honest measurement proposal.
{
 const s=base(5,'A focused pilot, with a clear path to expansion','Prioritize the team’s coverage gaps and measure the work the product removes.');
 const columns=[
  ['Start with the daily workflow','Review collected figures and test the briefing in one recurring team meeting.','Prove usefulness with analysts.'],
  ['Expand market coverage','Add licensed broker data, deeper submarket history and authorized email or Teams alerts.','Make monitoring more relevant.'],
  ['Connect portfolio decisions','Add asset watchlists, portfolio exposure and links to the team’s existing systems.','Move from market news to actions.'],
 ];
 columns.forEach((a,i)=>{const x=60+i*397;rect(s,x,278,355,3,C.teal);text(s,a[0],x,300,350,84,29,C.navy,true);text(s,a[1],x,403,350,121,24,C.ink);text(s,a[2],x,545,350,60,24,C.teal,true);});
 text(s,'Pilot measures: briefing preparation time, time to verify a claim, useful alerts and analyst corrections.',60,612,1160,48,21,C.ink,true);
 s.speakerNotes.text='Roadmap items are planned, not shipped features. A proposed pilot compares the same recurring briefing workflow before and after adoption, measuring preparation time, evidence retrieval time, relevant alert rate and analyst corrections. No percentage improvement or financial outcome has been measured. Current boundary: 101 retained observations await human review, with incomplete dedicated Canary Wharf/Midtown and hybrid-working coverage. Licensed sources require access rights and budget. External recipients require authorization. Portfolio/CRM/Teams integrations and personalized asset risk views are future work. The live Mini demo is https://deepinsight-mini-web-production.up.railway.app; login details are in the accompanying email. Lite is a separate alternative architecture described in that email.';
}

for(const [i,s] of pres.slides.items.entries()){
 const png=await pres.export({slide:s,format:'png',scale:1});
 await fs.writeFile(path.join(out,`v6-business-slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
await fs.writeFile(path.join(build,'deck.proto.json'),JSON.stringify(pres.toProto()));
const candidate=path.join(build,'candidate.pptx');
await (await PresentationFile.exportPptx(pres)).save(candidate);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
const finalPath=path.join(out,'DeepInsight_Mini_Business_Team_v6.pptx');
const result=await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath,
 pythonExecutable:python,
 integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 explicitTotalSlideCount:5,requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'design',families:['Segoe UI']},verifyArtifactToolImport:true,
 receiptPath:path.join(build,'validation.json')});
console.log(JSON.stringify(result));
