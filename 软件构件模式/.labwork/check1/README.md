# 实验一 · 图书借阅规则与通知

陈扬　2024302111036　｜　详见 [实验报告](实验报告.md)

使用 JDK 21、Maven，在工程根目录依次运行。

~~~bash
mvn clean package
java -cp target/classes edu.course.library.App
java -cp target/classes edu.course.library.App email
~~~

默认使用起始工程的模拟短信客户端。邮件演示使用带邮箱的用户，输出至控制台。业务测试通过构造器传入替身。
