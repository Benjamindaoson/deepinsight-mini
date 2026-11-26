# Mini V2：真实运行与交付验收

验收日期：2026-10-19。实现、脚本、测试、日志和演示文件均在 `D:\deepinsight-mini`；Lite 未参与本轮写入。业务结论：**PARTIAL**。工程链路已能实际演示，完整三地 Q2 市场报告仍缺少可发布的定量证据。

## 真实运行结果

| 能力 | 判定 | 本轮实际证据与限制 |
|---|---|---|
| Source Collection | PASS，限注册来源 | 独立 APScheduler DateTrigger 实际检查 7/7 来源；原件、来源版本和采集时间保存。不是全市场覆盖。 |
| Market Data Coverage | PARTIAL | 101 条观测均为 PENDING_REVIEW，0 条 APPROVED。City 有 Q2 租金/空置候选；West End 租金为 H1 口径；Canary Wharf 独立定量记录缺失。 |
| SQL Analytics | PASS，限已实现契约 | 参数化只读 SQL；同源/地域/定义/频率隔离；环比、同比、四期滚动均值、排名、冲突/覆盖与缺期检查。统计量来自程序；没有以待审核数值发布比较。 |
| Skills Execution | PASS | 8 个真实 Python 领域包、21 个注册工具；原生工具调用使用同一 Registry。文档读取、候选提取、查询、比较、事件、监测与报告均有执行测试。 |
| MCP Adapter | PASS，限本地 stdio | 独立子进程真实 initialize、tools/list、tools/call；共享 Pydantic Schema/dispatcher。未声称外部远程 MCP 服务部署。 |
| Real AI | PASS，限实际运行 | 官方 DeepSeek：5 次请求、12 次工具、2 条保留内容，5 条草稿被拦截。浏览器 ToAPIs/GPT：4 次请求、6 次工具、3 条带来源的解释，1 条草稿被拦截。均不等于人工批准。 |
| Scheduled Monitoring | PASS（受控运行）/ PARTIAL（长期运行） | APScheduler 独立进程真实 DateTrigger；London 08:00/18:00 Cron、DST、互斥和持久 slot 已测试。现有 Windows 任务保留，不启动竞争的第二个常驻 worker。不声称多天无人值守可靠性。 |
| Change Detection | PARTIAL（真实市场变化） | 实际重查结果：0 新版本、0 新事件、0 已审核变化；重复 slot 未重跑。重要变化计算/冲突/撤回/篡改由独立合成回归证明。本轮未出现可核验的重要实际变化，不能声称已收到真实变化预警。 |
| Dashboard Visualization | PASS，限证据范围 | 浏览器真实 CPI 历史 SVG、期间筛选、单期快照、原文弹窗、带范围追问、缺失/错误状态。默认 APPROVED；来源检查模式明确标待审核。三地排名因证据不足而不绘制。 |
| Report Generation | PARTIAL | 真实浏览器分析保存并打开 HTML，显示研究任务、来源、AI 待复核与 INSUFFICIENT_EVIDENCE；没有伪造完整季度图表。保留既有 PDF 能力和先前独立验收文件；最后一轮使用 --skip-pdf，没有再开发或导出 PDF。 |
| Email Delivery | PASS（本机）/ BLOCKED（外部） | 实际 SMTP loopback 接收一次；第二次 DEDUPLICATED。正式外部收件人/通道测试尚未配置授权。原件变化后发送返回 WITHHELD_EVIDENCE_CHANGED。 |
| Business PoC Readiness | PARTIAL | 可演示真实数据→SQL/Skills→AI→Dashboard→HTML→本机通知。不能将这一结果描述为完整三地 Q2 研究、已审投资建议或外部生产服务。 |

## 本轮修复

1. DeepSeek 思考模式不兼容强制 `tool_choice=required`。Auto 模式使用 auto 工具选择，最终仍要求实际工具调用。最后一轮保留可见 JSON 输出预算，明确选择 High 的用户设置不被覆盖；截断输出失败关闭。
2. 工具结果按完整记录压缩为有效 JSON，不再字符串截断 JSON；证据 ID 同时缩减到实际返回记录。
3. 信号、报告卡片/图表、兼容 compare 工具和 AI 数值检查复用 SQL 证据资格。缺期、冲突、混源、撤回和原件损坏不支持比较。
4. 报告发送前检查所有引用依赖，包括未进入最近 30 个来源列表的卡片/图表/信号观测及事件。原件变化阻止通知；最终 AI 内容重新检查原件。
5. 报告历史采用每条可比系列最近 24 个观测，内部每指标最多 10,000 行；工具公开上限仍为 240。信号资格另按具体观测查询，不因显示截断而撤销有效历史信号。
6. 单指标筛选隐藏无关空图；Bank Rate 的离散生效日期使用真实时间轴及阶梯线；缺期不连线。租金新提取仅保留原文每平方英尺单位，不推定年度分母。既有待审记录及审核决定未改写。

Registry 中的 timeout 是工具契约元数据；实际 SQL 有查询进度期限，网络请求有请求超时及有限重试。未声称通用 Python 任务具有进程级强制取消能力。

## 冻结证据

- 官方 DeepSeek 原生链路：`output/evidence/v2-real-agent-visible-final-budget/RECEIPT.json`，run `6a37c4c29c974cb8bae88c0520cf65e7`。
- 浏览器 GPT：`output/evidence/v2-final-browser/RECEIPT.json`，run `e124c96314a74da1abb6aebfabe5fc5b`；最后 HTML report `0ca825934c4a46f1a0d4aa82f6a5a1f5`。捕获脚本只保存已完成结果，没有追加付费请求。
- 最新独立定时任务：`output/evidence/v2-final-live/RECEIPT.json`，run `035e43fdfbe4428cb85615e73e4f64e3`；report `9db82da0727a4b6396b15567ced48a75`；SMTP 原件 `actual-smtp.eml`。
- 审核状态摘要始终为 `7002b0731d197a1be6be8f499371f68744aec834187208d1c4b4aff7a2342985`；线上备份及验收前后逐项校验。
- 图表：`output/screenshots/v2-cpi-chart-final.png`；原文下钻：`v2-evidence-dialog.png`；真实聊天：`v2-real-gpt-chat-brief.png`；最终报告：`v2-final-report.png`。
- 5 页 PPTX：`output/slides/London_Office_Intelligence_Business_Demo_v5.pptx`。包结构/布局/字体/再次导入均通过，5 页逐页视觉检查。真实图表作为产品截图，没有冒充 PowerPoint 原生可编辑图表；未声称 Microsoft PowerPoint 本机运行验收。
- 独立复核发现 4 项边界问题，均已修复，复核确认没有遗留 P1/P2。对应回归包括 241 个历史观测、缺期比较、旧来源依赖和原件篡改。审查意外生成的单个 SVG 已清理。

## 实际命令与结果

均使用项目 `.venv\Scripts\python.exe`，`PYTHONUTF8=1`。不是要求用户自行运行。

```powershell
python -m pytest -q
python -m ruff check app tests tools
python -m compileall -q app deepinsight tools
python -m pip check
node --check app/static/bi-dashboard.js
python -m tools.v2_prepare_acceptance --revision v2-final-live
# MINI_DATA_DIR / MINI_OUTPUT_DIR 指向 output/evidence/v2-final-live 的隔离副本
python -m app.monitoring.scheduler --acceptance-delay 3
python -m tools.v2_finalize_monitor_acceptance --revision v2-final-live --skip-pdf
python -m tools.v2_capture_browser_run
```

完整测试最新结果：94 passed，1 个 Starlette/HTTPX 上游弃用警告，见 `output/v2-final-tests.log`。最终检查状态及文件哈希见 `output/evidence/v2-final-delivery/RECEIPT.json`。PPTX 最终器记录全部通过，但作者 Node 进程在产出后返回 1；原日志保存在 `output/v2-deck-build.log`，文件已独立检查及逐页查看，不将该进程退出码写成 0。

本轮本地验证服务保持运行：`http://127.0.0.1:8767/`，Dashboard `/overview`。原 8766 服务属于已有任务，未被终止。新 HTML 可在 Reports 页面重新打开；服务退出后用已有 `deployment/windows/Start-Local.ps1` 启动。其他会话正在准备的 Railway 变更不属于本验收的部署声明。

## 仍需完成的业务条件

补充可定位的三地同期机构证据，明确租金时间分母、空置/可租定义及供应状态，取得独立审核决定，才可发布完整跨区域数字比较。实际重要变化出现后，仍需观察其触发分析与通知的真实记录；不得以合成回归或旧新闻代替。外部推送需明确收件人、通道配置、发送授权与实际收件验证。
