# Local browser dependencies

These exact local files are served by the application; page rendering does not require a runtime CDN request.

| File | Version | Original distribution | SHA-256 |
|---|---|---|---|
| echarts.min.js | Apache ECharts 6.0.0 | https://cdn.jsdelivr.net/npm/echarts@6.0.0/dist/echarts.min.js | baa8dfe7e1d9336b98e8986ba7e20ea15e7cdbea1ef42a59d59478632fa45a1d |
| htmx.min.js | HTMX 2.0.8 | https://cdn.jsdelivr.net/npm/htmx.org@2.0.8/dist/htmx.min.js | 22283ef68cb7545914f0a88a1bdedc7256a703d1d580c1d255217d0a50d31313 |

ECharts license is retained as ECHARTS-LICENSE.txt. HTMX Zero-Clause BSD text is retained as HTMX-LICENSE.txt, from https://raw.githubusercontent.com/bigskysoftware/htmx/v2.0.8/LICENSE . Download sizes and hashes are also captured in output/v2-vendor-receipt.json. An attempted npm vendor bootstrap failed before the direct version-pinned downloads; it is not a successful installation claim.
