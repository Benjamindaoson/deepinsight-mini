"""Actual public deployment checks. Secrets are read from a local encrypted vault."""
import base64
import json
import re
import time
from contextlib import closing

import httpx

from app.config import ROOT
from app.secrets import protect

URL = 'https://deepinsight-mini-web-production.up.railway.app'
OUT = ROOT / 'output/evidence/railway'


def access_token():
    private = ROOT / 'data/private/railway/operator.sealed'
    return json.loads(protect(base64.b64decode(private.read_bytes()), decrypt=True))['admin_token']


def authenticated_client():
    client = httpx.Client(base_url=URL, timeout=45, follow_redirects=True)
    response = client.post('/login', data={'token': access_token()}, headers={'Origin': URL})
    response.raise_for_status()
    assert response.url.path == '/', 'Application sign-in did not complete.'
    csrf = re.search(r'name="csrf-token" content="([^"]+)"', response.text).group(1)
    client.headers.update({'X-CSRF-Token': csrf, 'Origin': URL})
    return client


def save(name, value):
    (OUT / (name + '.json')).write_text(json.dumps(value, indent=2), encoding='utf-8')


def wait_job(client, job, name, maximum=270):
    identity = job['id']
    started = time.monotonic()
    last_message = 0
    while time.monotonic() - started < maximum:
        response = client.get('/api/jobs/' + identity)
        response.raise_for_status()
        current = response.json()
        if current['status'] != 'RUNNING':
            save(name, current)
            print(name, current['status'], 'id', identity, 'elapsed', round(time.monotonic()-started), flush=True)
            return current
        if time.monotonic() - last_message > 30:
            print(name, current.get('phase'), flush=True)
            last_message = time.monotonic()
        time.sleep(3)
    save(name, {'status': 'TIMEOUT', 'job_id': identity})
    raise TimeoutError('Public job exceeded acceptance wait: ' + name)


def post(client, path, body=None):
    response = client.post(path, json=body or {})
    response.raise_for_status()
    return response.json()


def ask(client, question, name, conversation=None):
    state = client.get('/api/providers').json()
    profile = next(x for x in state['profiles'] if x['scope'] == 'workspace')
    body = {'question': question, 'selection': {'profile_id': profile['id'], 'model': 'gpt-5.6-terra', 'thinking': 'low'}}
    if conversation:
        body['conversation_id'] = conversation
    return wait_job(client, post(client, '/api/ask', body), name)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with closing(authenticated_client()) as client:
        unauth = httpx.get(URL + '/api/runtime/resources', timeout=20)
        assert unauth.status_code == 401
        denied = client.post('/api/settings', json={}, headers={'X-CSRF-Token': 'invalid'})
        assert denied.status_code == 403
        save('security-boundaries', {'unauthenticated_resources': 401, 'invalid_csrf': 403})
        save('resources-before', client.get('/api/runtime/resources').json())
        profile = next(x for x in client.get('/api/providers').json()['profiles'] if x['scope'] == 'workspace')
        catalog = post(client, '/api/providers/' + profile['id'] + '/models')
        save('provider-catalog', catalog)
        assert any(x['id'] == 'gpt-5.6-terra' for x in catalog['models'])
        print('Real provider catalog:', len(catalog['models']), 'models', flush=True)
        approved = client.get('/api/dashboard/overview').json()
        pending = client.get('/api/dashboard/overview', params={'status': 'ALL'}).json()
        city = client.get('/api/dashboard/overview', params={'status': 'ALL', 'geography': 'City', 'metric': 'vacancy_rate'}).json()
        save('dashboard-approved', approved)
        save('dashboard-collected', pending)
        save('dashboard-city-vacancy', city)
        assert all(x['geography'] == 'City' and x['metric'] == 'vacancy_rate' for x in city['observations'])
        print('Dashboard SQL filters returned', len(city['observations']), 'City vacancy rows', flush=True)

        first = ask(client, 'Prepare a concise London office market briefing with prime rents, vacancy rates, recent developments and verifiable sources.', '01-briefing')
        cid = first.get('result', {}).get('conversation_id')
        second = ask(client, 'Show the original source, reporting period and evidence supporting the West End vacancy figure. If there is no reviewed figure, say so explicitly; inspect collected evidence without approving it.', '02-evidence', cid)
        third = ask(client, 'What does this evidence imply for office occupiers?', '03-followup', cid)
        save('conversation', client.get('/api/conversations/' + cid).json())
        monitor = wait_job(client, post(client, '/api/monitor'), '04-monitor', maximum=420)
        save('monitor-status', client.get('/api/monitor/status').json())
        save('monitor-runs', client.get('/api/monitor/runs').json())
        save('monitor-signals', client.get('/api/monitor/signals').json())
        change = ask(client, 'Use the existing monitor status and verified changes tools to tell me what changed since the previous verified snapshot. Explain collection changes separately from approved market metric changes. Do not launch another collection.', '04b-change-explanation', cid)
        settings = post(client, '/api/settings', {'morning_time': '08:00', 'evening_time': '18:00', 'notification_mode': 'disabled', 'scheduled_ai_analysis': True})
        save('05-settings', settings)
        report = post(client, '/api/reports', {'agent_run_id': third.get('result', {}).get('agent_run_id')})
        report_response = client.get(report['url'])
        report_response.raise_for_status()
        (OUT / 'cloud-report.html').write_text(report_response.text, encoding='utf-8')
        save('06-report', report | client.get('/api/reports/' + report['report_id']).json())
        assert 'London Office' in report_response.text
        assert not re.search(r'[\u4e00-\u9fff]', report_response.text)
        print('HTML report:', report['report_id'], len(report_response.content), 'bytes', flush=True)

        invalid = post(client, '/api/providers', {'provider': 'toapis', 'label': 'Controlled invalid-key acceptance', 'api_key': 'SYNTHETIC_INVALID_KEY_ACCEPTANCE_ONLY'})
        denied = client.post('/api/providers/' + invalid['id'] + '/models', json={})
        assert denied.status_code == 400 and '401' in denied.text
        assert 'SYNTHETIC_INVALID_KEY_ACCEPTANCE_ONLY' not in denied.text
        post(client, '/api/providers/' + invalid['id'] + '/remove')
        large = client.post('/api/ask', json={'question': 'x' * 4001})
        assert large.status_code == 422
        overflow = client.post('/api/ask', content=b'x' * 65537, headers={'Content-Type': 'application/json'})
        assert overflow.status_code == 413
        save('08-faults', {'real_invalid_credential_catalog': {'status_code': denied.status_code, 'detail': denied.json()}, 'question_length': large.status_code, 'request_bytes': overflow.status_code, 'synthetic_input_label': 'Invalid-key string is an intentional fixture, upstream HTTP response is real.'})
        save('resources-after', client.get('/api/runtime/resources').json())
        save('acceptance-index', {'conversation_id': cid, 'report_id': report['report_id'], 'run_ids': [x.get('result', {}).get('agent_run_id') for x in [first, second, third, change]], 'monitor': monitor.get('result', {}), 'api_checks_finished': True})
        print('API acceptance completed; review exact outcomes in saved receipts.', flush=True)


if __name__ == '__main__':
    main()
