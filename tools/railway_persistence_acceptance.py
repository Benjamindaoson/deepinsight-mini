"""Restart the actual service and verify volume-backed state and browser identity."""
import base64
import hashlib
import json
import subprocess
import time
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

from app.browser import launch_chromium
from app.config import ROOT
from app.secrets import protect
from tools.railway_acceptance import OUT, URL
from tools.railway_remote import remote_python

SNAPSHOT = r'''
import json,hashlib,os
from pathlib import Path
from app.database import Store
from app.railway_runtime import resource_metrics
from app.services.scheduler import next_slots
s=Store()
def digest(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()
docs=s.query('SELECT id,raw_path,raw_hash FROM documents')
reports=s.query('SELECT id,html_path FROM reports')
processes={p:Path('/proc',p,'cmdline').read_bytes().decode().replace(chr(0),' ') for p in os.listdir('/proc') if p.isdigit() and int(p)<6}
print(json.dumps({'counts':{t:s.one('SELECT count(*) n FROM '+t)['n'] for t in ['documents','observations','conversations','agent_runs','reports']},'originals':{x['id']:digest(x['raw_path']) for x in docs},'original_hashes_valid':all(digest(x['raw_path'])==x['raw_hash'] for x in docs),'report_files':{x['id']:digest(x['html_path']) for x in reports},'vault_files':{p.name:digest(p) for p in Path('/persist/data/private/providers').glob('*.sealed')},'session_secret_hash':digest('/persist/data/.session-secret'),'morning_time':s.setting('morning_time'),'evening_time':s.setting('evening_time'),'next_slots':next_slots(s),'scheduler_worker':s.setting('apscheduler_worker'),'production_slots':s.query('SELECT * FROM schedule_slots'),'processes':processes,'resources':resource_metrics()}))
'''


def snapshot(name):
    result = remote_python(SNAPSHOT, timeout=30)
    if result.returncode:
        raise RuntimeError(result.stderr)
    value = json.loads(result.stdout)
    (OUT/(name+'.json')).write_text(json.dumps(value, indent=2), encoding='utf-8')
    return value


def main():
    before = snapshot('07-before-restart')
    cli = Path.home()/'.codex/tools/railway/5.70.0/railway.exe'
    result = subprocess.run([str(cli), 'restart', '--service', 'deepinsight-mini-web', '--yes', '--json'], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=45)
    (OUT/'07-restart-command.txt').write_text(result.stdout+'\n'+result.stderr,encoding='utf-8')
    assert result.returncode == 0
    after = None
    for _ in range(12):
        time.sleep(3)
        try:
            after = snapshot('07-after-restart')
            if after['scheduler_worker']['started_at'] != before['scheduler_worker']['started_at']:
                break
        except Exception:
            continue
    assert after and after['scheduler_worker']['started_at'] != before['scheduler_worker']['started_at']
    for field in ['counts', 'originals', 'report_files', 'vault_files', 'session_secret_hash', 'morning_time', 'evening_time', 'next_slots', 'production_slots']:
        assert before[field] == after[field], 'Persistent state mismatch: '+field
    assert after['original_hashes_valid']
    assert after['morning_time'] == '08:00' and after['evening_time'] == '18:00'
    print('Actual restart verified: database, originals, reports, encrypted keys, session secret and schedule persisted.',flush=True)

    state_path = ROOT/'data/private/railway/browser-session.sealed'
    state = json.loads(protect(base64.b64decode(state_path.read_bytes()), decrypt=True))
    browser_summary = json.loads((OUT/'09-browser-summary.json').read_text())
    with sync_playwright() as p:
        browser = launch_chromium(p)
        context = browser.new_context(storage_state=state, viewport={'width':1440,'height':1000})
        page = context.new_page()
        page.goto(URL+'/settings#api-connection',wait_until='networkidle')
        expect(page.locator('#provider-key')).to_be_visible()
        profiles = page.request.get(URL+'/api/providers').json()
        assert any(x['id']==browser_summary['personal_profile_id'] for x in profiles['profiles'])
        index = json.loads((OUT/'acceptance-index.json').read_text())
        page.goto(URL+'/reports/'+index['report_id'],wait_until='networkidle')
        assert 'London Office' in page.locator('body').inner_text()
        html = page.content()
        assert '<script>alert' not in html
        page.screenshot(path=str(OUT/'public-report-after-restart.png'),full_page=True)
        (OUT/'07-persistence-result.json').write_text(json.dumps({'status':'PASS','real_service_restart':True,'matching_fields':['database counts','public originals SHA256','HTML report SHA256','encrypted key files SHA256','session secret SHA256','London schedules','production deduplication slots'],'browser_session_survives':True,'personal_key_profile_survives':True,'report_url':URL+'/reports/'+index['report_id'],'report_html_sha256':hashlib.sha256(html.encode()).hexdigest()},indent=2),encoding='utf-8')
        browser.close()
    print('Existing public browser session, personal model profile and generated report survive restart.',flush=True)


if __name__ == '__main__':
    main()
