# 进站清单（30 分钟漏斗版）

> 每进一个站复制一份，按阶段打勾。任何阶段「不通过」就按右列退出，不要往下走。

## T0 指纹（3 分钟）

- [ ] Server / Set-Cookie / 跳转链（nginx、IIS、openresty、WAF）
- [ ] title + 静态路径（/prod-api/、/api1/、/admin-api/、/jeecg-boot/、/afc/api/、/authserver/）
- [ ] /robots.txt、/static/config.js、/config.js、_app.config.js（baseURL、公钥、AppSecret）
- [ ] 产品名与版本（bundle 版权、登录页页脚、错误文案）
- [ ] 记录：属于哪条产品线？同产品还有哪些实例？（转 references/14、16）

## T1 身份（5 分钟）—— 不过就退出

- [ ] 自助注册：有？要验证码/短信/邮箱/审核？
- [ ] 企业/供应商入驻、考生报名、求职投递、访客预约、校友登记、试用开通：有？
- [ ] 注册后能否立刻调业务接口（auditStatus=0 是否放行）？
- [ ] 无入口 → 写 AUTH_BLOCKED（哪类入口不存在、哪个接口统一回码），15 分钟内换台

## T2 接口面（7 分钟）

- [ ] 只找请求封装：axios / baseURL / interceptor / AesKey / RSA / token / clientId
- [ ] 记录：baseURL、鉴权头、加密方案、统一错误码
- [ ] 抽 20–40 条业务接口（不做全量 chunk 下载）
- [ ] 空 body 扫一遍，标出「参数校验错误」的匿名接口

## T3 对象 id（5 分钟）

- [ ] 公开列表/搜索/详情/分享/二维码/导出里采真实 id
- [ ] 判可枚举性：3 个相邻 id 是否都命中
- [ ] 记录总量与日增（只记数字，不下载正文）

## T4 写越权（10 分钟）

- [ ] 自己的对象 + 修改 → 成功（接口可用）
- [ ] 他人的对象 + 修改 → 成功（越权成立）
- [ ] 不存在的 id + 修改 → 失败（排除恒真）
- [ ] 依次试：update / status / approve / transfer / delete / import

## T4b 读越权（10 分钟）

- [ ] 同一对象换通道：detail / download / export / print / preview / async job / share
- [ ] 重点：列表按 owner 过滤 ≠ 详情按 id 查库

## T5 收口（5 分钟）

- [ ] 完整请求包（含 token/加密体）+ 完整响应（状态行与头）
- [ ] 三条负对照齐全
- [ ] 影响面：对象数量级、敏感字段、能否批量
- [ ] 定级（references/60-scoring.md）：先看「越权修改/删除」与「敏感信息」
- [ ] 残留：测试对象是否清理，真实对象是否只碰 5 组以内

## 反空转红灯

- 同产品连续 3 台都是「统一 401 + 注册关闭」→ 换产品线，不换学校。
- 单站 90 分钟仍无「换 id 返回他人数据」→ 降级为候选，转下一台。
- 只有验证码明文/用户名枚举/上传返路径 → 不成稿，不写报告。
