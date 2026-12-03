# 技术栈判定点地图

> 同一个缺维在不同栈上长得不一样。这张表回答：**这个栈把「归属判定」写在哪、最容易漏在哪、看到什么信号说明有戏**。
> 顺序 = 判栈 → 找鉴权落点 → 猜最可能缺的那一维。

## 0. 先判栈（30 秒）

| 信号 | 结论 | 首要动作 |
|---|---|---|
| 响应头 X-Application-Context、/actuator 存活 | Spring Boot | 看 /actuator/mappings 泄露的路径全集 |
| 错误页含 Whitelabel Error Page | Spring Boot 默认 | 找自定义 @ControllerAdvice 是否统一回 200 |
| Cookie 含 JSESSIONID + 路径 /auth-ui、/auth-api | 若依系（RuoYi-Vue） | 试 /system/user/list、/system/dict-data |
| 响应 {"code":401,"msg":"账号未登录"} | yudao（芋道） | admin-api 白名单逐条试 |
| URL 形如 /jsxsd/、/jwglxt/、/xtgl/ | 强智教务 | 找 /jsxsd/framework/ 下的 xsmain |
| URL 含 /authserver/、/cas/、/lyuapServer/ | 金智 / CAS / 蓝凌 | 认证在网关，转打业务子域 |
| URL 含 zfsoft-api、/jcfw/ | 正方（zfsoft） | 附件/字典类接口常无对象校验 |
| .aspx + __VIEWSTATE | ASP.NET WebForms | 直接 POST 目标页，绕过前端校验 |
| 单入口 c.asp?action=xxx | 自研 ASP/老系统 | action 枚举 + 会话指针类缺陷高发 |
| /h5api、/afc/api、VITE_GLOB_API_URL | 低代码平台（普元/自研） | 从 JS 反推真实前缀，别猜 /api |
| 统一 558B Zero Trust Access 页 | 白山/零信任网关 | 全线同闸，换资产不换姿势 |

## 1. Spring Boot + Spring Security

- **鉴权落点**：SecurityFilterChain 的 antMatchers/permitAll；方法级 @PreAuthorize；Controller 里手写 userId 取值。
- **高频缺口**：
  - permitAll 列表里带了 /api/**/list 这种宽路径；
  - @PreAuthorize("hasRole('USER')") 只判角色不判对象（A3 缺）；
  - 从 HttpServletRequest.getParameter("userId") 取当前用户（A1 身份不解析）；
  - 捕获异常后 return R.ok(null) 把 403 变成 200 空体（假阴性，别当洞）。
- **探测**：/actuator/mappings、/v2/api-docs、/v3/api-docs、/swagger-resources 拿全路径；再对每条打「真实 id + 他人 id」两发。
- **陷阱**：Spring 的 ;jsessionid= 路径参数绕过是极老的洞，现代版本已修，只在老旧 Tomcat 6/7 上偶尔成立——先看 Server 头再决定试不试。

## 2. Apache Shiro

- **鉴权落点**：ShiroFilterFactoryBean 的 filterChainDefinitionMap；自定义 JwtFilter。
- **高频缺口**：chain 里 anon 写多了；/**=jwt 之后的路径因分号或双斜杠被 Shiro 与 Spring 解析成不同路径（历史经典）；rememberMe 反序列化（属 RCE，不在本文范围）。
- **判读**：未登录访问受保护路径若返回**完整 Java 栈**，说明异常没被兜住——这本身是信息泄露，同时给了你真实类名与包名，可用于猜其它路由。
- **探测**：对每条路径追加 ;.js、;.css、/./、//、尾部 %20。全 401 就停（同一过滤器，不值得继续变形）。

## 3. 若依 RuoYi（含 RuoYi-Vue / RuoYi-Cloud）

- **鉴权落点**：网关 AuthFilter 校验 token；@PreAuthorize("@ss.hasPermi('system:user:list')")。
- **高频缺口**：
  - 菜单/字典/部门树类接口常被加进白名单（/system/dept/list、/system/dict/data/type/**），能读组织架构与枚举；
  - 导出接口 @PostMapping("/export") 忘记加 @PreAuthorize；
  - 数据权限注解 @DataScope 只拼 SQL 的 dept_id in (...)，跨部门按 id 查详情时不生效（A3）。
- **探测**：先拿 /system/dept/list 判断是否白名单；再枚举 /system/user/list、/system/role/list、/monitor/online/list。
- **定级提醒**：只拿到部门名/字典不值钱；要打到「用户列表 + 手机号/身份证」或导出文件才算。

## 4. yudao（芋道 ruoyi-vue-pro）

- **鉴权落点**：`/admin-api/**` 需要 token，`/app-api/**` 需要会员 token；SecurityConfiguration 的 permitAll 列表。
- **高频缺口**：admin-api 里混入了给 C 端用的接口（未加 @PreAuthenticated）；tenant-id 头只是上下文，不校验用户属于该租户（A5 跨租户）；字典/地区/租户 simple-list 常白名单。
- **探测**：POST /admin-api/system/captcha/get 确认白名单；/system/tenant/simple-list、/system/dict-data/type/sex；注册接口是否存在（register 开着就能自建号）。
- **陷阱**：aj-captcha 的 token 一次性，check 与业务提交必须同一次 get；captchaVerification 是 AES(token + 三段横线 + 明文 pointJson)，传密文版必失败。

## 5. 强智教务 / 正方教务 / 金智

- **共同点**：登录在 CAS/统一认证，业务系统只信任 ticket 或 cookie；一旦拿到任意低权账号，业务内的对象校验往往很松。
- **强智**：/jsxsd/framework/xsMain.jsp 为主页；成绩/课表接口常带 xnxq、kch、xsid；重点是**把 xsid 换成学号**看是否越权（历史高发）。
- **正方**：/zfsoft-api/ 下的 file、dict、tj 类接口；附件下载 file/view/{id} 常见无归属校验；雪花 id 稀疏，不可顺序枚举，需要一个真实 id 作种子。
- **金智**：/authserver/、/lyuapServer/；业务侧 getUserInfo 常需 appid，硬编码在 JS 里。

## 6. ASP.NET WebForms

- **鉴权落点**：authorization 配置、页面基类 OnPreRender 校验、Session。
- **高频缺口**：只在前端 JS 做必填/支付/步骤校验，服务端直接 Request.Form 落库（A6 状态不消费）；__VIEWSTATE 可原样回放；QueryString 的 id 直接进查询。
- **打法**：把页面完整 POST 一遍，删掉前端必填字段、改金额为 1、跳步骤，看服务端是否照收。

## 7. 自研单入口（c.asp?action=、index.php?m=）

- **高频缺口**：action 白名单之外还有未文档化的 action；会话里存「当前操作对象」指针，切换对象失败时指针不回滚（影子写入）；写操作与读操作走不同查询（读写不同构）。
- **打法**：枚举 action（同一 action 的未知参数常回「参数不符合要求」而非 404，可据此判断存在性）；拿到对象后按「读详情 → 附件 → 导出 → 打印」四通道打。

## 8. 低代码 / 表单引擎（普元、泛微、自研 AFC）

- **特征**：前端 VITE_GLOB_API_URL 或 apiPrefix 指向真实网关；页面由运行时配置驱动，接口清单只在 JS 里。
- **高频缺口**：分享/预览/打印接口用「签名」而非登录态（签名可预测/可复用）；表单数据接口按 formId + dataId 取，缺归属校验；附件接口 oss-auth 单独签发。
- **打法**：从 JS 抽全部 /api/ 前缀，逐个用「空 body / 缺参」逼出参数名，再补真实值。

## 9. 零信任 / 网关（白山、深信服、Cloudflare Access）

- **判据**：任意路径返回同一小体积页 + Set-Cookie 名为 xxx_waf_cookie。
- **结论**：鉴权在网关之前，站内接口的「未授权」结论不可得；**不要在这类站上做 URL 变形**，直接记为同闸并换资产。
