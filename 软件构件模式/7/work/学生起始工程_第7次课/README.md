# 学生实践：校园活动的场地与设备办理

## 背景与输入输出
社团已确定活动A-701。场地管理员把活动与教学楼201建立登记，设备管理员登记借用2台投影仪。场地登记仅记录使用安排，不检查冲突或审批。设备接口累计借用件数，不计算库存和费用。
VenueService.reserve(String activityId,String roomName)返回“场地已登记:A-701:教学楼201”。EquipmentService.borrow(String equipmentName,int quantity)返回“设备借用已登记:投影仪:2”；随后getBorrowedCount()返回整数2。
管理员希望两种业务都采用统一办理记录。学生应通过代理实现增强，保持真实业务类原样。

## 必做任务
A：运行直接调用，说明接口、真实对象、参数与返回值。
B：在ReflectionTask中用getMethod及Method.invoke完成设备借用、无参查询和场地登记。
C：使用StudentHandler模板，补充参数与真实返回值记录，保留一次委托与return result。
D：在ProxyTask中分别创建两个接口的代理，使用同一个处理器类、不同的处理器实例；通过代理完成场地登记、设备借用及无参查询。
E：绘制一次代理调用路径并解释两种invoke，比较直接与代理调用。Lambda版本作为可选等价改写，不强制完成。
不要求另写静态代理类，也不要求手写动态生成字节码。

## 起始工程入口
```shell
java -cp target/classes edu.course.practice.demo.DirectDemo
java -cp target/classes edu.course.practice.demo.TemplateDemo
```
TemplateDemo用于演示设备接口的动态代理。ReflectionTask已完成三种反射调用，StudentHandler已记录方法、参数和真实结果，ProxyTask已完成两个接口的代理创建与调用。ProxySupport是固定辅助代码，业务接口与实现保持原样。

## 环境与运行
建议JDK 21、Maven；代码使用Java 8可用语法，无第三方运行依赖。
```shell
mvn package
```
在工程根目录运行下方Java命令。首次Maven构建可能下载插件。每个main独立运行、使用新对象。控制台乱码时请使用UTF-8终端；IDE源文件编码设为UTF-8。

## 范围与业务约定
沿用第6次课校园活动筹备背景，只抽取本课需要的服务，不重复引入五模式结构。登记不等于审批或付款。设备数量为正整数，输入使用给定合法样例；记录只保存在内存中，退出后不保留。每次调用真实业务会新增登记或累计数量，因此不要为了打印结果调用两次业务方法。不接网络、数据库或Spring，不安排并发、失败处理或测试专题。

## 模板边界
一个处理器对象保存一个target；复用处理器类时，为不同target创建不同处理器实例。JDK代理实现指定接口，变量应按接口使用，不能转换为真实实现类。反射的Method.invoke与InvocationHandler.invoke不是同一个方法：前者调用真实业务，后者接收代理分派的调用。
ProxySupport将InvocationTargetException的原因重新抛出，并单独处理equals/hashCode/toString；学生可直接保留。无参调用的args可能为null，arguments方法显示为[]。业务正常返回后才输出“完成”；不把失败误写成完成。不要在处理器中打印proxy或对proxy反射调用业务方法。

## 提交说明

提交源码、运行记录及800字以内的设计说明和调用或对象关系图。思考题用于交流与说明，不另交逐题填空表。具体任务及选做范围见学生实践任务单。

## 设计说明与调用路径

本工程为活动A-701办理场地和设备登记。`VenueService.reserve`接收活动编号和场地名，返回场地登记回执；`EquipmentService.borrow`接收设备名和数量，返回设备登记回执并修改真实对象中的累计数量，`getBorrowedCount`返回累计值。

反射任务先从`EquipmentService.class`取得类型信息，再用方法名和声明参数类型查找`Method`。`borrow`的第二个形参是基本类型，因此必须使用`int.class`。`Method.invoke(target, args)`在指定真实对象上执行方法，所以借用后必须继续查询同一个`target`，才能得到累计值2。

动态代理的调用路径如下：

```text
调用者
  -> JDK代理对象（实现VenueService或EquipmentService）
  -> StudentHandler.invoke(proxy, method, args)
  -> ProxySupport.callTarget(target, method, args)
  -> Method.invoke(target, args)
  -> 真实业务对象
  <- result逐层返回给调用者
```

代理对象接收接口调用，JDK代理机制把本次接口方法封装为`method`，把实参封装为`args`并传给处理器。`target`在创建`StudentHandler`时保存；处理器输出开始记录后只委托一次，得到真实`result`，输出完成记录并原样返回。`InvocationHandler.invoke`是代理的统一入口，`Method.invoke`才负责反射执行真实业务。不能调用`method.invoke(proxy,args)`，否则调用又进入处理器并产生递归。

直接调用与代理调用最终执行相同业务方法，输入相同时业务结果相同；代理调用额外产生统一的开始、参数、完成和结果记录。场地与设备使用同一个`StudentHandler`类，但各自创建处理器实例并绑定对应的真实对象，从而复用记录逻辑且不修改业务实现。

## 运行记录

### ReflectionTask

```text
设备借用已登记:投影仪:2
累计借用:2
场地已登记:A-701:教学楼201
```

### ProxyTask

```text
开始:reserve 参数:[A-701, 教学楼201]
完成:reserve 结果:场地已登记:A-701:教学楼201
场地已登记:A-701:教学楼201
开始:borrow 参数:[投影仪, 2]
完成:borrow 结果:设备借用已登记:投影仪:2
设备借用已登记:投影仪:2
开始:getBorrowedCount 参数:[]
完成:getBorrowedCount 结果:2
累计借用:2
```

### LambdaDemo（选做）

`LambdaDemo`使用Lambda创建`InvocationHandler`，保留Object方法处理、一次真实委托、参数记录、结果记录和原样返回。它与普通`StudentHandler`的输出及业务结果一致，之后仍通过`Proxy.newProxyInstance`创建代理。
