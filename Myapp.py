from fractions import Fraction
import random
import argparse
import sys
from typing import List, Tuple, Set

# ---------- 表达式节点定义 ----------
class Num:
    """数字节点，表示一个自然数或分数"""
    def __init__(self, value: Fraction):
        self.value = value  # Fraction 类型，支持分数精确运算

class Op:
    """运算符节点，包含操作符、左子树、右子树"""
    def __init__(self, op: str, left, right):
        self.op = op  # '+', '-', '*', '/'
        self.left = left
        self.right = right


# ---------- 工具函数 ----------
def frac_to_output(f: Fraction) -> str:
    """
    将 Fraction 类型格式化为题目输出要求：
    - 整数：3
    - 真分数：3/5
    - 带分数：2'3/8
    """
    if f.denominator == 1:
        return str(f.numerator)
    if abs(f) < 1:
        return f"{abs(f.numerator)}/{f.denominator}"
    whole = abs(f.numerator) // f.denominator
    rem = abs(f.numerator) % f.denominator
    return f"{whole}'{rem}/{f.denominator}"


def eval_expr(node) -> Fraction:
    """递归计算表达式值"""
    if isinstance(node, Num):
        return node.value
    L = eval_expr(node.left)
    R = eval_expr(node.right)
    if node.op == '+':
        return L + R
    if node.op == '-':
        return L - R
    if node.op == '*':
        return L * R
    if node.op == '/':
        return L / R
    raise ValueError("未知运算符")


def expr_to_string(node) -> str:
    """将表达式树转换为题目字符串（带括号与空格）"""
    if isinstance(node, Num):
        return frac_to_output(node.value)
    left = expr_to_string(node.left)
    right = expr_to_string(node.right)
    return f"({left} {node.op} {right})"


def canonical_str(node) -> str:
    """生成表达式的规范化字符串，用于判断重复（对 + 与 * 的左右子树排序）"""
    if isinstance(node, Num):
        return frac_to_output(node.value)
    left_s = canonical_str(node.left)
    right_s = canonical_str(node.right)
    if node.op in ('+', '*'):
        a, b = sorted([left_s, right_s])
        return f"({a}{node.op}{b})"
    else:
        return f"({left_s}{node.op}{right_s})"


# ---------- 随机数生成 ----------
def random_number_within(r: int) -> Fraction:
    """
    生成一个范围内的数：
    - 自然数：0 ~ r-1
    - 真分数：分母 ≤ r
    - 带分数：部分概率生成
    """
    choice = random.random()
    if r <= 2:
        return Fraction(random.randint(0, max(0, r-1)), 1)
    if choice < 0.5:
        return Fraction(random.randint(0, max(0, r-1)), 1)
    else:
        denom = random.randint(2, r)
        num = random.randint(1, denom-1)
        frac = Fraction(num, denom)
        if random.random() < 0.25:
            whole = random.randint(1, max(1, r-1))
            return Fraction(whole * frac.denominator + frac.numerator, frac.denominator)
        else:
            return frac


# ---------- 表达式生成 ----------
OPS = ['+', '-', '*', '/']

def valid_node_constraints(op: str, left_val: Fraction, right_val: Fraction) -> bool:
    """检查子表达式合法性：
    - 减法：左 >= 右
    - 除法：结果为真分数 (0 < 商 < 1)
    """
    if op == '-':
        return left_val >= right_val
    if op == '/':
        if right_val == 0:
            return False
        res = left_val / right_val
        return res > 0 and abs(res) < 1 and res.numerator < res.denominator
    return True


def build_random_expr(max_ops: int, r: int):
    """递归构建随机表达式树（最多3个运算符）"""

    if max_ops == 0:
        return Num(random_number_within(r))

    total_ops = random.randint(1, max_ops)

    def build_with_ops(ops_left):
        if ops_left == 0:
            return Num(random_number_within(r))
        op = random.choice(OPS)
        left_ops = random.randint(0, ops_left - 1)
        right_ops = ops_left - 1 - left_ops
        left = build_with_ops(left_ops)
        right = build_with_ops(right_ops)

        for _ in range(10):
            try:
                lval = eval_expr(left)
                rval = eval_expr(right)
            except Exception:
                return None
            if valid_node_constraints(op, lval, rval):
                return Op(op, left, right)
            # 若不满足要求，尝试重新生成叶子节点
            if isinstance(left, Num):
                left = Num(random_number_within(r))
            if isinstance(right, Num):
                right = Num(random_number_within(r))
        return None

    for _ in range(30):
        node = build_with_ops(total_ops)
        if node:
            return node
    return None


# ---------- 主生成函数 ----------
def generate_exercises(n: int, r: int, max_ops_allowed: int = 3, max_attempts: int = 20000) -> List[Tuple[str, str]]:
    """生成 n 道不重复的题目与答案"""
    seen: Set[str] = set()
    res = []
    attempts = 0
    while len(res) < n and attempts < max_attempts:
        attempts += 1
        ops_count = random.randint(1, max_ops_allowed)
        expr = build_random_expr(ops_count, r)
        if expr is None:
            continue
        try:
            val = eval_expr(expr)
        except Exception:
            continue
        c = canonical_str(expr)
        if c in seen:
            continue
        seen.add(c)
        exercise_text = expr_to_string(expr) + " ="
        answer_text = frac_to_output(val)
        res.append((exercise_text, answer_text))

    if len(res) < n:
        raise RuntimeError(f"无法在 {max_attempts} 次内生成 {n} 道唯一题目。")

    return res


# ---------- 文件写入与判分 ----------
def write_exercises_and_answers(ex_list: List[Tuple[str, str]], exercises_file="Exercises.txt", answers_file="Answers.txt"):
    """将题目与答案分别写入文件"""
    with open(exercises_file, "w", encoding="utf-8") as fe:
        for item, _ in ex_list:
            fe.write(item + "\n")
    with open(answers_file, "w", encoding="utf-8") as fa:
        for _, ans in ex_list:
            fa.write(ans + "\n")

import re
from fractions import Fraction

# -----------------------------
# 解析数字（整数、真分数、带分数）
# -----------------------------
def parse_number_token(s: str) -> Fraction:
    s = s.strip()
    if "'" in s:  # 带分数 a'b/c
        whole, frac = s.split("'")
        num, den = frac.split("/")
        return Fraction(int(whole) * int(den) + int(num), int(den))
    elif "/" in s:  # 真分数 a/b
        num, den = s.split("/")
        return Fraction(int(num), int(den))
    else:  # 整数
        return Fraction(int(s), 1)

# -----------------------------
# Tokenize 表达式
# -----------------------------
token_pattern = re.compile(r"\d+'[0-9]+/[0-9]+|\d+/\d+|\d+|[()+\-*/]")

def tokenize(expr: str):
    expr = expr.replace(" ", "")
    tokens = token_pattern.findall(expr)
    return tokens

# -----------------------------
# 递归下降解析 AST
# -----------------------------
def parse_tokens(tokens):
    # 实现基于运算符优先级的解析
    # expr -> term ((+|-) term)*
    # term -> factor ((*|/) factor)*
    # factor -> number | '(' expr ')'

    tokens = tokens[::-1]  # 反转方便用 pop() 取第一个

    def parse_expr():
        node = parse_term()
        while tokens and tokens[-1] in ("+", "-"):
            op = tokens.pop()
            right = parse_term()
            node = (op, node, right)
        return node

    def parse_term():
        node = parse_factor()
        while tokens and tokens[-1] in ("*", "/"):
            op = tokens.pop()
            right = parse_factor()
            node = (op, node, right)
        return node

    def parse_factor():
        tok = tokens.pop()
        if tok == "(":
            node = parse_expr()
            if not tokens or tokens.pop() != ")":
                raise ValueError("括号不匹配")
            return node
        else:
            return parse_number_token(tok)

    ast = parse_expr()
    if tokens:
        raise ValueError(f"多余的 token: {tokens[::-1]}")
    return ast

# -----------------------------
# 计算 AST
# -----------------------------
def eval_expr(node):
    if isinstance(node, Num):
        return node.value  # 直接返回数值
    elif isinstance(node, Op):
        lval = eval_expr(node.left)
        rval = eval_expr(node.right)
        if node.op == '+': return lval + rval
        if node.op == '-': return lval - rval
        if node.op == '*': return lval * rval
        if node.op == '/': return lval / rval
        raise ValueError(f"未知运算符 {node.op}")
    else:
        raise TypeError(f"未知节点类型 {type(node)}")

def eval_expr_g(node):
    if isinstance(node, Fraction):
        return node
    op, left, right = node
    lval = eval_expr_g(left)
    rval = eval_expr_g(right)
    if op == "+": return lval + rval
    if op == "-": return lval - rval
    if op == "*": return lval * rval
    if op == "/": return lval / rval
    raise ValueError(f"未知运算符 {op}")

# -----------------------------
# 解析学生答案
# -----------------------------
def parse_answer_to_fraction(ans: str) -> Fraction:
    return parse_number_token(ans.strip())

# -----------------------------
# 判分模块
# -----------------------------
def grade(exfile: str, ansfile: str, outfile="Grade.txt"):
    with open(exfile, "r", encoding="utf-8-sig") as fe:
        exs = [l.strip() for l in fe if l.strip()]
    with open(ansfile, "r", encoding="utf-8-sig") as fa:
        ans = [l.strip() for l in fa if l.strip()]

    correct, wrong = [], []

    for i, ex in enumerate(exs):
        qno = i + 1
        ex_clean = ex.rstrip("= ").strip()
        try:
            tokens = tokenize(ex_clean)
            node = parse_tokens(tokens)
            std_frac = eval_expr_g(node)
        except Exception as e:
            wrong.append(qno)
            print(f"题目解析错误 {qno}: {ex_clean}, 错误信息: {e}")
            continue

        if i >= len(ans):
            wrong.append(qno)
            print(f"题目 {qno} 学生答案缺失")
            continue

        stu_ans = ans[i]
        try:
            stu_frac = parse_answer_to_fraction(stu_ans)
            if stu_frac == std_frac:
                correct.append(qno)
            else:
                wrong.append(qno)
                print(f"题目 {qno} 错误: 标准 {std_frac}, 学生 {stu_frac}")
        except Exception as e:
            wrong.append(qno)
            print(f"题目 {qno} 学生答案解析错误 {stu_ans}, 错误信息: {e}")

    with open(outfile, "w", encoding="utf-8") as fo:
        fo.write(f"Correct: {len(correct)} ({', '.join(map(str, correct))})\n\n")
        fo.write(f"Wrong: {len(wrong)} ({', '.join(map(str, wrong))})\n")
    print(f"判分完成，正确 {len(correct)}，错误 {len(wrong)}")






# ---------- 命令行主程序 ----------
def main_cli(argv=None):
    parser = argparse.ArgumentParser(description="自动生成小学四则运算题目或判分")
    parser.add_argument("-n", type=int, help="生成题目数量")
    parser.add_argument("-r", type=int, help="数值范围（必填参数）")
    parser.add_argument("-e", type=str, help="题目文件路径（判分模式）")
    parser.add_argument("-a", type=str, help="答案文件路径（判分模式）")
    args = parser.parse_args(argv)

    if args.e and args.a:
        grade(args.e, args.a)
        return

    if args.n is None:
        print("错误：生成模式必须指定 -n 参数。")
        return
    if args.r is None:
        print("错误：生成模式必须指定 -r 参数。")
        return
    if args.n <= 0 or args.n > 10000:
        print("错误：-n 必须在 1~10000 之间。")
        return
    if args.r < 1:
        print("错误：-r 必须 ≥ 1。")
        return

    exercises = generate_exercises(args.n, args.r)
    write_exercises_and_answers(exercises)
    print(f"成功生成 {args.n} 道题目，结果已写入 Exercises.txt 与 Answers.txt。")


# ---------- 示例运行 ----------
if __name__ == "__main__":
    random.seed(100086)
    # demo_ex = generate_exercises(10, 10)
    # write_exercises_and_answers(demo_ex)
    # print("示例输出（前10题）：\n")
    # for i, (q, a) in enumerate(demo_ex, start=1):
    #     print(f"{i}. {q}    {a}")
    main_cli()

