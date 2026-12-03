# 术语表

| 术语 | 英文 | 含义 | 本文对应 |
|---|---|---|---|
| 越权 | Broken Access Control | 主体访问了未被授权的对象或功能 | 全篇 |
| 对象级越权 | BOLA / IDOR | 换对象 id 访问他人资源 | A2、A3 |
| 功能级越权 | BFLA | 低权角色调用高权功能 | A5、§2.2 兄弟接口 |
| 属性级越权 | BOPLA / 过量字段 | 响应或请求里多出/少判的字段 | A7、批量赋值 |
| 归属判定点 | ownership check point | 服务端判断「该对象属于当前主体」的那行代码 | A1–A7 |
| 控制缺口 | control gap | 某个动作在某条路径上完全没有校验 | §0.5 |
| 缺维 | missing dimension | 四元组（主体/对象/动作/上下文）中未被绑定的那一维 | 六缺维 |
| 对象图 | object graph | 业务对象之间的父子/引用关系 | §2 |
| 通道 | channel | 同一对象的读/写入口（详情、列表、导出、附件…） | §2 矩阵 |
| 影子写入 | shadow write | 校验失败但状态已写入（指针/草稿/计数） | §3 协议 |
| 读写不同构 | asymmetric read/write auth | 读与写走不同查询或不同鉴权 | §3.3 |
| 判层 | layer triage | 判断拦截发生在网关/框架/控制器/服务/数据层 | §6 |
| 同闸 | same-gate | 全站业务口返回同一鉴权失败响应 | §6.2 |
| 不变量 | invariant | 业务承诺必须始终成立的条件 | §4、25-flows |
| 状态机 | state machine | 对象状态的合法迁移集合 | 20-logic §6 |
| 竞态 | race condition | 检查与使用之间存在时间窗 | 25-flows §7 |
| 批量赋值 | mass assignment | 请求体字段直接映射到内部对象 | A7 |
| 多租户 | multi-tenancy | 一套系统服务多个组织，数据需隔离 | A5、35-shapes §7 |
| 行级安全 | RLS | 数据库层按行过滤的策略 | 35-shapes §5 |
| 签名式鉴权 | signed access | 用签名而非登录态授权（分享链接） | 15-stacks §8 |
| 影子 API | shadow API | 未文档化但仍可达的旧版本接口 | §2.2 |
| 四格验伪 | four-cell test | 自己/他人 × 读/写 四组对照 | §7.2 |
| 升链 | escalate | 从读升级到写/删/导出/审批 | §8 |
| 量级 | blast radius | 受影响对象数量与数据敏感度 | §7.1 |
