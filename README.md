# authz-logic-hunt

> 越权与业务逻辑漏洞的**生成式推理模型**：不给你「测什么」的清单，给你「洞必然长在哪」的推导。

[English](README.en.md) · [按场景索引](INDEX.md) · [案例](references/45-cases-own.md) · [速查卡](assets/checklist-40min.md) · [更新日志](CHANGELOG.md)

---

## 为什么又一份越权 skill

市面上的清单式方法论，问题不在内容少，而在**会过期**：每修一批，清单就废一条，而新系统的新写法不在清单里。

这份东西的出发点是三个可复用的判断：

1. **授权是一次关系证明，不是一句声明。** 每次访问都在回答「凭什么是你，动这个对象，做这个动作，在这个上下文」。四维里只要有一维没参与判定，或者值来自客户端，就是洞。
2. **漏洞只有六种缺维**（身份不解析 / 对象不绑 owner / 可见性由客户端定 / 令牌签发早于授权 / 动作不校验角色 / 状态不消费）。见过 18 个真实案例后，新目标上先判「缺哪一维」，比对照 100 条清单快。
3. **通道不同构。** 同一个对象在 list / detail / export / download / print / preview / async 上通常是不同的代码路径，鉴权只在开发者调试过的那条上生效。所以要按「对象 × 通道」打矩阵，而不是按接口打点。

## 里面有什么

```text
authz-logic-hunt/
├─ SKILL.md                 推理模型主文件（判层 → 对象图 → 缺维 → 验伪 → 升链）
├─ INDEX.md                 按「你现在卡在哪」查表
├─ references/
│  ├─ 00-model.md           授权四元组、归属判定点 A1–A7、三步标注法
│  ├─ 05-principles.md      八条成因：机理 / 代码形态 / 为什么开发者会这么写
│  ├─ 10-matrix.md          对象 × 通道矩阵（读 7 通道 / 写 6 通道）
│  ├─ 15-stacks.md          技术栈判定点地图（Spring/Shiro/若依/芋道/强智/正方/低代码）
│  ├─ 20-logic.md           业务不变量模板、七种破坏、认证状态机
│  ├─ 25-flows.md           12 类业务流的承诺与最易漏一步
│  ├─ 30-probes.md          探针目录与判读原则
│  ├─ 35-api-shapes.md      GraphQL / gRPC / WS / 小程序 / BaaS / OAuth / 多租户
│  ├─ 36-tamper-recipes.md  按站点改包 12 配方（对象 id/指针/信封/后缀/JWT/HPP/协议层）
│  ├─ 37-tamper-bypass-reports.md 改包绕过 14 例（客户端签名/SessionKey/头铸 token/HPP）
│  ├─ 40-cases-cn.md        公开案例按机制归类（17 类）+ 机制索引表
│  ├─ 45-cases-own.md       六种缺维 × 18 个脱敏案例（含负对照与放大路径）
│  ├─ 50-dead-ends.md       已死手法清单（别再浪费时间）
│  ├─ 55-false-positives.md 误报库：看起来像洞的 30 种现象
│  ├─ 60-scoring.md         三量表排序、四格验伪、证据口径、定级参考
│  ├─ 65-report-template.md 报告与复现写法（含完整请求包模板）
│  ├─ 70-edu-playbook.md    高校/政企站点进站顺序与同闸边界
│  ├─ 75-exercises.md       10 道推演题 + 答案要点
│  ├─ 80-tooling.md         单变量改包规范、Burp 协议层坑、证据落盘
│  ├─ 85-glossary.md        术语中英对照
│  ├─ 90-related.md         与 OWASP / PortSwigger / 公开报告的关系与增量
│  ├─ 92-intl-methods.md    国际方法地图（BOLA/批量赋值/GraphQL/竞态/OAuth/RLS）
│  ├─ 93-cn-methods.md      国内形态地图（注册即身份/审核开关/分享签名/指针污染）
│  ├─ 94-2026-intl.md       2026 国际新打点（多表示端点/父实体边界/SAML 解析差异）
│  └─ 95-2026-cn.md         2026 国内形态（18 例 + 三套组合拳 + 教育站用法）
├─ assets/
│  ├─ checklist-40min.md    40 分钟进站速查卡
│  ├─ decision-tree.md      判定树（mermaid）
│  └─ invariants-worksheet.md  不变量工作表
├─ scripts/readonly-diff.py 只读对照脚本（GET only，不落正文）
└─ examples/                三个完整推演示例（机制层，无真实目标）
```

## 怎么用

**作为 Agent Skill**（Claude Code / 兼容 Agent Skills 的实现）：

```bash
git clone https://github.com/15893381387/authz-logic-hunt.git ~/.claude/skills/authz-logic-hunt
```

克隆下来即可用，无依赖、无构建、无网络请求。Claude Code 会自动发现 `~/.claude/skills/*/SKILL.md`；其他 Agent（Codex、Cursor、自建框架）把仓库路径或 `SKILL.md` 直接给它，或复制到项目的 `.agents/skills/authz-logic-hunt/`。

**验证安装**：`ls ~/.claude/skills/authz-logic-hunt/SKILL.md` 存在，且对话里说「用 authz-logic-hunt 看这个站」能被加载即可。

**下载 ZIP 的**：解压后把文件夹改名为 `authz-logic-hunt`，让目录名与 frontmatter 的 `name` 一致，再放进 `~/.claude/skills/`。

**只想读不想装**：任何 Markdown 阅读器打开 `SKILL.md` 就能用；`INDEX.md` 是「你现在卡在哪」的入口。

**作为人工方法论**：读 `SKILL.md`，按 §11 的 40 分钟 SOP 走一遍；卡住时再翻对应 reference（渐进披露，不用一次读完）。

**三句话版本**：

1. 先判层：所有业务口是不是同一句错误、同一长度、同一 code？是 → 拦截在网关，换 URL 变形没用。
2. 再定维：给每个接口标一个 A-point（A1–A7），标不出来说明还没看懂接口。
3. 后打通道：拿到一个真实对象 id，先复制进附件/导出/打印/预览，再考虑写。

## 三个示例

- [`examples/01-shadow-pointer.md`](examples/01-shadow-pointer.md)：校验失败但状态已写入 → 后续页面渲染他人数据
- [`examples/02-payment-bypass.md`](examples/02-payment-bypass.md)：提交接口只看对象 id，不看支付状态
- [`examples/03-visibility-filter.md`](examples/03-visibility-filter.md)：删掉一个过滤参数，结果集从 12 变 488

## 数据与来源

- 机制归纳来自作者在授权 SRC / 教育行业项目中的实测记录（已全部脱敏）与公开披露报告；
- 分类框架参考 OWASP API Security Top 10（API1 BOLA / API5 BFLA）、PortSwigger 的 access control 与 business logic 议题；
- 「对象 × 通道」与「影子写入」两个概念在公开材料里较少系统化，是本仓库的主要增量；
- 相关学术工作：BACFuzz（arXiv:2507.15984）对 BAC 的自动化检测做了系统性统计，可作为影响面的外部参考。

## 边界

- 仅用于**你有明确授权**的资产；未授权目标不要用；
- 不对生产批量写、不锁号爆破、不碰供应链厂商与内网；
- 读到真实数据时遵循证据最小化：≤5 组、只记结构、不落正文。

## 许可

[CC BY-NC 4.0](LICENSE)：可自由用于学习与非商业研究，署名即可；商用需另行授权。

## 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。欢迎提交**脱敏后的机制案例**：只写「少判了哪个维 + 怎么验 + 怎么放大」，不写真实厂商与未修复细节。
