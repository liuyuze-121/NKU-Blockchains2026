# <center>《区块链基础及应用》实验报告</center>

# <center>Ex2</center>

<center>学院：计算机学院  &ensp;&ensp; 专业：计算机科学与技术 &ensp;&ensp;姓名：刘宇泽  &ensp;&ensp;学号：2411334</center>

# 一、项目仓库

>https://github.com/liuyuze-121/NKU-Blockchains2026.git

---

# 二、实验要求

1. 生成一个涉及四方的多签名交易，这样交易可以由第一方（银行）与另外三方（客户）中的任何一方（客户）共同赎回，而不仅仅只是客户或银行。对于这个问题，你可以假设是银行的角色，这样银行的私钥就是你的私钥，而银行的公钥就是你的公钥。使用keygen.py生成客户密钥并将它们粘贴到ex2a.py中。
2. 赎回事务并确保scriptPubKey尽可能小。可以使用任何合法的签名组合来赎回交易至faucet地址，但要确保所有组合都有效。

---

# 三、实验内容

## ex2a.py的实现

**首先运行`keygen.py`,生成三对不同的私钥和地址作为另外三方客户：**
![alt text](image.png)
**根据三个新账户的信息，完成代码段中私钥的填写：**

```python
cust1_private_key = CBitcoinSecret(
    'cPjFeQtijArVZFsvnYUrRCVgpq6SDjktt48UPyESa3BSN8i913nr')
cust1_public_key = cust1_private_key.pub
cust2_private_key = CBitcoinSecret(
    'cTH14LNVVW5JqFYu1pWewoLJsrbwnGsC92KEEZfQvHhguK4QFRy1')
cust2_public_key = cust2_private_key.pub
cust3_private_key = CBitcoinSecret(
    'cQnBKoQgyDWD9kZW8VHxKZdidxjvX42vBrccvR4sM5zrwSnWJo1i')
cust3_public_key = cust3_private_key.pub
```

**接着我们创建脚本，完成多签名交易的要求：**



```python
ex2a_redeem_script = [
    my_public_key,
    OP_CHECKSIGVERIFY,
    OP_1,
    cust1_public_key,
    cust2_public_key,
    cust3_public_key,
    OP_3,
    OP_CHECKMULTISIG
]

ex2a_txout_scriptPubKey = [
    OP_HASH160,
    Hash160(CScript(ex2a_redeem_script)),
    OP_EQUAL
]
```

锁定脚本构建流程如下：

1. 在 `ex2a_redeem_script` 中先压入银行公钥 `my_public_key`，再使用 `OP_CHECKSIGVERIFY` 强制要求银行签名有效，否则脚本立即终止。
2. 随后压入 `OP_1`、三个客户公钥和 `OP_3`，再用 `OP_CHECKMULTISIG` 构成客户侧的 `1-of-3` 多签条件，即三个客户中任意一个签名有效即可。
3. 使用 `CScript(ex2a_redeem_script)` 将上述赎回条件序列化为完整脚本，再通过 `Hash160(...)` 计算它的 HASH160 值，得到 20 字节的脚本哈希。
4. 将脚本哈希放入 `ex2a_txout_scriptPubKey`，形成 `OP_HASH160 <脚本哈希> OP_EQUAL` 的标准 P2SH 锁定脚本。
5. 交易广播后，链上输出只保存这个脚本哈希，不直接暴露完整的银行和客户公钥；实际赎回时再提供对应的 redeem script 完成哈希校验和执行。
6. 因此，该锁定脚本最终表达的规则是“银行签名必须有效，并且任意一个客户签名有效”，同时输出脚本仍是标准且较小的 P2SH 格式。

**填写自己的`bitcoin`相关信息**

```python
if __name__ == '__main__':
    ######################################################################
    # TODO: set these parameters correctly
    amount_to_send = 0.0000098 //留手续费
    txid_to_spend = (
        '4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a')
    utxo_index = 2
    ######################################################################

    response = send_from_P2PKH_transaction(
        amount_to_send, txid_to_spend, utxo_index,
        ex2a_txout_scriptPubKey)
    print(response.status_code, response.reason)
    print(response.text)
```

>tx值使用分币交易后生成的交易id`4d2f936ea607ce54a9a66081226a0440b63ce4b861859f6749ad14ab0ad6402a`
>由于第0好输出用于Ex1的发币操作，所有utxo_index = 2即花费分币交易的第2号输出!

**运行程序，得到输出结果：**

```text
200 OK
{
  "txid": "68e6234e112140691fbcc1e8b7efc2cdf72481910043ef4561bfa13a53d4e741",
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

> 注：完整输出见 `result/ex2a_output.txt`。
**查看对应交易信息：**

![alt text](image-1.png)

该图展示了 `ex2a` 交易广播后的链上信息。交易哈希为 `68e6234e112140691fbcc1e8b7efc2cdf72481910043ef4561bfa13a53d4e741`，与终端输出一致。左侧输入地址 `n2CaSMy8HL5yrBSPPCB62WiuWCN3ngEuzD` 是当前脚本中的银行地址，输入金额为 `0.00001000 tBTC`；右侧输出地址 `2NGLPD5qRHhPwXqJPcysUgqHjYdR9m9dh9y` 是本次生成的 P2SH 地址，输出金额为 `0.00000979 tBTC`。输入与输出的差额为 `0.00000021 tBTC`，即 `21` 聪，作为本次交易的手续费。

从右侧输出可以看出，`ScriptPubKey` 的类型为 `P2SH`，脚本内容为 `OP_HASH160 OP_PUSHBYTES_20 ... OP_EQUAL`，其中的 `20` 字节数据就是 `ex2a_redeem_script` 的 HASH160 值。这说明交易确实将资金锁定到了由 redeem script 控制的标准 P2SH 地址，而不是直接支付给某一个客户地址。赎回该输出时，需要提供能够满足“银行签名 + 任意一个客户签名”的赎回脚本和对应签名。

## ex2b.py的实现

`ex2b.py` 的目标是花费 `ex2a.py` 创建的 P2SH 输出。由于 2a 已经把真正的赎回条件封装在 `ex2a_redeem_script` 中，2b 对交易签名时不能直接使用外层的 `ex2a_txout_scriptPubKey` 计算签名哈希，而必须使用 `ex2a_redeem_script` 作为签名脚本。

**完成多签名脚本的解锁函数：**

```python
def multisig_scriptSig(txin, txout, txin_scriptPubKey):
    bank_sig = create_OP_CHECKSIG_signature(
        txin, txout, txin_scriptPubKey, my_private_key)
    cust1_sig = create_OP_CHECKSIG_signature(
        txin, txout, txin_scriptPubKey, cust1_private_key)
    cust2_sig = create_OP_CHECKSIG_signature(
        txin, txout, txin_scriptPubKey, cust2_private_key)
    cust3_sig = create_OP_CHECKSIG_signature(
        txin, txout, txin_scriptPubKey, cust3_private_key)

    candidate_scriptSigs = [
        [OP_0, cust1_sig, bank_sig, CScript(ex2a_redeem_script)],
        [OP_0, cust2_sig, bank_sig, CScript(ex2a_redeem_script)],
        [OP_0, cust3_sig, bank_sig, CScript(ex2a_redeem_script)]
    ]

    check_tx = CMutableTransaction([txin], [txout])
    for candidate_scriptSig in candidate_scriptSigs:
        check_tx.vin[0].scriptSig = CScript(candidate_scriptSig)
        VerifyScript(check_tx.vin[0].scriptSig,
                     CScript(ex2a_txout_scriptPubKey),
                     check_tx, 0, (SCRIPT_VERIFY_P2SH,))

    return candidate_scriptSigs[0]
```

在实际发送交易时，将 `ex2a_redeem_script` 传给签名函数用于生成签名，而将外层 `ex2a_txout_scriptPubKey` 用于 P2SH 验证：

```python
txin_scriptSig = multisig_scriptSig(txin, txout, ex2a_redeem_script)

new_tx = create_signed_transaction(txin, txout, txin_scriptPubKey,
                                   txin_scriptSig)
```

流程解析：

1. `bank_sig`、`cust1_sig`、`cust2_sig` 和 `cust3_sig` 分别由银行以及三个客户使用自己的私钥生成。
2. `candidate_scriptSigs` 分别构造三种合法组合：银行 + cust1、银行 + cust2、银行 + cust3。
3. 每组候选 `scriptSig` 都通过 `VerifyScript` 和 `SCRIPT_VERIFY_P2SH` 进行本地验证，确保三种客户组合都能通过 2a 创建的 P2SH 锁定脚本。
4. `scriptSig` 中的 `OP_0` 是 `OP_CHECKMULTISIG` 的历史占位元素；`CScript(ex2a_redeem_script)` 则是 P2SH 赎回时提供的完整赎回脚本。
5. 广播阶段返回其中一种合法组合。本次示例返回的是“银行 + cust1”的组合，但脚本本身对 cust2 和 cust3 同样有效。

这里没有把三个客户签名同时放进最终广播的 `scriptSig`。原因是一次 UTXO 只能被花费一次，而最终 `scriptSig` 只需要提供银行签名和任意一个客户签名；多余的签名还可能影响交易的标准性。因此采用“本地验证三种合法组合，广播时选择其中一种”的方式。



**填写交易参数：**

```python
amount_to_send = 0.00000900
txid_to_spend = (
    '68e6234e112140691fbcc1e8b7efc2cdf72481910043ef4561bfa13a53d4e741')
utxo_index = 0
```

2a 交易在索引 `0` 上创建了金额为 `979 satoshi` 的 P2SH 输出。2b 发送 `900 satoshi` 到 faucet 地址，剩余 `79 satoshi` 作为交易手续费：
>txid_to_spend使用上一次交易的哈希值



**运行程序，得到输出结果：**

```text
200 OK
{
  "txid": "d38ecc944f075c2869ad62bb1c787717d2b81db10d8c8909cfb8c051c464f35f",
  "version": 1,
  "locktime": 0,
  "vin": [...],
  "vout": [...],
  "size": 374,
  "weight": 1496,
  "sigops": 20,
  "fee": 79,
  "status": {
    "confirmed": false
  }
}
```

> 注：完整输出见 `result/ex2b_output.txt`。

**查看交易信息：**
![alt text](image-2.png)

发现该笔交易从客户账户成功发送到老师账户。

# 实验心得

通过本次实验，我进一步理解了比特币脚本和 P2SH 的工作方式。实现“银行 + 任意一个客户”时，不能简单使用普通多签，而是先用 `OP_CHECKSIGVERIFY` 强制验证银行签名，再通过客户侧的 `1-of-3` 多签验证任意一个客户签名。因此交易最少需要两个签名，而不是一个签名。

在实现 2b 时，我认识到 P2SH 签名必须基于 `redeem_script` 计算，外层 `scriptPubKey` 只保存脚本哈希。实际广播前还应分别验证银行与三个客户的三种合法组合，确保任意一个客户都能完成赎回。


