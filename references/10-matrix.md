# 10 对象 × 通道矩阵

## 1. 为什么按通道而不是按接口

同一对象在系统里有多条读取路径，通常由不同年代的代码实现：列表页是新写的（带鉴权）、导出是老的（不带）、附件下载是框架默认的（只校验登录）。
所以「这个系统有越权吗」是错问题；正确问题是「这个对象的哪条通道没绑 S」。

## 2. 读通道（7 条）与各自的典型缺陷

| 通道 | 常见路径形态 | 典型缺陷 | 探针 |
|---|---|---|---|
| 列表 | /list、/page、/query、getXxxList | 只按传入 orgId/tenantId 过滤，不校验该 org 是否属于自己 | 换 orgId/tenantId/deptId；删掉看是否返回全量 |
| 详情 | /detail、/info、/get/{id}、?id= | 只校验存在性（A4） | 换 id；试 id+1、前导零、后缀 .json |
| 导出 | /export、/exportXls、/downloadExcel、/report | 走另一条 SQL，常只按时间/条件过滤 | 把导出条件改成全量；换 exportType=all；看 total |
| 下载 | /download/{id}、/file/{id}、?fileId= | 只校验登录，不校验文件归属 | 换 fileId；试 fileId+1；试路径穿越 ../ |
| 打印 | /print、/preview、/pdf、render | 渲染服务另起一套取数逻辑，绕过业务校验 | 打印他人单据；看返回 PDF 里的姓名 |
| 预览/转码 | /preview、/thumb、/convert、/watermark | 转码服务常以「内部可信」身份取对象 | 传他人文件 id；传外链 URL（顺带 SSRF） |
| 异步/回调 | /task/{id}、/job、/callback、/notify | 任务结果按 taskId 取，不绑定创建者 | 换 taskId；枚举任务号；重放回调 |

## 3. 写通道（6 条）

| 通道 | 形态 | 典型缺陷 | 探针 |
|---|---|---|---|
| 创建 | POST /add、/save、/create | 客户端可传 ownerId/orgId/roleId（批量赋值） | 加 ownerId=受害者；加 status=已通过；加 isAdmin=true |
| 更新 | POST /update、/edit、PUT /{id} | 只校验登录；或只校验部分字段 | 换 id 改他人；把 status 直接改成终态 |
| 删除 | /delete、/remove、DELETE /{id} | 批量删除接口按 ids 数组，不校验归属 | 传他人 id；传数组混合自己的与他人 |
| 审批 | /approve、/audit、/confirm | 状态机可跳级；审批人取自参数 | 跳级审批；把自己加成审批人；重放审批 |
| 转移 | /transfer、/assign、/changeOwner | 目标用户不校验；转移后原主失权 | 转给任意账号；转回；并发双转 |
| 导入 | /import、/uploadExcel | 导入模板含 owner 列；导入即覆盖 | 上传含他人 owner 的行；重复导入 |

## 4. 矩阵填充的最小证据集

每个格只需三样：请求、响应差异、能证明「属于他人」的字段。不要保存正文 PII，只记字段名与条数。

## 5. 高命中组合（按经验排序）

1. 列表有校验 + 导出无校验 → 一把全量，直接决定定级。
2. 详情有校验 + 附件下载无校验 → 出证件/合同原件。
3. 更新有校验 + 批量删除无校验 → 可破坏。
4. 创建有校验 + 审批无校验 → 可自审自批。
5. Web 端有校验 + 小程序/APP 同后端接口无校验（token 在 query）→ 垂直越权。
