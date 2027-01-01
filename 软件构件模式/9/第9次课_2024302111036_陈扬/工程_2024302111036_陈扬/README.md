# 第9次课实践：场地与设备的统一办理记录

小林筹备A-901活动，需要登记教学楼201，并借用2台投影仪。VenueService把“活动编号:场地名”存入VenueStore，EquipmentService累计借用件数，两项业务都通过注入的NoticeSender通知小林并返回回执。现在要给管理员统一显示方法名、参数和成功结果，原业务类不加入办理记录。

起始BasicTask与AroundTask可运行，但配置未开启AOP且切面尚未注册，因此只执行业务。TemplateDemo是已经能运行的AOP示例。请在basic和around包完成TODO。

## 任务与包结构

- business：已完成的接口、业务实现与构造器注入。不要把日志写进这些类。
- basic：任务B、C，RecordAspect用@Before与@AfterReturning。
- around：任务D，AroundRecordAspect提供proceed及return模板。
- config：PlainConfig只做IoC；BasicConfig和AroundConfig各自只加载一个切面版本。
- template：隔离的活动登记AOP完整样例，只由TemplateDemo加载。
- app：IoCDemo、TemplateDemo、BasicTask、AroundTask、DirectDemo。

A理解业务和代理路径；B注册切面并开启代理，先增强reserve；C用||加入borrow并排除查询；D用独立@Around版本得到同样行为；E对照手动new，绘制“容器装配、代理增强、真实业务、返回”关系图。每次代码修改后重新构建。

BasicTask与AroundTask完成后预期输出：
```text
开始:reserve 参数:[A-901, 教学楼201, 小林]
站内信:小林:场地已登记:A-901:教学楼201
完成:reserve 结果:场地已登记:A-901:教学楼201
回执:场地已登记:A-901:教学楼201
登记条数:1
开始:borrow 参数:[投影仪, 2, 小林]
站内信:小林:设备借用已登记:投影仪:2
完成:borrow 结果:设备借用已登记:投影仪:2
回执:设备借用已登记:投影仪:2
借用件数:2
```
IoCDemo仅输出其中两组站内信、回执和计数，共6行。DirectDemo只演示场地业务，输出3行。每个main使用新容器或新对象，状态从0开始。要求一次reserve保存1条，一次borrow累计2件，两个查询不产生AOP记录。

业务服务新增Operations接口以使用JDK代理，均通过接口getBean；通知接口继续用于DI。不要把“业务通知”和AOP的Advice术语混为一谈。@AfterReturning保留argNames显式绑定，避免依赖编译参数名。@Around保留throws Throwable、一次proceed及return result，不添加业务失败处理。
## 环境和运行

建议JDK 21、Maven 3.9，最低JDK 17。Spring Framework 7.0.10与aspectjweaver 1.9.24已固定。采用普通main与注解配置，未启用Spring Boot，也不使用AspectJ编译器、Java agent或加载时织入。aspectjweaver提供注解和表达式支持，本课仍使用Spring运行时代理。

工程根目录执行 `mvn package`，运行依赖自动复制到target/dependency。首次构建需要网络，建议课前构建。IDE导入pom.xml后可以直接运行main。Windows PowerShell示例：
```powershell
mvn package
java -cp "target/classes;target/dependency/*" edu.course.practice.app.TemplateDemo
```
macOS/Linux把类路径分隔符`;`换为`:`。修改源码后重新构建，避免旧class影响观察。中文终端建议UTF-8。

固定输入使用非空编号、负责人、名称与正整数数量。所有登记只在内存保存，不代表审批，不处理库存、支付、并发或重复请求。通知为控制台模拟。本课不扩展异常业务、重试或测试专题。

## 提交说明

提交源码、运行记录及800字以内的设计说明和调用或对象关系图。思考题用于交流与说明，不另交逐题填空表。具体任务及选做范围见学生实践任务单。
