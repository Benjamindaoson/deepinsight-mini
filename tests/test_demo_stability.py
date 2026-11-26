import copy

import pytest

from tools import demo_stability
from tools.demo_stability import fingerprint, validate_identity


@pytest.fixture
def deployment():
    lock = {
        'project_id': 'project', 'environment_id': 'environment',
        'service_id': 'service', 'volume_id': 'volume', 'mount_path': '/persist',
        'domain_id': 'domain', 'host': 'demo.example.org',
        'credential_fingerprints': {
            name: fingerprint(value) for name, value in
            {'MINI_ADMIN_TOKEN': 'original-token', 'MINI_VAULT_KEY': 'original-master'}.items()
        },
    }
    variables = {'MINI_ADMIN_TOKEN': 'original-token', 'MINI_VAULT_KEY': 'original-master',
                 'MINI_PUBLIC_HOST': lock['host']}
    status = {'id': 'project', 'environments': {'edges': [{'node': {
        'id': 'environment',
        'serviceInstances': {'edges': [{'node': {
            'serviceId': 'service', 'domains': {'serviceDomains': [
                {'id': 'domain', 'domain': lock['host']} ]},
        }}]},
        'volumeInstances': {'edges': [{'node': {
            'serviceId': 'service', 'volume': {'id': 'volume'}, 'mountPath': '/persist',
            'state': 'READY', 'isPendingDeletion': False,
        }}]},
    }}]}}
    return lock, status, variables


def test_original_deployment_is_accepted(deployment):
    validate_identity(*deployment)


@pytest.mark.parametrize('field', ['MINI_ADMIN_TOKEN', 'MINI_VAULT_KEY', 'MINI_PUBLIC_HOST'])
def test_changed_credentials_or_public_host_are_rejected(deployment, field):
    lock, status, variables = deployment
    variables[field] = 'changed'
    with pytest.raises(ValueError):
        validate_identity(lock, status, variables)


def test_failed_check_returns_nonzero_without_exposing_cli_secrets(tmp_path, monkeypatch, capsys):
    deployment_dir = tmp_path / 'deployment'
    deployment_dir.mkdir()
    (deployment_dir / 'demo-lock.json').write_text('{}', encoding='utf-8')
    monkeypatch.setattr(demo_stability, 'ROOT', tmp_path)

    def fail(*args):
        raise ValueError('sensitive-provider-key-must-not-be-printed')

    monkeypatch.setattr(demo_stability, 'railway_json', fail)
    assert demo_stability.main() == 1
    assert 'sensitive-provider-key' not in capsys.readouterr().out
    receipt = (tmp_path / 'output/evidence/railway/stability-check.json').read_text()
    assert 'sensitive-provider-key' not in receipt
    assert 'FAIL' in receipt


@pytest.mark.parametrize('kind', ['project', 'environment', 'service', 'domain', 'volume', 'mount', 'deleting'])
def test_replaced_infrastructure_is_rejected(deployment, kind):
    lock, status, variables = copy.deepcopy(deployment)
    environment = status['environments']['edges'][0]['node']
    service = environment['serviceInstances']['edges'][0]['node']
    volume = environment['volumeInstances']['edges'][0]['node']
    if kind == 'project':
        status['id'] = 'replacement'
    elif kind == 'environment':
        environment['id'] = 'replacement'
    elif kind == 'service':
        service['serviceId'] = 'replacement'
    elif kind == 'domain':
        service['domains']['serviceDomains'][0]['domain'] = 'replacement.example.org'
    elif kind == 'volume':
        volume['volume']['id'] = 'replacement'
    elif kind == 'mount':
        volume['mountPath'] = '/temporary'
    else:
        volume['isPendingDeletion'] = True
    with pytest.raises(ValueError):
        validate_identity(lock, status, variables)
