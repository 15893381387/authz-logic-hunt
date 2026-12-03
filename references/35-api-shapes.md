# 非 REST 形态：GraphQL / gRPC / WebSocket / 小程序 / BaaS

> REST 的套路（换 id）在这些形态上要换一层皮。核心不变：**归属判定有没有做、做在哪一层**。

## 1. GraphQL

**为什么高发**：一个端点承载全部查询，鉴权通常只写在 HTTP 层（有无 token），字段级/对象级校验靠 resolver 自觉。

| 面 | 打法 | 判读 |
|---|---|---|
| 全局 ID | 拿到自己的 id（常为 base64 的 Type:1）改成他人 id | 返回他人数据 = BOLA |
| 嵌套对象 | 查自己的订单，展开 user/owner/attachments 子字段 | 子对象未校验 = 关系越权 |
| mutation | 改 updateXxx/deleteXxx 的 id | 200 且对象被改 |
| 批量/别名 | 一个请求里用别名并发查多个 id | 绕过单请求限流 |
| 字段级 | 在合法查询里加 isAdmin/role/internalNote | 返回不该给的字段 = BOPLA |
| introspection | __schema 是否开放 | 开放只是低危，但是路径全集 |

**参数名逼出法**：故意不传 id，看报错里出现的参数名与类型；用 __type(name:"Xxx") 查字段。

**注意**：GraphQL 常把错误放进 200 的 errors 数组里——状态码永远是 200，必须看 body。

## 2. gRPC / protobuf

- 浏览器端多用 grpc-web，路径形如 /pkg.Service/Method，body 是二进制。
- 判定点同 REST，但**看不到字段名**：先用 protoc --decode_raw 还原，或用前端 .proto/.js 里的 descriptor。
- 常见缺口：网关只校验 method 白名单，service 内部不校验 userId；metadata 里的 user-id 可被客户端覆盖。

## 3. WebSocket

| 面 | 打法 |
|---|---|
| 订阅越权 | 连接后订阅他人 channel/topic（如 user.12345），看是否收到推送 |
| 握手鉴权 | token 只在 URL 参数里，是否能换成他人 token/无 token |
| 消息伪造 | 客户端发 {"type":"join","roomId":X} 加入未授权房间 |
| 历史拉取 | 部分实现有 fetchHistory 消息类型，可拉他人消息 |

**判读**：WS 没有状态码，看是否收到非预期 payload；用两个账号对拉最直观。

## 4. 小程序 / 公众号

- 登录换 openid：wx.login 的 code 换 session 时，服务端是否把 code 与设备/账号绑定？
- 常见缺口：**openid 由客户端传**（A1 身份不解析）；unionid 未校验；手机号解密后未与当前会话绑定。
- 云开发/云函数：直接调云函数名 + 参数，函数内常无用户校验（默认信任调用方）。
- 分享/扫码进入的页面常带 scene 参数，服务端据此定位用户 → 可枚举。

## 5. BaaS / 后端即服务（Firebase、Supabase、LeanCloud、各类云数据库）

- 判定点不在代码，在**规则**（Security Rules / RLS 策略）。
- 快速判定：用匿名 key 直接读 collection/table，返回数据即规则缺失。
- 常见缺口：规则写成 auth != null（只判登录不判归属）；list 允许但 get 不允许（或反之）；storage 桶规则与数据库不一致。
- 打法：先读一条自己的记录确认字段结构，再用他人 id 读；再试写入（update 他人记录）。

## 6. OAuth / OIDC / SSO

| 面 | 打法 |
|---|---|
| redirect_uri | 是否严格白名单（子路径/子域/参数拼接） |
| state | 是否校验；不校验可 CSRF 绑定 |
| code 复用 | 同 code 二次换 token |
| 账号绑定 | 用自己第三方账号绑定他人本地账号（缺二次确认） |
| 签名 | 是否硬编码密钥 / 是否校验签名（伪 JWT、伪 SAML） |

> 这一类常在「绑定/解绑」环节出洞：绑定时以「当前登录用户」为准，还是以「请求里的 localUserId」为准。

## 7. 多租户

- 租户标识通常来自 header（tenant-id）、子域、或 token 内的 claim。
- 缺口：header 可改且服务端信任（A5）；token 内 tenant 与请求 header 不一致时以谁为准；跨租户字典/组织树可读。
- 打法：注册两个租户的账号，A 的 token + B 的 tenant-id 请求同一接口，看返回谁的数据。
