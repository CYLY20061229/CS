《计算智能》期末结课报告实验包

选题
任务一。基于 BiSetCover40 的双目标仓库选址，最小化建设成本与运营风险，并覆盖全部 80 个服务点。

运行
用 Python 3.12 创建环境，在解压目录运行
  python -m pip install -r requirements.txt
  python solve.py BiSetCover40.xlsx results

solve.py 直接读取课程原始工作簿，执行 NSGA-II 与 SPEA2 各 20 次。
每次实验评价 5 184 个个体，种子为 20261101 至 20261120。
源码中的分支定界程序核查全局 Pareto 前沿。重新运行时，计时随设备和负载变化。
本包 results 目录保留报告所引用的运行记录。可将命令最后一个参数改为 results_reproduced，以保留原记录。

结果文件
runs.csv             每个算法与种子的末代指标
convergence.csv      代数检查点。relative_hv 为 0 至 1 的比例
pareto_runs.csv      每个算法与种子末代的非支配目标点及代表仓库组合
pareto_exact.csv     全局 Pareto 目标前沿及每点的代表仓库组合
metadata.json        环境、数据统计、超体积参考点与精确搜索记录

每个目标点仅保留一个代表仓库组合。CSV 使用 UTF-8 BOM。
