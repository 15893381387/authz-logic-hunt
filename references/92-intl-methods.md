# 90 国际最新方法地图（2023–2026）

> 来源：OWASP API Security Top 10 (2023)、OWASP WSTG、PortSwigger Web Security Academy（Access control / Business logic / Race conditions / GraphQL / OAuth / JWT）、
> HackerOne 公开报告、Intigriti/Bugcrowd 公开 writeup、James Kettle 的 race condition 与 state machine 研究、HackTricks。
> 每一条只写：**机理 / 最小测法 / 判据 / 误报**。不抄 payload 库，抄的是「为什么成立」。

## 90.1 权限模型类

### A1 BOLA（对象级越权，API1:2023）

- 机理：接口用请求里的对象 id 直接查库，鉴权只判「登录」。
- 测法：A 的身份取 B 的对象 id，打 detail/update/delete/share 四条通道；再补「不存在 id」负对照。
- 判据：他人对象返回 200 且含他人数据，或写操作成功；不存在 id 返回明确错误。
- 误报：对象本就公开（公示、商品、文章）；返回的是聚合统计而非对象数据。

### A2 BOPLA（属性级越权，API3:2023）

- 机理：对象级鉴权有，但字段级没有——返回体里多带 role、salary、idCard、internalNote。
- 测法：对比「页面展示字段」与「JSON 全字段」；对比「自己视角」与「他人视角」响应字段集合。
- 判据：出现页面未展示的敏感字段，且该字段对他人的对象也返回。
- 误报：字段是 null、脱敏（138****8000）、或本来就在页面上展示。

### A3 Mass assignment / 批量赋值

- 机理：框架把请求体整体绑到实体（Spring ModelAttribute、Rails 少 strong params、Laravel 缺 fillable、Django serializer fields 全开、ASP.NET FromBody 直接入实体）。
- 测法：在合法请求体里加一个不该由客户端控制的字段：role、isAdmin、status、auditStatus、ownerId、companyId、balance、price；一次只加一个。
- 判据：响应里该字段被接受（回显或后续生效）。
- 误报：字段被忽略（响应值不变）、或只写进前端缓存。

### A4 PATCH 合并语义与重复键

- 机理：JSON Merge Patch 里 null 表示删除字段，缺省表示不改；有些实现把 null 当「清空」从而绕过必填校验。重复键在不同解析器/网关里取值不同。
- 测法：对 PATCH 接口分别发「字段缺失」「字段为 null」「字段为空串」；对同一 key 发两次不同值，观察网关与后端谁生效。
- 判据：三种语义产生不同结果，且其中一种绕过校验或改了不该改的字段。
- 误报：三种都 400。

### A5 方法/内容类型/路径归一化绕过

- 机理：鉴权写在某个路由规则或某个 Content-Type 分支上；GET 被拦、PUT 没拦；JSON 走 A 过滤器、form 走 B 过滤器；网关按字面路径匹配，后端做归一化（..、%2e、分号、双斜杠、尾点、大小写、Unicode）。
- 测法：同一业务路径换方法（GET/POST/PUT/PATCH/DELETE/HEAD/OPTIONS）、换 Content-Type（json/form/multipart/text）、换路径写法（尾斜杠、/./、//、;.js、%61、尾 %20）。
- 判据：其中一种返回了另一种被拦截的数据。
- 误报：状态码变了但 body 仍是统一错误页；405/404 差异只是路由不存在。

### A6 GraphQL

- 机理：单一端点，鉴权常在 resolver 或网关；node(id:) 全局 id 可跨类型取对象；嵌套字段、别名批量、内省、持久化查询各有缺口。
- 测法：内省取 schema，找 node/byId/update*；用别名在一个请求里批量取多个 id（同时绕限流）；对同一对象用不同字段组合（me{email} vs user(id){email}）；试 __typename 与接口实现类型。
- 判据：拿到他人对象字段，或用别名批量拿到多对象。
- 误报：schema 关闭内省但字段仍可按文档猜；只返回 null。

### A7 gRPC-Web 与 WebSocket

- 机理：鉴权只在握手（WS upgrade）或只在 HTTP 层；WS 订阅无频道级校验；gRPC metadata 里的身份不参与对象校验。
- 测法：WS 握手后发订阅消息，频道/房间 id 换成他人的；gRPC-Web 直接构造 method 与 message。
- 判据：收到他人频道消息或他人对象数据。
- 误报：连接建立但服务端立即断开或返回错误帧。

### A8 BaaS / RLS（Firebase、Supabase、Appwrite、Hasura）

- 机理：前端直连数据库，权限靠规则/RLS；常见「登录即可读写」或某张表忘了开 RLS。
- 测法：从前端配置取 projectUrl/anonKey；对每张表试 select、insert、update、delete；看是否只校验 auth != null。
- 判据：匿名或普通用户能读他人行、能改他人行。
- 误报：规则里确有 owner = auth.uid() 但字段名不同（读自己成功不代表越权）。

### A9 多租户隔离

- 机理：租户来自 header/subdomain/JWT claim，服务端不校验「该对象属于该租户」。
- 测法：改 tenant-id/X-Tenant/子域；用 A 租户身份取 B 租户对象 id；注册时改单位/学校字段。
- 判据：跨租户返回数据或写入成功。
- 误报：租户 id 只是展示用；返回的是公共字典。

### A10 JWT 与令牌

- 机理：alg:none、HMAC/RSA 混淆、kid 路径穿越、jku/x5u/jwk 注入、弱密钥、aud/iss 不校验、claim 语义混用（sub vs uid vs user_id）。
- 测法：先解 payload 看 claim 结构；改 sub/uid/role；试 alg 变体与 kid 注入；对弱密钥做小字典（仅自有账号）。
- 判据：用伪造令牌访问到他人数据/高权限接口。
- 误报：服务端只把 JWT 当「会话索引」，claims 不参与授权（改了没用）。

### A11 OAuth / OIDC

- 机理：redirect_uri 校验用前缀/包含、response_mode 混用、code 可重用、PKCE 可降级、邮箱未验证就绑定、账号合并逻辑信任客户端。
- 测法：改 redirect_uri 的路径/子域/参数（@、%2f、?、#）；同一 code 用两次；用未验证邮箱注册后走「绑定已有账号」。
- 判据：令牌被发到攻击者域，或绑定后接管他人账号。
- 误报：只回显错误页，未发令牌。

### A12 SAML / CAS / SSO

- 机理：XML 签名包裹（XSW）、注释截断、断言重放、service 参数不校验、ticket 可重复使用。
- 测法：改 RelayState/service 到自己的域；同一 ticket 用两次；对 SAML 响应做签名位置变换（需工具）。
- 判据：拿到他人会话或跳到任意站点后仍带票据。
- 误报：票据一次性、service 白名单严格（多数现代实现）。

### A13 缓存与静态化泄露

- 机理：cache key 不含身份/Cookie，或路径混淆让 ..%2f 命中他人页面缓存（web cache deception）。
- 测法：登录后访问个人页并加静态后缀（.css、.js、%00），再匿名请求同一 URL。
- 判据：匿名响应里出现他人页面内容。
- 误报：CDN 直接 bypass，未缓存。

## 90.2 业务逻辑类

### B1 竞态（race condition，2023 后的主流打法）

- 机理：校验与写入之间有时间窗；并发请求都通过了「余额够/券未用/未领过」的检查。
- 测法：单包攻击（single-packet attack / last-byte sync，HTTP/2 多路复用把 20+ 请求同时到达）；对同一资源并发领券、提现、下单、改密、验码。
- 判据：并发后出现「超发/多领/余额为负/同一码成功多次」。
- 误报：串行也成功（那是逻辑缺失，不是竞态）；并发只是 429。

### B2 状态机跳步

- 机理：只实现了页面顺序，没实现服务端状态约束（step、status 由客户端传）。
- 测法：跳过中间步骤直接调最后一步（提交/支付/审批/发货）；重放已完成步骤；把 status 改成终态再调。
- 判据：服务端接受非法状态转移并产生业务后果。
- 误报：返回成功但实际未落库（要回读详情确认）。

### B3 支付与金额

- 机理：金额/币种/数量由客户端传；回调不验签；订单状态可改；退款金额不校验上限；优惠券可叠加。
- 测法：改 amount/price/currency/quantity 为 0、负数、小数；重放支付回调；把 status 改 paid；退款额大于支付额。
- 判据：订单变为已支付/已发货/退款成功，且金额与应收不符。
- 误报：只改了前端显示；服务端按商品表重算。

### B4 验证码/一次性令牌

- 机理：不消费、可跨会话、只校验长度、明文回显、与手机号不绑定。
- 测法：同码二次提交、换会话提交、换手机号提交、错 100 次再试对。
- 判据：同码多次成功，或码可跨账号使用。
- 误报：只在同一会话内复用（部分实现允许，风险低）。

### B5 邀请/推荐/角色继承

- 机理：邀请码可自造、可覆盖归属、被邀请人继承邀请者角色、团队管理员可越权改成员。
- 测法：注册时改 inviteCode/orgId/role；接受邀请后看自己权限；用团队管理员改他人角色。
- 判据：归属被改或权限被提升。
- 误报：邀请码一次性且绑定邮箱。

### B6 导出/异步/批处理

- 机理：导出任务只校验「发起了任务」，任务详情/下载按 jobId 取；批量接口只校验第一条记录的归属。
- 测法：换 jobId 下载他人导出；批量接口里混入他人 id；导入文件覆盖他人数据。
- 判据：拿到他人导出文件，或批量写入影响他人对象。
- 误报：任务绑定会话，换 jobId 返回 404。

### B7 文件与签名 URL

- 机理：附件按 fileId 取、预览/缩略图通道漏鉴权、OSS 预签名 URL 范围过大、key 可路径穿越。
- 测法：换 fileId 打 view/download/preview/thumbnail 四条；改 key 里的路径；看预签名 URL 的过期与对象范围。
- 判据：下载到他人文件。
- 误报：fileId 是随机 UUID 且无法获得（此时记录「缺 id」而不是「无鉴权」）。

### B8 账号接管链

- 机理：改邮箱/手机号不验证、找回密码只看用户名、第三方绑定不验证、会话不失效。
- 测法：改绑接口传他人邮箱；找回密码走完整链路看是否要旧密码/OTP；改密后旧会话是否仍有效。
- 判据：能登录他人账号或让受害者无法登录。
- 误报：只发验证邮件未实际改绑。

## 90.3 2025–2026 的新面（少但值钱）

- Agent / MCP 工具越权：LLM 调工具时参数由模型生成，服务端常信任 agent 的「用户上下文」；测「让 agent 用他人 id 调工具」「工具描述注入」。
- API 网关与服务网格：网关 401 但内部服务端口/别名 host 可达；X-Forwarded-*、X-Original-URL 绕过路径规则。
- Passkey/WebAuthn 降级：注册流程允许跳过 attestation，或找回流程绕过 passkey。
- Serverless/边缘函数：函数 URL 无鉴权、环境变量泄露、事件源伪造。
- 低代码平台：表单/流程/分享签名由平台统一实现，一处缺陷影响所有应用（本项目某综合大学 AFC 分享签名即此类）。
