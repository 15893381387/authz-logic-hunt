# 与公开方法论的关系

> 这份 skill 站在公开材料上，但**增量在「判定点 + 通道矩阵 + 缺维收敛」**。下面写清楚借了什么、没借什么，方便你判断它是否值得读。

## 借用的框架

| 来源 | 借了什么 | 本仓库如何用 |
|---|---|---|
| [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) | API1 BOLA、API5 BFLA、API3 BOPLA 的分类 | 作为「对象级 / 功能级 / 属性级」三分的术语基线，对应本文 A2/A3/A7 与字段过量返回 |
| [PortSwigger: Access control](https://portswigger.net/web-security/access-control) | 水平/垂直/上下文相关越权的划分；IDOR 的实验设计 | 「四格验伪」与「对象 × 通道」的操作化雏形 |
| [PortSwigger: Business logic](https://portswigger.net/web-security/logic-flaws) | 把业务承诺写成不变量、找最小破坏序列 | references/20-logic.md 的七种破坏 |
| [HackerOne 公开报告](https://hackerone.com/hacktivity) | 真实缺陷的形态（状态机、邀请、支付、GraphQL） | references/40-cases-cn.md 的机制归类 |
| [BACFuzz, arXiv:2507.15984](https://arxiv.org/abs/2507.15984) | 自动化 BAC 检测的实测统计与分类 | 影响面与「为什么这类洞普遍存在」的外部佐证 |
| [Agent Skills 规范](https://docs.claude.com/en/docs/claude-code/skills) | SKILL.md + references 的渐进披露结构 | 本仓库的目录组织与加载方式 |

## 没有借的（也因此不写）

- **端点清单**：任何「100 个越权接口」的列表都会随版本失效，且诱导人按图索骥、漏掉真正的判定点；
- **Payload 库**：注入/XSS 的字典与本文目标无关；越权靠对象与身份，不靠字符；
- **平台规则复述**：各 SRC 的收录口径不同，本文只给通用定级框架，具体以目标平台为准；
- **未修复漏洞细节**：公开仓库不适合承载仍在生效的 0day。

## 相对公开材料的三个增量

1. **归属判定点 A1–A7**：把「这个接口怎么判断对象属于我」拆成七种可观测的来源，每一种对应固定破法与命中信号；标不出 A-point 就不发包。
2. **对象 × 通道矩阵**：同一个对象在 7 条读通道、6 条写通道上通常是不同代码路径；按矩阵打，而不是按接口打。
3. **影子写入协议**：校验失败但状态已写入的三步验证法（送他人 id → 读后续页 → 换回自己 id 复位），以及读写不同构的警告。

## 读法建议

- 已有基础：直接读 `SKILL.md` §0.5 与 §1、§2，再看两个 example；
- 想系统补：按 `references/05-principles.md` 的八条成因过一遍，每条都问「我在目标上见过哪一种」；
- 做自动化：`references/30-probes.md` 与 `80-tooling.md` 的对照设计可直接转成只读脚本。
