# Lab1 启动与串口输出



## 设计材料

- [设计笔记](设计笔记.md)：启动决策、特权级切换、PMP、UART 协议和问答要点。
- [启动时序图](启动时序.svg)与[可编辑 DOT](启动时序.dot)。
- [内存布局图](内存布局.svg)与[可编辑 DOT](内存布局.dot)。

## 验证

在项目根目录运行：

```sh
make kernel/kernel
python3 check_expect.py 2024302111036
python3 lab1/verify.py
```

验证脚本会启动 QEMU 两次，比较实际串口输出与根目录的 `expect_banner.txt`，并检查异常日志。
