"""Read-only release check. Never rotates credentials or updates the identity lock."""
import base64
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import httpx

from app.config import ROOT
from app.secrets import protect


def fingerprint(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def validate_identity(lock, status, variables):
    """Reject drift without embedding any observed secret in error messages."""
    def require(condition, name):
        if not condition:
            raise ValueError('Demo stability mismatch: ' + name)

    require(status.get('id') == lock['project_id'], 'project')
    environments = [edge['node'] for edge in status['environments']['edges']
                    if edge['node']['id'] == lock['environment_id']]
    require(len(environments) == 1, 'environment')
    environment = environments[0]
    services = [edge['node'] for edge in environment['serviceInstances']['edges']
                if edge['node']['serviceId'] == lock['service_id']]
    require(len(services) == 1, 'service')
    domains = services[0]['domains']['serviceDomains']
    require(any(x['id'] == lock['domain_id'] and x['domain'] == lock['host']
                for x in domains), 'public domain')
    volumes = [edge['node'] for edge in environment['volumeInstances']['edges']
               if edge['node']['serviceId'] == lock['service_id']
               and edge['node']['volume']['id'] == lock['volume_id']]
    require(len(volumes) == 1, 'persistent volume')
    volume = volumes[0]
    require(volume['mountPath'] == lock['mount_path'], 'volume mount')
    require(volume.get('state') == 'READY' and not volume.get('isPendingDeletion')
            and not volume.get('deletedAt'), 'volume readiness')
    require(variables.get('MINI_PUBLIC_HOST') == lock['host'], 'public host setting')
    for name, expected in lock['credential_fingerprints'].items():
        require(fingerprint(variables.get(name, '')) == expected, name)


def railway_json(*args):
    executable = shutil.which('railway')
    if not executable:
        candidates = sorted((Path.home() / '.codex/tools/railway').glob('*/railway.exe'))
        if not candidates:
            raise ValueError('Railway CLI unavailable; install and log in before checking.')
        executable = str(candidates[-1])
    result = subprocess.run([executable, *args, '--json'], cwd=ROOT,
                            capture_output=True, text=True, encoding='utf-8',
                            errors='replace', timeout=60)
    if result.returncode:
        raise ValueError('Railway read-only command failed; verify CLI authentication and project link.')
    return json.loads(result.stdout)


def private_credentials(name):
    path = ROOT / 'data/private/railway' / name
    return json.loads(protect(base64.b64decode(path.read_bytes()), decrypt=True))


def check_access(lock):
    mini_url = 'https://' + lock['host']
    operator = private_credentials('operator.sealed')
    if fingerprint(operator['admin_token']) != lock['credential_fingerprints']['MINI_ADMIN_TOKEN']:
        raise ValueError('Original local access credential differs from the locked identity.')
    with httpx.Client(base_url=mini_url, timeout=45, follow_redirects=True) as client:
        login = client.post('/login', data={'token': operator['admin_token']},
                            headers={'Origin': mini_url})
        if login.status_code != 200 or login.url.path != '/' or 'csrf-token' not in login.text:
            raise ValueError('Mini original access code did not authenticate.')
        checks = {}
        for path in ['/health', '/ask', '/overview', '/monitor', '/reports']:
            response = client.get(path)
            if response.status_code != 200 or response.url.path == '/login':
                raise ValueError('Mini page unavailable: ' + path)
            checks[path] = response.status_code
    lite = private_credentials('lite-access.sealed')
    if lite['username'] != lock['lite']['username'] or fingerprint(lite['password']) != lock['lite']['password_fingerprint']:
        raise ValueError('Lite local credentials differ from the locked identity.')
    response = httpx.get(lock['lite']['url'], auth=(lite['username'], lite['password']),
                         follow_redirects=True, timeout=45)
    if response.status_code != 200:
        raise ValueError('Lite original credentials did not authenticate.')
    return {'mini': {'url': mini_url, 'original_login': 200, 'pages': checks},
            'lite': {'url': lock['lite']['url'], 'original_login': 200}}


def main():
    receipt = {'checked_at': datetime.now(timezone.utc).isoformat(), 'status': 'FAIL'}
    try:
        lock = json.loads((ROOT / 'deployment/demo-lock.json').read_text(encoding='utf-8'))
        status = railway_json('status')
        variables = railway_json('variable', 'list', '--service', lock['service_id'],
                                 '--environment', lock['environment_id'])
        validate_identity(lock, status, variables)
        receipt.update(check_access(lock))
        receipt['status'] = 'PASS'
    except (ValueError, KeyError, OSError, httpx.HTTPError, subprocess.SubprocessError):
        # Do not serialize exceptions: HTTP/CLI errors can contain sensitive context.
        receipt['error'] = 'Check failed. Inspect identity, local sealed credentials, CLI access and service availability.'
    out = ROOT / 'output/evidence/railway/stability-check.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps(receipt, indent=2))
    return 0 if receipt['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
