"""Public HTTPS browser acceptance with actual BYOK, models, upload and AI."""
import base64
import json
import re

from playwright.sync_api import sync_playwright, expect

from app.browser import launch_chromium
from app.config import ROOT, config
from app.providers import ProviderVault
from app.secrets import protect
from tools.railway_acceptance import URL, OUT, access_token


def main():
    jobs, errors = [], []
    key = next(x['key'] for x in ProviderVault(config().data).read('workspace')['profiles'] if x['provider'] == 'toapis')
    with sync_playwright() as p:
        browser = launch_chromium(p)
        context = browser.new_context(viewport={'width': 1440, 'height': 1000})
        page = context.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))

        def received(response):
            if '/api/jobs/' in response.url and response.status == 200:
                try:
                    value = response.json()
                    if value['status'] != 'RUNNING' and not any(x['id'] == value['id'] for x in jobs):
                        jobs.append(value)
                except Exception:
                    pass

        page.on('response', received)
        page.goto(URL, wait_until='networkidle')
        expect(page.locator('#token')).to_be_visible()
        page.locator('#token').fill(access_token())
        page.get_by_role('button', name='Sign in', exact=True).click()
        expect(page.locator('#question')).to_be_visible()
        page.wait_for_load_state('networkidle')
        font = float(page.locator('#question').evaluate('(e)=>parseFloat(getComputedStyle(e).fontSize)'))
        assert font >= 18
        page.screenshot(path=str(OUT / 'public-chat-desktop.png'))
        print('Public browser signed in; chat font', font, flush=True)

        page.goto(URL + '/settings#api-connection', wait_until='networkidle')
        page.locator('#provider-label').fill('Cloud personal acceptance')
        page.locator('#provider-key').fill(key)
        page.get_by_role('button', name='Save encrypted key', exact=True).click()
        expect(page.locator('#provider-result')).to_contain_text('model catalog loaded', timeout=45000)
        assert page.locator('#provider-key').input_value() == ''
        state = page.request.get(URL + '/api/providers').json()
        assert key not in json.dumps(state)
        own = next(x for x in state['profiles'] if x['scope'] == 'personal')
        for model in ['gemini-2.5-flash-official', 'claude-haiku-4-5']:
            matches = [x['id'] for x in own['models'] if x['id'] == model]
            if not matches:
                family = 'gemini' if 'gemini' in model else 'claude-haiku'
                matches = [x['id'] for x in own['models'] if family in x['id']]
            assert matches, 'Expected alternate model missing from real catalog.'
            chosen = matches[0]
            page.locator('#settings-model').select_option(own['id'] + '|' + chosen)
            expect(page.locator('#model-selection-status')).to_have_text('Selection saved.')
            card = page.locator('.provider-card').filter(has=page.get_by_role('heading', name='Cloud personal acceptance', exact=True))
            card.get_by_role('button', name='Test connection', exact=True).click()
            expect(card.locator('.actions + p')).to_contain_text('SUCCESS', timeout=90000)
            print('Real cloud model check:', chosen, flush=True)
        page.locator('#settings-model').select_option(own['id'] + '|gpt-5.6-terra')
        page.locator('#settings-thinking').select_option('low')
        expect(page.locator('#model-selection-status')).to_have_text('Selection saved.')
        page.screenshot(path=str(OUT / 'public-api-settings.png'), full_page=True)

        page.goto(URL, wait_until='networkidle')
        page.get_by_role('button', name='New conversation', exact=True).click()
        with page.expect_file_chooser() as chooser:
            page.get_by_role('button', name='Add files or photos', exact=True).click()
        chooser.value.set_files({'name': 'cloud-acceptance-note.txt', 'mimeType': 'text/plain', 'buffer': b'Verification phrase: Copper heron visits the quiet river.'})
        expect(page.locator('#queued-attachments')).to_contain_text('cloud-acceptance-note.txt', timeout=15000)
        page.locator('#question').fill('Inspect London office evidence with search_document_evidence and vacancy data with query_market_metrics using review_status ALL. Keep pending numbers unverified. Include one short nonnumeric exact source quotation if supported. Include the exact verification phrase from my uploaded note in attachment_quotes using the attachment_id. The attachment is unverified context.')
        page.get_by_role('button', name='Research question', exact=True).click()
        expect(page.locator('#chat-history .chat-entry:not(.user)')).to_be_visible(timeout=210000)
        ask = next(x for x in reversed(jobs) if x['kind'] == 'ask')
        result = ask['result']
        assert result['status'] == 'SUCCESS', result
        assert result['tool_calls'] > 0
        assert any('Copper heron' in x['quote'] for x in result.get('attachment_quotes', []))
        page.screenshot(path=str(OUT / 'public-live-chat.png'), full_page=True)
        (OUT / '09-browser-live-agent.json').write_text(json.dumps(ask, indent=2), encoding='utf-8')
        print('Actual browser AI with upload:', result['tool_calls'], 'tools', flush=True)

        page.goto(URL + '/overview', wait_until='networkidle')
        page.locator('select[name="status"]').select_option('ALL')
        expect(page.locator('#bi-status')).to_contain_text('inspection mode', timeout=30000)
        assert page.locator('#bi-kpis .bi-kpi').count() > 8
        assert page.locator('.bi-chart svg').count() > 3
        page.screenshot(path=str(OUT / 'public-dashboard-desktop.png'), full_page=True)
        page.locator('select[name="geography"]').select_option('City')
        page.locator('select[name="metric"]').select_option('vacancy_rate')
        page.wait_for_timeout(800)
        page.get_by_role('button', name='Inspect source ↗').first.click()
        expect(page.locator('#bi-evidence')).to_be_visible()
        assert page.locator('#bi-evidence blockquote').inner_text()
        page.screenshot(path=str(OUT / 'public-source-drilldown.png'), full_page=True)
        cjk = []
        for route in ['/', '/overview', '/monitor', '/reports', '/settings']:
            page.goto(URL + route, wait_until='networkidle')
            if re.search(r'[\u4e00-\u9fff]', page.locator('body').inner_text()):
                cjk.append(route)
        assert not cjk
        page.set_viewport_size({'width': 390, 'height': 844})
        page.goto(URL, wait_until='networkidle')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2')
        page.screenshot(path=str(OUT / 'public-chat-mobile.png'), full_page=True)
        assert not errors, errors
        private = ROOT / 'data/private/railway/browser-session.sealed'
        private.write_bytes(base64.b64encode(protect(json.dumps(context.storage_state()).encode())))
        (OUT / '09-browser-summary.json').write_text(json.dumps({'status': 'PASS', 'url': URL, 'chat_font_px': font, 'jobs': jobs, 'page_errors': errors, 'english_routes': 5, 'personal_profile_id': own['id']}, indent=2), encoding='utf-8')
        browser.close()


if __name__ == '__main__':
    main()
