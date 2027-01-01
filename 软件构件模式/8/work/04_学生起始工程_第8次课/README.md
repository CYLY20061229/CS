# 第8次课学生起始工程：场地登记与结果通知

小林为活动A-801申请使用教学楼201。场地管理员把“活动编号:场地名”存入VenueStore，VenueService生成回执，再通过NoticeSender向小林发送登记结果。登记不代表审批，也不检查占用冲突。站内信和邮件都只打印模拟消息。

task包已完成构造器注入、组件扫描和邮件渠道选择；SpringTask用于验收容器装配与单例观察。ManualDemo与TemplateDemo仍可直接运行。

## 目录与任务

- manual：普通Java的构造器注入样例，ManualDemo可直接运行。
- template：可运行的Spring单渠道模板，只扫描本包；TemplateDemo提供容器启动写法。
- task：学生完成A—E使用的包。TaskConfig只能扫描本包。
- app：所有main入口。不要将template里的类误导入task练习。

任务A解释业务与依赖图；B将task.VenueService中的内部new改成构造器注入，并修改ManualTask；C注册task组件、配置扫描并完成SpringTask；D注册第二个通知渠道，用@Qualifier明确选择emailNotice；E观察同一容器两次getBean与共享登记簿，提交说明。选做：用@Configuration与@Bean装配manual包中的普通类。

## 预期输出

ManualDemo、TemplateDemo以及任务C的单渠道版本：
```text
站内信:小林:场地已登记:A-801:教学楼201
回执:场地已登记:A-801:教学楼201
登记条数:1
```
完成任务D后SpringTask第一行应为`邮件模拟:小林:场地已登记:A-801:教学楼201`，回执与条数保持一致。每次新进程从空记录开始。任务E同一容器内获取的同一默认单例服务身份相同，两次获取不会新增记录，调用reserve一次后登记条数为1。

固定输入使用非空编号、场地与负责人。本课不用XML配置Spring Bean，不做Web、数据库、AOP、并发、失败处理或测试专题。pom.xml仅为Maven项目配置。
## 环境与运行

建议JDK 21和Maven 3.9，最低JDK 17。Spring Framework固定为7.0.10，使用spring-context，不使用Spring Boot。语法只用普通类、接口、构造器、集合和简单方法。JDK版本要求不等于要求学习高级语法。

在项目根目录运行 `mvn package`，构建会把运行依赖复制到target/dependency。第一次构建需要网络下载依赖与插件。IDE可以直接导入pom.xml并运行main。

Windows PowerShell命令示例（引号不能省略）：
```powershell
mvn package
java -cp "target/classes;target/dependency/*" edu.course.practice.app.TemplateDemo
```
macOS/Linux把类路径分隔符`;`改为`:`。若Windows终端中文显示异常，先使用UTF-8终端，或运行 `chcp 65001` 并给java加 `-Dstdout.encoding=UTF-8`。不要修改业务字符串解决终端编码。

所有数据只在内存中，每个main独立运行并创建新对象或新容器。登记不代表审批，不检查场地冲突，不连接数据库或真实通知平台。

## 提交说明

提交源码、运行记录及800字以内的设计说明和调用或对象关系图。思考题用于交流与说明，不另交逐题填空表。具体任务及选做范围见学生实践任务单。

## 设计说明与对象关系图

本工程办理活动A-801在教学楼201的登记，并通知负责人小林。VenueService先调用VenueStore.save保存“A-801:教学楼201”，再生成回执并调用NoticeSender.send，最后返回同一回执。ManualTask先创建VenueStore和CampusNoticeSender，再传给VenueService构造器；这是手动依赖注入，业务类不再负责创建协作者。SpringTask启动TaskConfig，组件扫描注册task包中的服务、登记簿和两个发送器。Spring容器创建VenueService时，通过构造器注入VenueStore，并用@Qualifier("emailNotice")从两个NoticeSender候选中选择邮件组件；业务方法没有渠道判断。getBean获取容器管理的对象，不会新增登记。同一容器两次获取默认单例VenueService得到同一引用，借其中一个登记后，从另一个引用和容器中的VenueStore都能查到1。ManualTask显式传入站内信，构造器参数上的Spring限定符不会影响普通new。选做的ManualBeanConfig用@Bean注册manual包普通类，BeanTask单独启动该配置并使用邮件发送器。

```text
ManualTask.main --创建并注入--> task.VenueStore
               --创建并注入--> task.CampusNoticeSender
               --创建--------> task.VenueService

SpringTask.main --启动--> Spring容器(TaskConfig扫描task包)
                --getBean--> task.VenueService
Spring容器 --创建并构造器注入--> task.VenueStore
           --创建并构造器注入--> task.EmailNoticeSender (@Qualifier选择)
           --同时注册----------> task.CampusNoticeSender
VenueService.reserve --业务调用--> VenueStore.save
                     --业务调用--> NoticeSender.send
```

## 运行记录

```text
ManualTask
站内信:小林:场地已登记:A-801:教学楼201
回执:场地已登记:A-801:教学楼201
登记条数:1

SpringTask
同一服务对象:true
邮件模拟:小林:场地已登记:A-801:教学楼201
回执:场地已登记:A-801:教学楼201
登记条数:1
登记簿条数:1

BeanTask（选做）
邮件模拟:小林:场地已登记:A-801:教学楼201
回执:场地已登记:A-801:教学楼201
登记条数:1
```
