"""实际调用命令行分析器，验证输出和退出码，生成中文运行记录。"""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

CASES = [
    ("题目正例", "program ex1; begin i:=1 end.", 0, ""),
    ("算术与一元运算", "program p; begin x:=-(a+2)*3/4+5 end.", 0, ""),
    ("分支与逻辑运算", "program p; begin if x<=10 and not y=0 or z<>1 then x:=x+1 end.", 0, ""),
    ("循环与嵌套", "PROGRAM p;\nbegin\n x:=2;\n while x>0 do begin if x>=1 then x:=x-1 end\nend.", 0, ""),
    ("题目反例", "program p;\nbegin\n  i:=1+;\nend.", 1, "第 3 行第 8 列：表达式错误"),
    ("缺少 then", "program p; begin if x>0 x:=1 end.", 1, "第 1 行第 25 列：应为 'then'"),
    ("缺少右括号", "program p; begin x:=(1+2 end.", 1, "第 1 行第 26 列：应为 ')'"),
    ("缺少句点", "program p; begin x:=1 end", 1, "第 1 行第 26 列：应为 '.'"),
    ("非法字符", "program p; begin x:=@ end.", 1, "第 1 行第 21 列：非法字符"),
    ("结束符后多余内容", "program p; begin x:=1 end. extra", 1, "第 1 行第 28 列：程序结束符之后有多余内容"),
]


def main():
    parser = Path(__file__).with_name("mini_parser.py")
    command = [sys.executable, str(parser)]
    passed = 0
    with TemporaryDirectory() as tmp:
        source = Path(tmp) / "case.mini"
        tokens = Path(tmp) / "case.tsv"
        for index, (name, sample, code, message) in enumerate(CASES, 1):
            source.write_text(sample, encoding="utf-8")
            with tokens.open("w", encoding="utf-8") as stream:
                subprocess.run(command + ["--emit-tokens", str(source)], stdout=stream, check=True)
            result = subprocess.run(command + [str(tokens)], capture_output=True, text=True, encoding="utf-8")
            if code == 0:
                ok = result.stdout.strip() == "该程序是正确的。" and not result.stderr
            else:
                ok = result.stderr.startswith(message) and not result.stdout
            ok = ok and result.returncode == code
            passed += ok
            print(f"{index:02d} {name} | {'通过' if ok else '失败'} | 退出码 {result.returncode}")
            print((result.stdout + result.stderr).strip())
    print(f"通过 {passed}/{len(CASES)} 项")
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    sys.exit(main())
