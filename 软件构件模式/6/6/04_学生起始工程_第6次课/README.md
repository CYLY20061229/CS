# 第6次课 学生起始工程

校园活动筹备：设备可组成设备包，场地可叠加引导与清洁，通知类型与渠道分别扩展，旧校园组件需适配，最后由ActivityFacade统一登记。

## 先运行基线

推荐JDK 21与Maven，进入含pom.xml的目录，保持Java 8基础语法。

```powershell
.\verify-baseline.cmd
java -cp target/classes edu.course.campus.CampusApplication
```

应显示BASELINE_CHECKS_PASSED=6。CampusApplication基线只输出4行：

```text
设备金额:13000
场地服务费:15000
总额:28000
LEGACY_CAMPUS[student-601]:活动筹备已登记:A-601
```

基线没有保存登记。完成E后，必须实际保存Registration，再从仓库读取条数，在消息前输出“登记条数:1”，得到5行结果。不得直接打印常量冒充保存。

## 工程内容与完成范围

| 内容 | 用途 |
| --- | --- |
| CampusApplication、CampusBaseline | 可直接运行的起始入口与业务行为对照 |
| VenueService、ActivityItem、MessageChannel | 实践中使用的共同接口 |
| Registration、RegistrationRepository、RegistrationResult | 登记记录、内存仓库与返回结果 |
| LegacyCampusClient | 需要接入的已有消息组件，保持其接口不变 |
| 各模式包中的任务说明.md | 待实现类、协作要求及对应题号 |
| acceptance/CoreChecks.java | 完成实现后使用的验收程序，不属于初始编译源码 |

代码中的TODO是需要完成的实践任务。五种模式的具体实现由你编写；起始工程本身可以编译并运行基线。完成后还需自行运行CampusApplication，核对5行输出，并确认它实际通过外观调用各模块。核心验收检查类的行为，不会代替你检查主程序是否已接入完整流程。

## 完成A至E

按任务单实现decorator、composite、bridge、adapter、facade包；各包任务说明给出要求。提供的三个接口和Registration等辅助类保留。各类公共API可查阅acceptance/CoreChecks.java，其中列出了需要满足的公共接口与行为要求。

- A：VenueService含cost、description、serve。BasicVenue10000，引导2000、清洁3000；引导前置，清洁在inner成功后执行。
- B：ActivityItem统一name/price；ResourceItem为叶子，ResourceGroup含孩子列表、add/remove/getChild及递归求价。设备树13000，空组0。
- C：Notice保存渠道并声明send；RegisteredNotice正文“活动筹备已登记:”，ChangedNotice正文“活动地点变更:”；渠道添加CAMPUS:或EMAIL:。
- D：LegacyCampusAdapter把send转pushTo，构造时接收已有组件及用户编号。旧组件不改。
- E：ActivityFacade.register依次求价、创建记录、保存、通知、返回回执；不执行serve。

```powershell
.\verify-acceptance.cmd
```

完成后显示CORE_CHECKS_PASSED=26。起始阶段尚无实现类，此脚本编译失败是预期；它不会阻止正常基线构建。mvn test不会自动执行这些main检查。第一次使用Maven可能需要网络下载插件。

装饰器与递归只组织已有对象；装配入口仍负责new与连接。新增同接口职责、叶子或渠道时，可增加实现并调整装配；改变共同接口或流程步骤时则必须分析已有类的修改。别把“零修改”当作所有模式的保证。

完成五项后任选一个方向扩展，说明新增类、已有实现、装配入口和验证内容。结合A1—E3思考题交流关键理由，并写入800字以内的设计说明，不必另交逐题答题表。请参考07商城工程的设计思路，在04中独立完成校园业务实现。

## 陈扬 2024302111036 完成记录

### 完成内容

- A装饰器：实现BasicVenue、VenueDecorator、GuidanceDecorator、CleaningDecorator。
- B组合：实现ResourceItem、ResourceGroup及递归求价和孩子管理。
- C桥接：实现Notice、两种通知和Campus、Email两种渠道。
- D适配器：实现LegacyCampusAdapter，保留LegacyCampusClient原接口。
- E外观：实现ActivityFacade，按求价、保存、通知、返回回执的顺序登记。
- 综合入口：CampusApplication通过五种模式完成A-601登记并读取真实仓库条数。
- 自选扩展：增加AppChannel，原有Notice及具体通知类无需修改。
- 独立演示：demo包提供DecoratorDemo、CompositeDemo、BridgeDemo、AdapterDemo、FacadeDemo、ExtensionDemo。

### macOS实际运行命令

```shell
mvn -q test-compile
java -Dstdout.encoding=UTF-8 -cp target/classes:target/test-classes edu.course.campus.checks.BaselineChecks

mvn -q compile
mkdir -p target/acceptance-checks
javac -encoding UTF-8 -source 8 -target 8 -cp target/classes -d target/acceptance-checks acceptance/CoreChecks.java
java -Dstdout.encoding=UTF-8 -cp target/classes:target/acceptance-checks edu.course.campus.checks.CoreChecks

java -Dstdout.encoding=UTF-8 -cp target/classes edu.course.campus.CampusApplication
```

### 实测结果

2026-11-13实际运行结果：

```text
BASELINE_CHECKS_PASSED=6
CORE_CHECKS_PASSED=26
```

综合入口输出：

```text
设备金额:13000
场地服务费:15000
总额:28000
登记条数:1
LEGACY_CAMPUS[student-601]:活动筹备已登记:A-601
```

独立演示已核对：装饰价格为10000、12000、13000、15000；组合设备包为13000、空组为0；桥接四种组合、旧组件两种通知、外观登记五行结果均正确。扩展输出为`APP:活动筹备已登记:A-601`。

未完成项：无。
