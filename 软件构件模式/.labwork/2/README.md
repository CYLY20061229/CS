# 实验二 · 借阅系统 V1

陈扬　2024302111036

在工程根目录使用 JDK 21 和 Maven 执行以下命令。BaselineChecks 独立运行，失败时抛出 AssertionError。

~~~bash
mvn clean package
java -cp target/classes edu.course.library.BaselineChecks
java -cp target/classes edu.course.library.App
java -cp target/classes edu.course.library.App email
~~~

检查覆盖借还、重复操作、学生和教师额度、归还释放额度及通知接收者、正文和次数。两种演示均用控制台输出。

## 第2次课重构说明
1. V0 的 borrowBook 同时查库、判断上限、改复本、存记录并调用短信 SDK，returnBook 直接写可借标志。
2. 先把 active 改为 activeBorrowings，明确计数含义，保持职责不变。此后每次移动职责均重跑基线检查。
3. BookCopy 封装借出和归还，先检查可借性以保留原异常顺序，直接调用 borrow 也能防止重复借出。
4. User 根据自身类型和当前有效借阅数检查上限，BorrowService 负责协调调用。
5. BorrowStore 只提供四种查询和配对保存复本与记录的 saveLoan，用户初始化留在内存实现中。
6. Notifier 隔离通知技术，SmsNotifier 适配原 SDK，RecordingNotifier 记录接收者和消息供检查。
7. 新增 EmailNotifier 读取用户邮箱，在 App 切换渠道，BorrowService、BookCopy、User 和存储契约均未修改。
