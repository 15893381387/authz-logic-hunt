# 16 国内常见产品线：指纹、鉴权落点、高发缺口

> 说明：下表是**公开可见的产品特征与历史上反复出现的缺陷族**，用于快速判断「这台属于哪类系统、鉴权通常写在哪、先打哪里」。
> 每一条都必须现场验证，不得当成可直接利用的结论；未验证的只能写进笔记，不能写成稿。
> 与第 14 篇配合：先定产品，再找「开关最松」的实例。

## 16.1 总表

| 产品/框架 | 指纹 | 鉴权通常落在 | 高发缺口族 | 先打什么 |
|---|---|---|---|---|
| 强智教务 | /jwapp/、app.jsp、xh_id 参数 | 网关 + 教务自身 session | 学生信息/成绩接口按学号取数；列表过滤但详情不校验 | 换 xh_id 打成绩/学籍/照片 |
| 正方教务 | zfsoft、/xtgl/、xh_id | 同上 | 同上；导出/打印/客户端接口常漏 | 导出与打印通道 |
| 金智 authserver / ehall | /authserver/、/jsonp、ticket、service= | CAS 网关 + 各应用 | CAS service 校验、ticket 复用；ehall 应用卡片越权 | service 参数、ticket 重放、应用直连 |
| 乐招 LZKJ（就业/招生） | /api1/、/flks、LZKJ_、/api/App/GetAppSetingInfo | 统一 token 头 + AES 信封 | 企业端自助注册无审核；岗位/简历/报名对象越权；Is_CanRegister 开关 | 企业端注册 → 写接口换 id |
| 若依 RuoYi 系 | /prod-api/、/dev-api/、/system/user/list | Spring Security + @PreAuthorize | 用户/角色/部门接口越权；导出参数直入 SQL；定时任务/代码生成 | 换 userId 打用户/角色接口 |
| yudao 芋道 | /admin-api/、tenant-id 头 | Spring Security + 租户拦截器 | 租户头注入；跨租户对象访问；字典/文件接口 | 改 tenant-id 取他人对象 |
| JeecgBoot | /jeecg-boot/、X-Access-Token | Shiro/JWT + 字典权限 | 字典/用户接口匿名；报表 SQL 参数；online 表单数据越权 | 匿名接口扫描 + 报表参数 |
| 泛微 e-cology | /weaver/、/api/、ecology | 自有过滤器 | 文件上传/下载越权；流程节点越权；未授权接口 | 附件与流程对象 |
| 致远 A8 / 通达 OA | /seeyon/、/general/ | 自有会话校验 | 附件、流程、通讯录对象越权 | 附件 id 与流程 id |
| 帆软 FineReport | /webroot/decision | 报表自身权限 | 报表参数注入；未授权数据决策；模板越权 | 报表参数与模板 id |
| 普元 AFC 低代码 | /afc/api/、shareSignature、/lowcode/ | 网关 + 分享签名 | 分享签名与登录态解耦；表单数据按 id 取；附件下载 | 分享页 → 数据接口 |
| 智慧财务产品线 | /api/searchUser | 产品自带 token | 未授权查询用户；导出；审批对象 | 匿名 searchUser / 导出 |
| 实验室安全（odig 类） | /mainsys/、schoolInfoList | 产品 token | 部署清单泄露；文件下载参数；考试/隐患对象越权 | 下载接口参数、跨校实例比对 |
| 第二课堂/成绩单 | /common/all-school、report、验证码接口 | 产品 token | 验证码明文回显；token 弱校验；学校列表匿名 | 验证码接口 + token 试错 |
| 新中新一卡通 | /campus-card/ | 前端 + 网关 | 前端兜底导致接口不可达（多为无洞，快速退出） | 先判是否只有前端 |
| 宏景/北森 HR | /hrss/、/talent/ | 自有 SSO | 员工档案、薪资对象越权；导出 | 换员工 id 打档案/薪资 |
| 超星/学习通类 | /learn/、/api/ | 平台 token | 课程/作业/讨论对象越权；附件下载 | 课程与附件 id |
| 蓝凌 EKP | /sys/、/km/ | 自有过滤器 | 文档/流程对象越权；未授权接口 | 文档 id 与流程 id |
| 用友 NC / 金蝶 | /uapws/、/k3cloud/ | 自有登录 | 账套/组织越权；报表导出；接口未授权 | 组织 id 与报表参数 |

## 16.2 三条通用判据（不管什么产品）

1. **鉴权落在哪一层**：网关（统一 401）、框架过滤器（路径白名单）、控制器注解（方法级）、service（数据级）。层越靠下，越容易在边缘通道漏。
2. **边缘通道优先**：导出、打印、预览、下载、异步任务、分享、回调——这些接口往往后加，鉴权复制不全。
3. **同产品比对**：同一产品的两个实例，一个能匿名读、一个要登录，差异处就是配置缺口，也是最好的证明素材。

## 16.3 见到这些就快速退出（不要浪费时间）

- 全站只有 CMS 静态页（VSB/维赛思、webplus），没有用户中心：无对象可越权。
- 统一 401 + 注册关闭 + 改密 OTP + 无匿名业务面：架构正确，记 AUTH_BLOCKED。
- 前端 try_files 兜底，所有路径都返回首页 HTML：说明后端未暴露，不要继续猜路径。
- 只有验证码明文/短信接口/用户名枚举：按收录口径不收录。
