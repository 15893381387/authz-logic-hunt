# 索引：按「你现在卡在哪」找

> 不知道从哪读，就从这张表开始。左列是你此刻的问题，右列是去处。

| 你现在的状态 | 去哪 |
|---|---|
| 刚拿到一个站，不知从哪下手 | `SKILL.md` §11 40 分钟 SOP；`assets/checklist-40min.md` |
| 分不清是网关挡的还是业务没校验 | `SKILL.md` §6 判层；`assets/decision-tree.md` |
| 接口有鉴权，但感觉对象没绑 | `references/00-model.md` A1–A7 |
| 想把一个对象打穿所有通道 | `references/10-matrix.md` |
| 不知道这个系统会有什么逻辑洞 | `references/25-flows.md`（按业务流查） |
| 目标是若依/强智/金智/正方/Shiro/Spring | `references/15-stacks.md` |
| 目标是 GraphQL / gRPC / WebSocket / 小程序 | `references/35-api-shapes.md` |
| 拿不准是不是误报 | `references/55-false-positives.md`；`SKILL.md` §7.2 四格 |
| 想出洞但写不出报告 | `references/65-report-template.md` |
| 想按产品线横扫，不在单站磨 | `references/14-product-lines.md` / `16-cn-products.md` |
| 想练手/带人 | `references/75-exercises.md` |
| 名词看不懂 | `references/85-glossary.md` |
| 想写只读对照脚本 | `scripts/readonly-diff.py` |
| 想知道这套和 OWASP 有什么区别 | `references/90-related.md` |
| 不知道从哪下手 / 进度慢 | `SKILL.md` §0.8 30 分钟漏斗；`references/12-funnel.md` |
| 拿不到身份、全是登录墙 | `references/13-footholds.md`（自助身份入口清单） |
| 想按产品线横扫，不在单站磨 | `references/14-product-lines.md`；`references/16-cn-products.md` |
| 不知道该换哪个 id 打 | `references/86-id-harvest.md` |
| 想补齐国际最新手法（GraphQL/竞态/OAuth/RLS…） | `references/92-intl-methods.md` |
| 想补齐国内形态（注册即身份/审核开关/分享签名…） | `references/93-cn-methods.md` |
| 想知道「为什么这个包改了能过」：找客户端信任物 | `references/37-tamper-bypass-reports.md`；`SKILL.md` §5.6 |
| 想在 Burp 里按站点改包绕过（不是喷 payload） | `references/36-tamper-recipes.md`；`SKILL.md` §5.5 |
| 想看 2026 最新的越权/逻辑案例与新增维度 | `references/94-2026-intl.md`、`95-2026-cn.md`；`SKILL.md` §9.5 D7–D12 |
| 遇到「主接口有鉴权、换个端点就出数据」 | `references/94-2026-intl.md` §1（多表示端点）与 §2 判据 1 |
| 遇到子资源不继承父租户/渠道 | `references/95-2026-cn.md` §1（跨渠道子实体）与 `SKILL.md` §9.5 D8 |

## 三条主线（建议按顺序）

1. **判层**（5 分钟）：同一句错误覆盖 5 个模块 → 停，别做 URL 变形。
2. **定维**（15 分钟）：每个接口标 A1–A7；标不出 = 没看懂接口。
3. **打通道**（20 分钟）：真实 id 复制进附件/导出/打印/预览/异步，再考虑写。

## 文件清单

```text
SKILL.md                    主模型（读完这一份即可开工）
INDEX.md                    本文件
README.md / README.en.md    项目说明
references/00-model.md      四元组与 A1–A7
references/05-principles.md 八条成因（为什么洞长这样）
references/10-matrix.md     对象 × 通道矩阵
references/15-stacks.md     技术栈判定点地图
references/20-logic.md      不变量与七种破坏
references/25-flows.md      业务流模板：注册/支付/审批/预约/导出
references/30-probes.md     探针目录
references/35-api-shapes.md GraphQL / gRPC / WS / 小程序 / BaaS
references/40-cases-cn.md   公开案例按机制归类
references/45-cases-own.md  六缺维 × 12 例（脱敏）
references/50-dead-ends.md  已死手法
references/55-false-positives.md 误报库
references/60-scoring.md    排序与定级
references/65-report-template.md 报告与复现写法
references/70-edu-playbook.md 进站顺序与同闸
references/75-exercises.md  推演练习
references/80-tooling.md    改包规范与证据
references/85-glossary.md   术语表
references/90-related.md    与公开方法论的关系
assets/checklist-40min.md   速查卡
assets/decision-tree.md     判定树（mermaid）
assets/invariants-worksheet.md 不变量工作表
scripts/readonly-diff.py    只读对照脚本
examples/                   三个完整推演
```
