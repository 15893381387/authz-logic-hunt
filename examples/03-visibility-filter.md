# 示例 3｜可见性由客户端决定：删一个参数，结果集翻 40 倍

> 目标类型：后台列表、公告、供应商、审批待办。前端按角色传过滤参数，后端直接拼进 where。

## 现象

普通用户列表只看到自己的 12 条；删掉 `fromNoticeFlag` 后 `total` 变 488。

## 复现骨架

```http
# 基线
GET /api/notice/list?page=1&limit=20&fromNoticeFlag=1&status=PUBLISHED HTTP/1.1
Cookie: SESSION=<low-priv>
→ {"total":12,"rows":[...]}

# 变体 1：删掉 fromNoticeFlag
GET /api/notice/list?page=1&limit=20&status=PUBLISHED
→ {"total":488}

# 变体 2：改 status
GET /api/notice/list?page=1&limit=20&status=DRAFT
→ 草稿箱（含未发布内容）

# 变体 3：改 source=SUPPLIER
→ 其他供应商的 125 条
```

## 判读

- `total` 变化是最强信号；行数不一定立刻变（分页），但 total 会说谎不了；
- 再确认内容确实属于他人（不是共享数据）；
- 看导出接口是否继承同一 where：导出一次给全量，定级直接上去。

## 负对照

| 请求 | 期望 |
|---|---|
| 管理员会话同参数 | 同样是 488（说明不是「管理员专属」） |
| 加回 fromNoticeFlag=0 | 回到 12 |
| 换成无关参数名 | total 不变（排除缓存/巧合） |

## 修复

1. 可见性过滤在服务端按主体强制追加，不接受客户端关闭；
2. 过滤参数白名单化，未知参数忽略而不是透传；
3. 导出/统计接口复用同一权限中间件。
