# 示例 1｜影子写入：校验失败，但状态已经变了

> 目标类型：多步表单 / 报名 / 审批 / 向导类系统（单入口 `?action=` 路由或 MVC 多步页）。
> 演示用占位符，不要据此去找真实站点。

## 现象

「查看/切换当前对象」的接口对他人对象返回**错误**，但服务端已经把「当前对象」写进会话；后续页面直接渲染他人的数据。

## 复现骨架

```http
# 1) 基线：用自己的对象打开详情，确认正常
POST /app?action=view HTTP/1.1
Content-Type: application/x-www-form-urlencoded
Cookie: SESSION=<attacker-session>

objId=1001
```

```http
# 2) 换他人 objId：响应是错误页，但注意 Set-Cookie 已换发新会话
POST /app?action=view HTTP/1.1
Content-Type: application/x-www-form-urlencoded
Cookie: SESSION=<attacker-session>

objId=2002
→ 200  "未找到记录"   (2.4 KB 错误页)   Set-Cookie: SESSION=<new>
```

```http
# 3) 关键一步：不带任何对象参数，读后续页
GET /app?action=attachment&t=d&nm=1 HTTP/1.1
Cookie: SESSION=<new>

→ 200  Content-Type: application/pdf  Content-Length: 478000
      filename="passport.pdf"      ← 是 2002 的证件
```

## 负对照（决定成立与否）

| 请求 | 期望 | 说明 |
|---|---|---|
| 新会话直接请求附件 | 提示未上传 / 拒绝 | 证明不是公开文件 |
| 换回自己 objId 再读附件 | 返回自己的 | 证明指针确实随请求变化 |
| 用第三个零业务记录的账号重放 2+3 | 同样拿到他人文件 | 证明无需任何前置业务 |

## 为什么算洞

- 校验与渲染读了**两份不同的状态**：校验用请求参数，渲染用会话里的副本；
- 校验失败没有回滚副作用（这是根因，也是修复点）；
- 附件通道只按「当前对象 + 序号」取文件，连对象 id 都不需要。

## 放大

1. objId 是「日期 + 4 位序号」→ 按天枚举，单日增量即规模；
2. 序号 `nm=1..4` 覆盖该类全部材料（证件、学历、头像、签名）；
3. 试导出/打印通道：若同样只认指针，一次给全量。

## 定级思路

- 单份他人证件原件（可用于身份冒用）→ 中危起步；
- 可枚举 + 批量下载 → 高危；
- 若写通道（改/删）也同构 → 直接高危。

## 修复

1. 在校验通过之前不写入任何会话状态；校验失败要显式回滚；
2. 附件/导出接口必须显式接收对象 id 并重新做归属校验，禁止依赖会话指针；
3. 对象 id 不作为授权凭证（改用服务端 capability 或双重绑定）。
