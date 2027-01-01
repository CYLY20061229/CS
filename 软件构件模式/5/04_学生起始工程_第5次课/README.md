# 第5次课：校园资源预约凭证实践

## 业务背景
学校向师生开放会议室（ROOM）与实验设备（EQUIPMENT）。申请人提供预约编号和资源编号，管理端生成对应的办理凭证。会议室业务需要时间检查通过；设备业务需要培训资格检查通过。本工程模拟“凭证创建、配套检查、申请参数构造”，不实现完整预约系统。

- `Booking.id`：预约编号，例如 `B-501`。
- `Booking.resource`：资源编号，例如 `R-101`，不是资源类型。两字段均不得为 null 或空白。
- `type`：由 `BookingService.issue` 的第一个参数传入，支持 `ROOM`、`EQUIPMENT`。
- `Permit`：任务A/B新增的凭证生成对象，`render(Booking)` 输出“类型:预约编号:资源编号”。
- `proof`：任务B的输入，表示外部检查结果；不是最终生成的凭证。
- `Checklist`：任务B新增的检查器，判断 proof 是否符合所选业务的要求。

当前基线直接拼接字符串。`ROOM:B-501:R-101` 表示会议室凭证；`EQUIPMENT:B-501:R-101` 表示设备凭证。启动程序用同一组示例编号展示两个分支，不表示同一笔真实预约同时占用两类资源。没有数据库、Web、登录、时段冲突、库存、审批或真实门禁授权。

## 先运行基线
环境：JDK 21、Maven。首次运行需要下载 Maven 插件及 JUnit 依赖。在包含 pom.xml 的目录执行：

```shell
mvn test
mvn package
java -cp target/classes edu.course.creation.Class05Application
```

起始工程包含4项基线测试，应全部通过；主程序输出：

```text
ROOM:B-501:R-101
EQUIPMENT:B-501:R-101
```

源码目录为 `src/main/java/edu/course/creation`，测试为 `src/test/java/edu/course/creation/Class05BaselineTest.java`。
`Booking.java` 保存并校验基础数据；`BookingService.java` 是待重构入口；`Class05Application.java` 是运行入口。任务B/C的类在起始工程中尚不存在，需要自行增加。

## A：改变凭证的创建方式（工厂方法）
业务流程：选类型 → 创建Booking → 原服务选择具体BookingJob → execute调用createPermit → 产品render → 返回原格式字符串。
建立Permit、BookingJob及会议室/设备实现。保留 `BookingService.issue(String, Booking)`、主类和原4项测试，原输出不变。未知非null类型抛出 `IllegalArgumentException("UNKNOWN_TYPE")`；null Booking以 `BOOKING_REQUIRED` 拒绝。类型为null不是原基线定义的UNKNOWN_TYPE验收场景。
在测试中增加第三种产品和创建者，证明公共execute无需修改；要让字符串入口识别新类型，仍需更新选择或配置。无需消灭全部switch。

## B：一起创建配套对象（抽象工厂）
业务新增检查环节：选择具体BookingKitFactory → BookingKitService从同一工厂取得Permit和Checklist → issue先检查Booking，再检查proof → 通过后render。

| 产品族 | 凭证产品 | 检查产品 | 唯一接受的proof |
| --- | --- | --- | --- |
| ROOM | RoomPermit | RoomChecklist | TIME_OK |
| EQUIPMENT | EquipmentPermit | EquipmentChecklist | TRAINING_OK |

`TIME_OK` 模拟外部时间检查通过，`TRAINING_OK` 模拟培训资格检查通过；不实际读取时段或培训记录。混用规则会让设备按时间检查放行，或让会议室按培训结果放行，因此需要同族配套。

完整示例：选择RoomKitFactory，传入Booking("B-501", "R-101")和TIME_OK，结果为ROOM:B-501:R-101；改为TRAINING_OK则拒绝。

| 调用 | 预期 |
| --- | --- |
| ROOM + TIME_OK | ROOM:B-501:R-101 |
| ROOM + TRAINING_OK | 抛出CHECK_REJECTED |
| EQUIPMENT + TRAINING_OK | EQUIPMENT:B-501:R-101 |
| EQUIPMENT + TIME_OK | 抛出CHECK_REJECTED |
| 任一族 + null proof | 抛出CHECK_REJECTED |

拒绝使用 `IllegalArgumentException`，错误码是异常消息，不是成功返回值。null Booking先以BOOKING_REQUIRED拒绝。保留任务A原服务，B使用独立BookingKitService入口，不要求嵌套两套工厂。通过第三族测试验证原客户端可复用，并说明新增产品种类为何会影响全部工厂。

## C：构造申请参数（建造者）
新增不可变BookingRequest及静态嵌套Builder，用于分步表达申请信息。它与Booking是两个类型；本任务不要求接入真实预约流程或替换A/B的公开入口。任务完成后可使用：

```java
new BookingRequest.Builder("B-501", "R-101")
    .participants(2).projector(true).note("课程讨论").build();
```

| 字段 | 含义与约束 | 错误消息 |
| --- | --- | --- |
| id | 预约编号，必填且非空白 | ID_REQUIRED |
| resource | 资源编号，必填且非空白 | RESOURCE_REQUIRED |
| participants | 参与人数，默认1，范围1..99 | PARTICIPANTS_RANGE |
| projector | 是否需要投影设备，默认false | 无额外校验 |
| note | 申请备注，默认空字符串，不能为null | NOTE_NULL |

build仅校验本地构造约束并生成新对象，不查询资源、培训或数据库。提供只读访问方法，不提供setter。复用Builder后，旧产品保持原值。验证默认值、显式选项、1/99/0/100、必填无效值、null备注及产品独立性。

## 与课堂订单案例的对应
DispatchDocument→Permit；DispatchJob→BookingJob；FulfillmentFactory→BookingKitFactory；HandoverRule→Checklist；OrderRequest→BookingRequest。课堂中的SIGNED/CODE_OK与本实践TIME_OK/TRAINING_OK不可混用。工程相互独立，无需导入课堂订单源码。

## 提交与自查
保留原基线测试，增加正常、拒绝、扩展和Builder边界测试。完成后在README补充本人的启动入口、实际测试命令与结果、未完成项；不要将预期结果当作实测结果。
提交总包 `第5次课_学号_姓名.zip`，内含工程ZIP（pom.xml、src、README，排除target和IDE缓存）及正文不超过300字的DOCX设计说明。说明A/B职责分配、两种扩展影响与一个设计代价，不要求类图或截图。完整要求见学生实践任务单。

## 本人完成与运行记录

- 学生：陈扬（2024302111036）
- 启动类：`edu.course.creation.Class05Application`
- 测试命令：`mvn test`
- 打包命令：`mvn package`
- 运行命令：`java -cp target/classes edu.course.creation.Class05Application`
- 实测结果（2026-10-28）：22项测试全部通过，0失败、0错误、0跳过；Maven打包成功；主程序输出与题目给定的两行凭证一致。
- 未完成项：无。
