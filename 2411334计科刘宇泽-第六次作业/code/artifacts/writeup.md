Name: [刘宇泽]

## Question 1

In the following code-snippet from `Num2Bits`, it looks like `sum_of_bits`
might be a sum of products of signals, making the subsequent constraint not
rank-1. Explain why `sum_of_bits` is actually a _linear combination_ of
signals.

```
        sum_of_bits += (2 ** i) * bits[i];
```

## Answer 1

`bits[i]` 是一个信号，而 `(2 ** i)` 是编译阶段就能确定的常数系数。因此每一项 `(2 ** i) * bits[i]` 都是常数与信号的乘积，累加后仍然只是信号的线性组合，不会产生两个未知信号相乘的非线性项。

R1CS 约束允许每个因子是信号的线性组合。这里的 `sum_of_bits` 可以和输入 `in` 放在等式两侧，因此不会破坏 rank-1 约束形式。

## Question 2

Explain, in your own words, the meaning of the `<==` operator.

## Answer 2

`<==` 同时完成赋值和约束：

1. 计算右侧表达式的值，并把它赋给左侧信号，用于生成 witness。
2. 增加一条约束，强制左侧信号与右侧表达式相等。

因此 `<==` 相当于把赋值运算符 `<--` 和约束运算符 `===` 组合在一起。只使用 `<--` 时，证明者可能给信号填入不满足逻辑的值；而 `<==` 会要求所填的值必须满足对应等式。

## Question 3

Suppose you're reading a `circom` program and you see the following:

```
    signal input a;
    signal input b;
    signal input c;
    (a & 1) * b === c;
```

Explain why this is invalid.

## Answer 3

该表达式无效有两个原因：

1. R1CS 约束只支持加法、数乘和单个乘法运算，不能直接使用按位与运算符 `&`。
2. `a` 是输入信号，不能被重新赋值。

正确做法是先用 `Num2Bits` 等子电路把 `a` 分解为二进制位，再对最低位与 `b`、`c` 建立合法的算术约束。
