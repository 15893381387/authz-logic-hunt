# 14 产品线横扫：一个产品打穿 N 所学校

> 教育行业高度产品化：同一套系统卖给几十上百所学校。
> 你在一所学校验证出的鉴权缺陷，在另一所学校的同一模块上大概率仍然存在；
> 而不同学校的**开关配置不同**（注册开/关、审核开/关、模块启停），决定了哪一所最好打。
> 正确顺序是：**先认产品，再横扫实例**；不是一所一所从首页开始摸。

## 14.1 为什么产品线优先（三条理由）

1. **缺陷同源**：同一份代码，同一个漏判 owner 的 SQL，同一套缺鉴权的中间件。
2. **配置差异即入口**：A 校注册关闭，B 校开放；A 校审核严格，B 校 auditStatus=0 直接放行。
3. **成本摊薄**：一次逆向（请求封装、加密方案、id 规则）可复用 N 次。

## 14.2 识别产品（5 个特征即可定案）

| 特征 | 取法 | 例 |
|---|---|---|
| 静态资源路径 | 首页 HTML 的 js/css 前缀 | /api1/、/prod-api/、/jeecg-boot/、/afc/api/ |
| 错误文案 | 未登录/参数错误的固定中文 | 「权限验证失败」「Token已过期或无效」 |
| 配置接口 | 匿名可读的 setting 接口 | /api/App/GetAppSetingInfo 回 AppSecret/公钥 |
| 前端常量 | bundle 里的产品名/版权 | 「高校就业管理系统(100-pro)」 |
| 登录页样式 | title、favicon、页脚 | 金智 authserver / 强智 / 正方 |

## 14.3 找同产品的其他部署（不靠测绘也能找）

1. 产品名 + 特征路径做搜索（搜索引擎、代码搜索、公开报告里的截图）。
2. 教育单位目录里按「系统标题」筛（本项目用 host+title 表 2083 行，grep 产品名即可）。
3. 证书透明度/子域枚举：同一产品常用固定子域（jy、jyqy、jyxs、flks、zsbm、ehall、xk）。
4. 前端 bundle 里的硬编码部署清单（本项目实验室安全产品直接在 app.js 里写了 122 个部署 host）。

## 14.4 横扫步骤（每实例 5 分钟，只比「开关」）

1. 取该实例的公开配置接口（setting / loginSet / GetAppSetingInfo）。
2. 记录四个开关：能否注册、注册是否要验证码/短信、注册后是否要审核、目标模块是否启用。
3. 选「注册开放 + 无审核 + 模块启用」的实例，作为主战场。
4. 在主战场打通身份与对象 id，验证越权。
5. 回到其它实例复核同一接口（同代码不同配置，可作影响面佐证；**不要逐校批量打**）。

## 14.5 实录：乐招 LZKJ 高校就业管理系统（本项目）

| 实例 | 观测 | 结论 |
|---|---|---|
| 某职业技术学院 jy / jyqy / jyxs | 三端分离；企业端 UserSingIn 无验证码无短信，auditStatus=0 可登录；公开岗位列表匿名可读 | **主战场**，写出越权改岗（中危） |
| 某财经院校 zs / flks | 同产品招生端；Is_CanRegister=false、Is_CanLogin=false（任务已结束） | 功能关闭，仅剩匿名 oracle |
| 某航空院校 dzpc / flks | 同产品；同样 Is_CanRegister=false | 关闭 |

产品特征：`window.name` 以 LZKJ_ 开头；`/flks` 路由；config.js 里 baseUrl + publicKey + AppSecret 从 sessionStorage 取；请求头 token；body AES-GCM + RSA 信封。

同产品的下一批目标：找 `Is_CanRegister=true` 且 `Is_CanLogin=true` 的实例（报名季前后），直接复用本项目的信封脚本与越权探针。

## 14.6 边界

- 不碰供应商的测试平台/演示站（供应链）。
- 不在 N 所学校批量提交同一越权请求；验证 1–2 个实例即可，其余只做只读配置比对。
- 报告只写自己实测过的实例。

## 14.7 常见教育产品线（识别特征与高发缺陷族，均需现场验证）

| 产品线 | 识别特征 | 高发缺陷族 |
|---|---|---|
| 强智教务 | /jwapp/、app.jsp、xh_id | 学生信息/成绩接口按学号取数、列表过滤≠详情鉴权 |
| 正方教务 | zfsoft、/xtgl/、xh_id | 同上；导出/打印通道常漏鉴权 |
| 金智 authserver/ehall | /authserver/、/jsonp、ticket | CAS service 参数、ticket 复用、ehall 应用越权 |
| 乐招就业/招生 | /api1/、/flks、LZKJ_ | 企业端注册无审核、岗位/简历对象越权 |
| 若依 RuoYi 系 | /prod-api/、/dev-api/ | 用户/角色/部门接口越权、导出参数直入查询 |
| yudao 芋道 | /admin-api/、tenant-id 头 | 多租户头注入、租户隔离缺失 |
| JeecgBoot | /jeecg-boot/、X-Access-Token | 字典/用户接口匿名、报表 SQL 参数 |
| 泛微 e-cology | /weaver/、/api/ | 文件上传/下载越权、流程节点越权 |
| 致远/通达 | /seeyon/、/general/ | 附件与流程对象越权 |
| 帆软报表 | /webroot/decision | 报表参数注入、未授权数据决策 |
| 普元 AFC 低代码 | /afc/api/、shareSignature | 分享签名、表单数据对象越权 |
| 第二课堂/成绩单 | /common/all-school、report | 验证码明文、token 弱校验 |
| 实验室安全 | /mainsys/、schoolInfoList | 产品线部署清单泄露、文件下载参数 |
| 新中新一卡通 | /campus-card/ | 前端兜底导致接口不可达（多为无洞） |
