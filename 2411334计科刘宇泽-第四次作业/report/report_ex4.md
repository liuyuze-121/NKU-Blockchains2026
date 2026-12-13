# <center>《区块链基础及应用》实验报告</center>

# <center>Ex4</center>

<center>学院：计算机学院  &ensp;&ensp; 专业：计算机科学与技术 &ensp;&ensp;姓名：刘宇泽  &ensp;&ensp;学号：2411334</center>

# 一、项目仓库

>https://github.com/liuyuze-121/NKU-Blockchains2026.git

---

# 二、实验要求

- 理解并实现 BTC Testnet3 与 BCY Testnet 之间的跨链原子交换。
- 掌握基于秘密 x、哈希值 H(x) 和锁定时间的无信任交易设计。
- 完善交换脚本，使收款方可凭秘密 x 和自身签名领取资产，发送方与收款方也可共同签名完成超时退款。
- 在不广播交易的情况下进行本地验证，分别测试成功交换和超时退款两条路径。

---

# 三、实验内容

## 1. BTC 测试密钥生成

运行 `keygen.py` 两次，分别生成 Alice 和 Bob 的 BTC Testnet3 私钥及对应地址：

```powershell
python keygen.py
python keygen.py
```

![BTC 测试密钥生成结果](../result/ex4_btc_keys.png)

将两次输出中的私钥分别填入 `keys.py` 的 BTC 部分：

```python
alice_secret_key_BTC = CBitcoinSecret(
    'cTGir58TvXrDYzJr29uxNHMsmHFVTz2vpAUeUXzBTi1qJmbLgyJ9')

bob_secret_key_BTC = CBitcoinSecret(
    'cW6PszuqWKF53ss6MC19BdWacL3AmjQkZHfUmL1SaXvVtEpVD9bQ')
```

本次生成的两个 BTC Testnet3 密钥及地址如下：

- Alice 私钥：`cTGir58TvXrDYzJr29uxNHMsmHFVTz2vpAUeUXzBTi1qJmbLgyJ9`
- Alice 地址：`mkaBxaSHtCL3K31udLJ2Yeb3TYm3ADs1rA`
- Bob 私钥：`cW6PszuqWKF53ss6MC19BdWacL3AmjQkZHfUmL1SaXvVtEpVD9bQ`
- Bob 地址：`mfxGpcAV151LiScTcXMcgUJTQwDwyV6fkj`

地址以 `m` 开头，符合 Bitcoin Testnet3 地址格式。此时 `keys.py` 中的 BCY 密钥仍为占位符，待后续生成 BCY 密钥后再统一导入检查。

## 2. Alice BTC 测试币领取

在 Bitcoin Testnet3 faucet 页面中填写 Alice 的 BTC 地址并领取测试币：

```text
mkaBxaSHtCL3K31udLJ2Yeb3TYm3ADs1rA
```

![Alice BTC 测试币领取结果](../result/ex4_alice_btc_faucet.png)

faucet 页面显示成功向 Alice 地址发送 `0.00181474 BTC`，交易哈希为：

```text
d4142ac59691ff8b15d881111a55cdc6622aec52bdbcf83170f32911667833b8
```

该交易将作为后续 `split_test_coins.py` 的待花费交易。运行分币程序前还需要查询确认数，并确定 Alice 地址对应的 UTXO 输出索引。

## 3. BlockCypher API token

注册并确认 BlockCypher 账户后，在账户的 Tokens 页面创建 API token：

```text
b1cf73e14ad94891b749845b153965cf
```

![BlockCypher API token](<../result/ex4_blockcypher_token.png>)

该 token 用于创建 Alice、Bob 的 BCY Testnet 地址，以及后续领取 BCY 测试币和广播 BCY 交易。

## 4. BCY 测试密钥生成与配置

使用环境变量中的 BlockCypher token 调用 BCY Testnet 地址创建接口两次：

```powershell
curl.exe -4 -X POST "https://api.blockcypher.com/v1/bcy/test/addrs?token=$env:BLOCKCYPHER_TOKEN"
curl.exe -4 -X POST "https://api.blockcypher.com/v1/bcy/test/addrs?token=$env:BLOCKCYPHER_TOKEN"
```

![BCY 测试密钥生成结果](../result/ex4_bcy_keys.png)

第一次调用为 Alice 生成密钥，接口返回：

```json
{
  "private": "79660f047a0eb2aa037ecbba8f6832aca0bdeee90bf671e9ff8f63d20220faea",
  "public": "02be82f0200b5114b05bdbd3fe34ee9bd589fdd5a77ae339267665c05e379e92b9",
  "address": "CERZyTTJumcbKW4oHouRKe95VutdYhXadY",
  "wif": "BsQ1m5YyWsmANxY848N2baYbn5FDvBPKGfwXYTJr2WFWEiLU9Vgp"
}
```

第二次调用为 Bob 生成密钥，接口返回：

```json
{
  "private": "6fa71f47bceac5322e820c8026e00ee66fe7679abed51099bce8a1b0d2bbadae",
  "public": "033afc03a4c43699c027063872fcaa464aa2ba65c26df9712c444d1aebe8c4fdf4",
  "address": "CFPBM2G9ccjdhdrRsnQx4EwcMQokhBDV8M",
  "wif": "Bs54yGwTaiFGbRw5Q72jGrGUdoJcXsS1rn3Jcq9VMMb3tVDrXBpk"
}
```

将两次返回的 `private` 十六进制私钥填入 `keys.py`：

```python
alice_secret_key_BCY = CBitcoinSecret.from_secret_bytes(
    x('79660f047a0eb2aa037ecbba8f6832aca0bdeee90bf671e9ff8f63d20220faea'))

bob_secret_key_BCY = CBitcoinSecret.from_secret_bytes(
    x('6fa71f47bceac5322e820c8026e00ee66fe7679abed51099bce8a1b0d2bbadae'))
```

BlockCypher 返回的地址分别以 `CER` 和 `CFP` 开头。由于 `keys.py` 使用 Bitcoin Testnet 参数生成地址，程序内部显示的 BCY 地址前缀可能不同，但二者编码的公钥哈希一致，使用的仍然是同一对公私钥。

填写完成后运行地址检查：

```powershell
python -c "import keys; print('Alice BTC:', keys.alice_address_BTC); print('Bob BTC:', keys.bob_address_BTC); print('Alice BCY:', keys.alice_address_BCY); print('Bob BCY:', keys.bob_address_BCY)"
```

![四个测试地址检查结果](../result/ex4_keys_check.png)

程序输出的四个地址如下：

- Alice BTC：`mkaBxaSHtCL3K31udLJ2Yeb3TYm3ADs1rA`
- Bob BTC：`mfxGpcAV151LiScTcXMcgUJTQwDwyV6fkj`
- Alice BCY：`n3FEgaVWYvYC1un5M3tC4B1ANHXsCX2xnR`
- Bob BCY：`n3mr49JMFmfEQ3Zhw2PinmohDnSzTPkHxz`

其中 BCY 程序地址以 `n3` 开头，而 BlockCypher 接口地址以 `C` 开头。前缀差异只来自网络版本字节，地址中的公钥哈希相同。

## 5. Bob BCY 测试币领取

在 Windows PowerShell 中通过 `curl.exe` 直接传递 JSON 时，内层双引号会被参数解析处理，导致请求体不是合法 JSON。因此改用 `Invoke-RestMethod` 发送 faucet 请求：

```powershell
$body = @{
    address = "CFPBM2G9ccjdhdrRsnQx4EwcMQokhBDV8M"
    amount = 1000000
} | ConvertTo-Json -Compress

$response = Invoke-RestMethod -Method Post `
    -Uri "https://api.blockcypher.com/v1/bcy/test/faucet?token=b1cf73e14ad94891b749845b153965cf" `
    -ContentType "application/json" `
    -Body $body

$response | ConvertTo-Json
```

![Bob BCY 测试币领取结果](../result/ex4_bob_bcy_faucet.png)

faucet 返回的交易引用为：

```text
04ff1525afa27cb6d0578baea2e060ce448bd1e0b5b6a298f904aef7079833ff
```

本次向 Bob 的 BCY 地址领取 `1000000` 个最小单位，即 `0.01 BCY`。该交易将作为后续 BCY 分币操作的输入。

## 6. 链上确认与 UTXO 查询

课程指导书提供的 `live.blockcypher.com` 网页当前无法连接，并且 BlockCypher 的 BTC Testnet3 数据停留在高度 `4997970`，无法查到本次 Alice 的 BTC faucet 交易。因此 BTC 部分改用 `mempool.space/testnet` 查询，BCY 部分继续使用 BlockCypher API。

BTC 当前高度页面显示的高度为 `5303813`：

![BTC 当前区块高度](../result/ex4_btc_height.png)

Alice 的 BTC faucet 交易位于区块 `5303805`，查询时已有 `9` 个确认。交易输出包括：

- 输出索引 `0`：`181474` 聪，发送到 Alice 地址 `mkaBxaSHtCL3K31udLJ2Yeb3TYm3ADs1rA`
- 输出索引 `1`：`749965990` 聪，为 faucet 的找零输出

![Alice BTC faucet 交易查询结果](../result/ex4_btc_faucet_tx.png)

BCY 当前区块高度为 `2630121`：

![BCY 当前区块高度](../result/ex4_bcy_height.png)

Bob 的 BCY faucet 交易哈希为 `04ff1525afa27cb6d0578baea2e060ce448bd1e0b5b6a298f904aef7079833ff`，位于区块 `2630112`，查询时已有 `11` 个确认。交易输出包括：

- 输出索引 `0`：`1000000` 个最小单位，发送到 Bob 地址 `CFPBM2G9ccjdhdrRsnQx4EwcMQokhBDV8M`
- 输出索引 `1`：`210703` 个最小单位，为 faucet 的找零输出

![Bob BCY faucet 交易查询结果](../result/ex4_bcy_faucet_tx.png)

两条链中用于后续分币的 UTXO 均为索引 `0`。

## 7. BTC 分币

使用 Alice 的 BTC 私钥和 faucet 交易中的 UTXO 配置 `split_test_coins.py`：

```python
my_private_key = CBitcoinSecret(
    'cTGir58TvXrDYzJr29uxNHMsmHFVTz2vpAUeUXzBTi1qJmbLgyJ9')

amount_to_send = 0.0018
txid_to_spend = (
    'd4142ac59691ff8b15d881111a55cdc6622aec52bdbcf83170f32911667833b8')
utxo_index = 0
n = 10
network = 'btc-test3'
```

`split_coins` 会创建一个输入和十个金额相同的输出，每个输出金额为 `amount_to_send / n`，即 `0.00018 BTC`。输入总额为 `0.00181474 BTC`，输出总额为 `0.0018 BTC`，两者差额 `0.00001474 BTC` 作为矿工手续费。交易组装后先用 `VerifyScript` 验证 Alice 对输入的签名，再广播到 BTC Testnet。

运行 `python split_test_coins.py` 后返回 `200 OK`，BTC 分币交易成功广播：

```text
632944895ad176bf5b05e1d1a0d5278b85b02ce1e5f425f734b030ce84f2c100
```

该交易花费 Alice faucet 交易中的索引 `0` 输出，输入金额为 `181474` 聪。交易创建了 10 个相同的 P2PKH 输出，每个输出 `18000` 聪，合计 `180000` 聪；实际手续费为 `1474` 聪。广播时交易处于未确认状态。完整关键结果见 `result/ex4_split_btc_output.txt`。

![BTC 分币交易 mempool 查询结果](../result/ex4_btc_split_query.png)

在 mempool 网页中可以看到该交易已有 `1` 个确认，输入金额为 `181474 tsats`，十个输出均为 `18000 tsats`，手续费为 `1474` 聪，与程序输出一致。后续 API 复核显示交易已打包到区块 `5303814`。

## 8. BCY 分币

完成 BTC 分币后，将 `split_test_coins.py` 改为使用 Bob 的 BCY 私钥和 BCY faucet 交易：

```python
my_private_key = CBitcoinSecret.from_secret_bytes(
    x('6fa71f47bceac5322e820c8026e00ee66fe7679abed51099bce8a1b0d2bbadae'))

amount_to_send = 0.008
txid_to_spend = (
    '04ff1525afa27cb6d0578baea2e060ce448bd1e0b5b6a298f904aef7079833ff')
utxo_index = 0
n = 10
network = 'bcy-test'
```

BCY faucet 交易的输入金额为 `1000000` 个最小单位。本次保留 `0.008 BCY` 作为十个输出，即每个输出 `0.0008 BCY`（`80000` 个最小单位），其余 `0.002 BCY` 作为 BCY 网络手续费。由于 `network` 设置为 `bcy-test`，交易签名验证通过后将通过 BlockCypher 的 BCY Testnet 广播接口提交。

运行 `python split_test_coins.py` 后返回 `201 Created`，BCY 分币交易成功广播：

```text
e5233dd705d0ba7e558e12dec924e970384d0ee91dfadf87f5521723141f19da
```

该交易花费 Bob faucet 交易中的索引 `0` 输出，输入金额为 `1000000` 个最小单位。交易创建了 10 个相同的输出，每个输出 `80000` 个最小单位，总计 `800000` 个最小单位；差额 `200000` 个最小单位作为 BCY 网络手续费。交易大小为 `497` 字节。广播时确认数为 `0`，后续查询显示已打包到区块 `2630134`，确认数为 `12`。完整关键结果见 `result/ex4_split_bcy_output.txt`。

## 9. swap.py 参数配置

完成 BTC、BCY 分币后，选取两笔分币交易中的索引 `0` 输出作为后续原子交换的输入，并填写 `swap.py` 的交易参数：

```python
alice_txid_to_spend = "632944895ad176bf5b05e1d1a0d5278b85b02ce1e5f425f734b030ce84f2c100"
alice_utxo_index = 0
alice_amount_to_send = 0.00018

bob_txid_to_spend = "e5233dd705d0ba7e558e12dec924e970384d0ee91dfadf87f5521723141f19da"
bob_utxo_index = 0
bob_amount_to_send = 0.0008

btc_test3_chain_height = 5303813
bcy_test_chain_height = 2630121

alice_locktime = 5
bob_locktime = 3

tx_fee = 0.000005
broadcast_transactions = False
```

Alice 和 Bob 的交换输入分别为 BTC 分币交易的 `0.00018 BTC` 输出和 BCY 分币交易的 `0.0008 BCY` 输出。交易手续费由原来的 `0.001` 调整为 `0.000005`，避免在创建锁定交易和退款交易时扣费超过单个 UTXO 的金额。`alice_locktime` 大于 `bob_locktime`，用于保证 Bob 的退款窗口先结束，再给 Alice 留出完成兑换和退款的时间。

## 10. 交换脚本实现

`swap_scripts.py` 中的锁定脚本包含两条互斥的解锁路径：

```python
def coinExchangeScript(public_key_sender, public_key_recipient, hash_of_secret):
    return [
        OP_IF,
            OP_HASH160,
            hash_of_secret,
            OP_EQUALVERIFY,
            public_key_recipient,
            OP_CHECKSIG,
        OP_ELSE,
            OP_2,
            public_key_recipient,
            public_key_sender,
            OP_2,
            OP_CHECKMULTISIG,
        OP_ENDIF,
    ]
```

第一条路径用于收款方凭秘密赎回资产：

```python
def coinExchangeScriptSig1(sig_recipient, secret):
    return [
        sig_recipient,
        secret,
        OP_1,
    ]
```

执行时，`OP_1` 使脚本进入真分支。`OP_HASH160` 计算秘密的哈希，`OP_EQUALVERIFY` 将其与交易中预先写入的 `hash_of_secret` 比较；哈希匹配后，再用收款方公钥和签名执行 `OP_CHECKSIG`。

第二条路径用于双方取消交换并退款：

```python
def coinExchangeScriptSig2(sig_sender, sig_recipient):
    return [
        OP_0,
        sig_recipient,
        sig_sender,
        OP_0,
    ]
```

最后一个 `OP_0` 使脚本进入假分支，前面的 `OP_0` 是 `OP_CHECKMULTISIG` 的历史占位元素。随后 `OP_2 <收款方公钥> <发送方公钥> OP_2 OP_CHECKMULTISIG` 要求双方签名同时有效。

脚本本身不直接判断区块高度；退款条件由 `swap.py` 创建的带 `nLockTime` 的退款交易实现。双方必须先互相预签退款交易，之后广播锁定交易；若收款方没有使用秘密赎回，发送方才能在锁定期结束后提交已经获得双方签名的退款交易。

## 11. 本地验证：退款路径

设置 `broadcast_transactions=False`、`alice_redeems=False` 后运行 `swap.py`：

```powershell
python swap.py
```

![退款路径本地验证结果](../result/ex4_redeem_false.png)

程序输出：

```text
Alice swap tx (BTC) created successfully!
Bob swap tx (BCY) created successfully!
Bob return coins (BCY) tx created successfully!
Alice return coins tx (BTC) created successfully!
```

前两行说明 Alice 和 Bob 的锁定交易均已成功构造并通过输入脚本验证；后两行说明双方预签名的退款交易也分别通过 `VerifyScript`。此时 `alice_redeems=False`，程序不会使用秘密赎回，而是走双方签名的退款分支。由于没有广播交易，本步骤不会产生新的链上 txid。

## 12. 本地验证：成功交换路径

保持 `broadcast_transactions=False`，将 `alice_redeems` 改为 `True` 后再次运行 `swap.py`：

```powershell
python swap.py
```

![成功交换路径本地验证结果](../result/ex4_redeem_true.png)

程序输出：

```text
Alice swap tx (BTC) created successfully!
Bob swap tx (BCY) created successfully!
Alice redeem from swap tx (BCY) created successfully!
Bob redeem from swap tx (BTC) created successfully!
```

该结果说明 Alice 使用秘密 x、自身签名和 `OP_1` 进入哈希锁定分支，成功解锁 Bob 锁定的 BCY；秘密 x 会随解锁脚本公开。随后 Bob 使用同一秘密 x 和自身签名解锁 Alice 锁定的 BTC。四条消息均来自本地 `VerifyScript`，且没有实际广播交易。

## 13. 跨链原子交换设计文档

### 13.1 代码内容与脚本工作原理

Alice 生成秘密值 x，并公开其 HASH160 值 H(x)。双方分别在 BTC 和 BCY 上创建由同一个 H(x) 控制的锁定交易。

`coinExchangeScript` 通过 `OP_IF` 和 `OP_ELSE` 提供两条互斥路径：真分支使用 H(x)、收款方公钥和签名完成秘密赎回；假分支使用收款方公钥与发送方公钥执行 2-of-2 多签退款。

`coinExchangeScriptSig1` 提供收款方签名、秘密 x 和 `OP_1`。脚本先进入真分支，再用 `OP_HASH160` 和 `OP_EQUALVERIFY` 检查秘密的哈希，最后用收款方签名完成 `OP_CHECKSIG`。

`coinExchangeScriptSig2` 提供多签占位 `OP_0`、收款方签名、发送方签名和进入假分支的 `OP_0`。多签分支要求双方签名同时有效。

脚本本身不判断时间。退款交易在 `swap.py` 中使用 `nLockTime` 设置生效高度，并由双方提前签名；只有达到指定高度后，退款交易才能进入区块链。

### 13.2 Alice 的资金安全与 1-of-2 多签问题

Alice 创建 BTC 锁定交易和带超时高度的 BTC 退款交易。她在广播锁定交易前先让 Bob 签署退款交易：

- Bob 拒绝签署退款交易时，Alice 不广播锁定交易，BTC 仍由 Alice 控制。
- Bob 签署退款交易后，Alice 已持有 Bob 的退款签名。Bob 未在期限内赎回时，Alice 在超时后提交双方签名的退款交易取回 BTC。

简单的 1-of-2 多签不能解决该问题。1-of-2 允许任意一方单独花费锁定资产，Bob 可以在未完成 BCY 交换时直接取走 Alice 的 BTC，两条链之间不存在秘密值绑定和原子关联。

### 13.3 交易顺序与设计原理

1. Alice 生成秘密 x 并计算 H(x)。
2. Alice 创建 BTC 锁定交易和带 `alice_locktime` 的 BTC 退款交易。
3. Bob 签署 Alice 的 BTC 退款交易。
4. Bob 签署后，Alice 广播 BTC 锁定交易。
5. Bob 使用相同的 H(x) 创建 BCY 锁定交易，并创建带 `bob_locktime` 的 BCY 退款交易。
6. Alice 签署 Bob 的 BCY 退款交易。
7. Alice 签署后，Bob 广播 BCY 锁定交易。
8. Alice 使用秘密 x 和自身签名赎回 BCY，x 随解锁脚本公开。
9. Bob 从链上取得 x，使用 x 和自身签名赎回 BTC。

核心设计原理是：哈希值绑定两条链上的交换；双方签名防止任意一方单方面取款；逐步广播保证只有取得对方退款签名后才锁定资产；`alice_locktime` 大于 `bob_locktime`，确保 Bob 的 BCY 退款窗口先结束，同时给 Alice 留出更长的 BTC 退款窗口。

### 13.4 成功与失败时的资产流转

成功交换时，Alice 先锁定 BTC，Bob 再锁定 BCY；Alice 提交秘密 x 和签名，BCY 从 Bob 的锁定交易流向 Alice；x 公开后，Bob 提交 x 和签名，BTC 从 Alice 的锁定交易流向 Bob。

失败交换时，Bob 不签署退款交易或不锁定 BCY，Alice 不广播 BTC 锁定交易，或超时后通过双方预签名退款交易取回 BTC；Alice 不使用秘密 x 赎回 BCY，Bob 在较短锁定时间到期后取回 BCY，Alice 在较长锁定时间到期后取回 BTC。

### 13.5 链上交易汇总

当前实验实际广播并可查询的交易共有四笔：

1. Alice BTC faucet 交易：`d4142ac59691ff8b15d881111a55cdc6622aec52bdbcf83170f32911667833b8`，确认于 BTC 区块 `5303805`，查询截图见 `result/ex4_btc_faucet_tx.png`。
2. Bob BCY faucet 交易：`04ff1525afa27cb6d0578baea2e060ce448bd1e0b5b6a298f904aef7079833ff`，确认于 BCY 区块 `2630112`，查询截图见 `result/ex4_bcy_faucet_tx.png`。
3. BTC 分币交易：`632944895ad176bf5b05e1d1a0d5278b85b02ce1e5f425f734b030ce84f2c100`，确认于 BTC 区块 `5303814`，mempool 查询截图见 `result/ex4_btc_split_query.png`。
4. BCY 分币交易：`e5233dd705d0ba7e558e12dec924e970384d0ee91dfadf87f5521723141f19da`，确认于 BCY 区块 `2630134`，查询时确认数为 `12`，结果见 `result/ex4_split_bcy_output.txt`。

本实验设置 `broadcast_transactions=False`，因此 Alice/Bob 的交换交易和赎回/退款交易只在本地构造和验证，没有产生新的链上 txid。

# 四、实验心得

- 通过本次实验，我更直观地理解了跨链原子交换的“原子性”。两条链无法直接互相验证，因此必须依靠同一个秘密值的哈希、双方预签名退款交易和错开的锁定时间，保证交换要么双方完成，要么各自退款。
- 在实现 `coinExchangeScript` 时，我认识到 `OP_IF` 与 `OP_ELSE` 两个分支不仅要满足功能要求，还必须与 ScriptSig 的压栈顺序严格对应。最后一个 `OP_0` 用于进入退款分支，而 `OP_CHECKMULTISIG` 前面的 `OP_0` 是占位元素，二者不能混淆。
- 分币和手续费配置需要结合真实 UTXO 金额计算。原代码的 `tx_fee = 0.001` 大于单个分币输出的价值，因此将其调整为 `0.000005`，否则后续锁定交易和退款交易会因扣费超过输入金额而失败。


