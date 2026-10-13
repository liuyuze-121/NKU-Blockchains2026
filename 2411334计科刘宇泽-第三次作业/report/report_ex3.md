# <center>《区块链基础及应用》实验报告</center>

# <center>Ex3</center>

<center>学院：计算机学院  &ensp;&ensp; 专业：计算机科学与技术 &ensp;&ensp;姓名：刘宇泽  &ensp;&ensp;学号：2411334</center>

# 一、项目仓库

>https://github.com/liuyuze-121/NKU-Blockchains2026.git

---

# 二、实验要求
1. 生成可通过以下两个线性方程组的解（x，y）赎回的交易：
```txt
x+y=（StudentID 前 3 位）和 x-y=（StudentID 后 4 位）
```
2. 赎回交易。赎回脚本应尽可能小。也就是说，一个有效的 scriptSig 应该是简单地将两个整数 x 和 y 发送到堆栈中。确保在 scriptPubKey 中使用了 OP_ADD 和 OP_SUB。

---

# 三、实验内容

## 1. 生成交易
**修改`ex3a.py`:**
```py
from bitcoin.core import Hash160

ex3a_redeem_script = CScript([
    OP_2DUP,
    OP_ADD,
    241,
    OP_EQUALVERIFY,
    OP_SUB,
    1335,
    OP_EQUAL,
])

ex3a_txout_scriptPubKey = CScript([
    OP_HASH160,
    Hash160(ex3a_redeem_script),
    OP_EQUAL,
])
```
>注：
>1. 为保证存在整数解，我将我的学号2411334加1，即后四位变成1335
>2. `ex3a_redeem_script` 是实际执行验证的赎回脚本。`ex3a_txout_scriptPubKey` 使用 P2SH 标准输出格式：先计算赎回脚本的 Hash160，再用 `OP_HASH160` 和 `OP_EQUAL` 写入交易输出。

![Ex3 redeemScript 栈空间变化](assets/ex3_stack_evolution.png)
![Ex3 redeemScript 栈空间变化（代入 x=788、y=-547）](assets/ex3_stack_evolution_values.png)

进入 `redeemScript` 后，栈空间的具体变化如下：


- *执行 `scriptSig`：* P2SH 会先取出最后的 `redeemScript`，并将参数 `x`、`y` 留给赎回脚本使用；进入赎回脚本时，栈顶是 `y`，当前栈为 `[y, x]`。
- *`OP_2DUP`：* 复制栈顶两个元素，为加法和减法各保留一份数据，当前栈为 `[y, x, y, x]`。
- *`OP_ADD`：* 取出原来的 `x` 和 `y` 相加，得到 `x+y` 并放回栈顶，当前栈为 `[x+y, y, x]`。
- *压入 `241`：* 将目标常量放入栈顶，用于比较，当前栈为 `[241, x+y, y, x]`。
- *`OP_EQUALVERIFY`：* 两个 `241` 相等，验证成功并移除它们，原始 `x`、`y` 得以保留，当前栈为 `[y, x]`。
- *`OP_SUB`：* 计算 `x-y`，得到 `1335`，当前栈为 `[x-y]`。
- *压入 `1335`：* 将第二个目标常量放入栈顶，当前栈为 `[1335, x-y]`。
- *`OP_EQUAL`：* 两个 `1335` 相等，栈顶留下 `True`，脚本验证成功，当前栈为 `[True]`。

**接着完成`main`函数的填写：**
```py
if __name__ == '__main__':
    ######################################################################
    amount_to_send = 0.0000098 
    txid_to_spend = (
        '4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a')
    utxo_index = 3
    ######################################################################

    response = send_from_P2PKH_transaction(
        amount_to_send, txid_to_spend, utxo_index,
        ex3a_txout_scriptPubKey)
    print(response.status_code, response.reason)
    print(response.text)
```
>tx值使用分币交易后生成的交易id`4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a`
>由于第0好输出用于Ex1的发币操作，所有utxo_index = 3即花费分币交易的第3号输出

***运行程序，得到输出结果：***
```txt
200 OK
{
  "txid": "deae7fdcdbc493d625357d682dcd56ff4ef3cf1425793eef755a65599240b926",
  "version": 1,
  "locktime": 0,
  "vin": [...],
  "vout": [...],
  "size": 189,
  "weight": 756,
  "sigops": 0,
  "fee": 21,
  "status": {...}
}

```
> 注：完整输出见 `result/ex3a_output.txt`

**查看对应交易信息：**
![](assets/ex3a.png)

由图可知，交易已成功提交到测试网，状态码为 `200 OK`，交易哈希为 `deae7fdcdbc493d625357d682dcd56ff4ef3cf1425793eef755a65599240b926`。

## 2. 赎回事务

首先,我们解得对应`x = 788`、`y = -547`
**于是我们即可填写对应函数：**
```py
txin_scriptSig = [788, -547, ex3a_redeem_script]
```

该输入解锁脚本中共有三个压栈元素：

- `788` 和 `-547` 分别对应方程组的解 `x`、`y`；
- `ex3a_redeem_script` 是完整的赎回脚本。P2SH 会先校验它的 `Hash160` 是否与上一笔交易中的锁定脚本一致，再将它取出并执行；
- 执行赎回脚本时，`x + y = 241`、`x - y = 1335`，两个条件均成立，因此该输入可以被成功解锁。

执行`send_from_custom_transaction`后，栈空间变化如图：
![](assets\ex3_stack_evolution_values.png)

**最后填写交易信息：**
```py
amount_to_send = 0.0000085
txid_to_spend = (
    'deae7fdcdbc493d625357d682dcd56ff4ef3cf1425793eef755a65599240b926')
utxo_index = 0
```

**运行程序，得到输出结果：**

```text
200 OK
{
    "txid":  "12b3fc409249f766add09266a487ddb8d89140c40daeb080b0cc0df71ca9aa8f",
    "version":  1,
    "locktime":  0,
    "vin":  [...],
    "vout":  [...],
    "size":  103,
    "weight":  412,
    "sigops":  4,
    "fee":  129,
    "status":  {...}
}

```

> 注：完整输出见 `result/ex3b_output.txt`。

**查看对应交易信息：**
![](assets/ex3b.png)

当前交易的 `txid` 为 `12b3fc409249f766add09266a487ddb8d89140c40daeb080b0cc0df71ca9aa8f`，成功完成交易。
## 3. 实验心得

通过本次实验，我进一步理解了 P2SH 的锁定与赎回流程：锁定脚本只保存赎回脚本的哈希，赎回时再由 `scriptSig` 提供 `x`、`y` 和完整的 `redeemScript`。结合栈空间变化，可以清楚地看到 `OP_2DUP`、`OP_ADD`、`OP_SUB` 和 `OP_EQUALVERIFY` 如何共同完成方程验证，也学会了根据输入与输出金额计算交易手续费。
