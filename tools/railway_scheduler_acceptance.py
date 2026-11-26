"""Actual cloud scheduler/date trigger against an isolated persistent clone.

Production morning/evening slots are not consumed by an early acceptance run.
No mock sources, models or notification transports are introduced.
"""
from tools.railway_remote import remote_python
from tools.railway_acceptance import OUT

CODE = r'''
import sqlite3,os,subprocess,sys,json
from pathlib import Path
from contextlib import closing
from app.database import Store
root=Path('/persist/acceptance/scheduler')
data=root/'data'
data.mkdir(parents=True,exist_ok=True)
target=data/'market.sqlite3'
if target.exists():
    raise RuntimeError('Preserve prior acceptance evidence; use a new isolated directory.')
with closing(sqlite3.connect('/persist/data/market.sqlite3')) as source, closing(sqlite3.connect(target)) as sink:
    source.backup(sink)
store=Store(target)
store.execute('DELETE FROM schedule_slots')
store.set_setting('notification_mode','disabled')
store.set_setting('email_recipient','')
environment=dict(os.environ,MINI_DATA_DIR=str(data),MINI_OUTPUT_DIR=str(root/'output'))
result=subprocess.run([sys.executable,'-m','app.monitoring.scheduler','--acceptance-delay','2'],env=environment,capture_output=True,text=True,timeout=240)
latest=store.one('SELECT * FROM monitor_runs ORDER BY started_at DESC LIMIT 1')
print(json.dumps({'execution':'Real Railway Linux APScheduler controlled date trigger; isolated persistent database clone','exit_code':result.returncode,'stdout':result.stdout[-2000:],'stderr':result.stderr[-3000:],'slots':store.query('SELECT * FROM schedule_slots'),'last_run':latest,'worker':store.setting('apscheduler_worker'),'heartbeat':store.setting('scheduler_heartbeat'),'sources':store.query('SELECT id,status,last_success,error FROM sources')}))
'''


if __name__ == '__main__':
    result = remote_python(CODE, timeout=270)
    (OUT/'05-controlled-scheduler.json').write_text(result.stdout,encoding='utf-8')
    (OUT/'05-controlled-scheduler-transport.txt').write_text(result.stderr,encoding='utf-8')
    print('Remote scheduler acceptance exit',result.returncode,flush=True)
    print(result.stdout[:2500],flush=True)
