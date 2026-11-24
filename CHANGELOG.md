# CHANGELOG

按阶段标签记录（DESIGN_v3 §8）。日期为提交日。

## v0.6.0-p5 — 2026-11-24

- 失败指纹（§7.1）：规则归因 boundary/complexity/api_misuse/format/wrong_answer，教练回写 pattern_miss 等；同题同 tag 同日判重。
- 迁移排题：近 7 天失败集中专题自动插一道同组未完成题到今日 extra 槽；同专题连续 2 次全过 +15 XP。
- Agent 教练三层后端：dsh 子进程（命令模板可配）→ HTTP OpenAI 兼容（默认 DeepSeek）→ 本地规则版；auto 自动降级。
- key 安全：只写 `data/secrets.json`（gitignore），接口只回末 4 位掩码；隐私同意门槛；每日调用上限超出降级本地。
- 教练能力：代码点评（先现跑用例）、考试/面试复盘报告、面试 3 追问与语义评分、训练调整建议白名单确认后应用；同代码 hash 缓存。
- 复盘报告页：7 天柱状图、失败指纹分布、复盘档案；工作台右栏「教练点评」tab；设置页教练区。
- 补齐 P3 在线兜底（§3.3）：考试可选全题库在线随机抽题，同一套入池闸门，缓存 `data/online_cache.json`。
- markdown 渲染支持有序列表。
- 验收：verify_fingerprint 19 项、verify_coach 36 项、coach_selftest、API 冒烟 15 项、headless UI 探针 20 项、在线考试全链路实测。

## v0.5.0-p4 — 2026-11-17

- 手撕面试三段式：限时口述思路 → 锁定核心代码模式手撕（无提示/参考/重置、不可暂停）→ 追问作答。
- 记录首跑时间/运行次数；印象分 = 口述 30% + 一次成型 40% + 追问 30%。
- 验收：verify_interview 14 项（含 DOM 锁定断言）。

## v0.4.0-p3 — 2026-11-17

- 精选题库构建：top-100-liked ∪ top-interview-150 + 热度补齐，Medium/Hard，入池五闸门，332 题。
- 模拟考试全流程：抽题排除近 10 场、不下发期望、运行只回计数与失败编号、草稿保存、超时自动交卷、late 标记、得分与 XP/徽章。
- 考试/面试判题走 run_detached：不落盘、不写 code_runs。
- 验收：verify_exam 26 项。

## v0.3.0-p2 — 2026-11-17

- 专题练习视图（分组/官方标签双视图）、extra 加练槽（25 分钟、replan 不删）、自由练习全过 +10 XP。
- 验收：verify_topics 13 项。

## v0.2.0-p1 — 2026-11-17

- 激励系统：XP 规则、等级曲线、连击、12 枚徽章、hero 激励条、五 tab 导航。
- 验收：verify_motivation 23 项。

## v0.1.0-p0 — 2026-11-16/17

- problem_source 统一题源（core/pool）、io_map 白名单推断（未命中即淘汰）、判题入口拆分（run/run_detached/compile_check）。
- 本地服务 CSRF 防护（Host/Origin 校验）；评审修复 P2–P4 关键问题。
- 验收：verify_judge 88/223/0、verify_p0 26 项。

## v0.0.0 — 2026-11-16

- 导入 Hot100 训练器基线：88 题双模式判题、全屏写代码工作台、无感知预编译、计划/计时/复习、桌面提醒、快捷方式。