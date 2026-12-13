# <center>《区块链基础及应用》实验报告</center>

# <center>Ex6</center>

<center>学院：计算机学院  &ensp;&ensp; 专业：计算机科学与技术 &ensp;&ensp;

姓名：刘宇泽  &ensp;&ensp;学号：2411334
姓名：朱信博  &ensp;&ensp;学号：2411339</center>

<br>

>项目仓库：https://github.com/liuyuze-121/NKU-Blockchains2026.git

## 1 实验目的

本实验使用 Circom 编写算术电路，并使用 snarkjs 生成和验证 zk-SNARK 证明，完成简易 Tornado 私有交易中的消费电路和赎回证明。实验内容包括：

1. 学习 Circom 的线性组合和 R1CS 约束。
2. 实现 `IfThenElse` 与 `SelectiveSwitch` 开关电路。
3. 实现基于稀疏 Merkle 树的 `Spend` 消费电路。
4. 计算花费电路输入并生成赎回证明。
5. 使用单元测试验证各模块的正确性。

## 2 实验流程

### 2.1 配置实验环境

实验使用 WSL2 中的 Ubuntu 22.04.5 LTS。

#### 2.1.1 解压实验环境

把老师提供的完整依赖包解压到 WSL 的 Linux 文件系统：

```bash
mkdir -p /home/liuyuze/ex6-work
tar -xzf '/mnt/d/刘宇泽/code/大三上/区块链/Ex6/code/environment/Ex6_Ubuntu 22.04用这个安装.tar.gz' \
    -C /home/liuyuze/ex6-work
```

解压后得到 `/home/liuyuze/ex6-work/Ex6`，其中包含 `circuits`、`src`、`test`、`artifacts`、`node_modules` 以及 Circom、snarkjs、Mocha 的离线依赖。

#### 2.1.2 安装隔离工具链



```bash
npm install -g --prefix /home/liuyuze/ex6-toolchain \
    /home/liuyuze/ex6-work/Ex6/snarkjs-0.1.11

npm install -g --prefix /home/liuyuze/ex6-toolchain \
    /home/liuyuze/ex6-work/Ex6/circom

npm install -g --prefix /home/liuyuze/ex6-toolchain \
    /home/liuyuze/ex6-work/Ex6/mocha
```

运行实验命令前需要把隔离工具链加入当前终端的 `PATH`：

```bash
export PATH=/home/liuyuze/ex6-toolchain/bin:$PATH
```

#### 2.1.3 环境版本

| 项目 | 版本或路径 |
|---|---|
| WSL 发行版 | OS2026 |
| 操作系统 | Ubuntu 22.04.5 LTS |
| Node.js | v24.21.0 |
| npm | 12.2.0 |
| Circom | `/home/liuyuze/ex6-toolchain/bin/circom` |
| snarkjs | `/home/liuyuze/ex6-toolchain/bin/snarkjs` |
| Mocha | 5.2.0 |

#### 2.1.4 初始测试

在实验代码目录中运行：

```bash
cd /home/liuyuze/ex6-work/Ex6
npm test
```

初始代码中仍有多个 `TODO`，测试结果为 `3 passing`、`10 failing`。失败的原因是相关电路和输入计算函数尚未实现，而不是环境安装失败。这说明 Circom、snarkjs、Mocha 和项目依赖均已被正确调用。

`circuits/spend.circom` 中待实现的位置是：

- `IfThenElse`
- `SelectiveSwitch`
- `Spend`

`src/compute_spend_inputs.js` 中待实现的位置是：

- `computeInput`

环境版本和初始测试结果如下图所示：

![OS2026 隔离环境与初始测试结果](../result/01-os2026-environment-and-initial-test.png)

### 2.2 了解 Circom

#### 2.2.1 示例电路

`circuits/example.circom` 通过三个模板介绍 Circom 的基本写法：

1. `Num2Bits` 使用 `<--` 计算二进制位，使用 `===` 约束每一位只能为 0 或 1，最后把各二进制位按权重组成线性组合，并约束其等于输入。
2. `SmallOdd` 调用 `Num2Bits` 子电路，要求最低位为 1，从而限制输入是奇数。
3. `SmallOddFactorization` 使用 `partialProducts` 辅助信号，把多个因子的乘法拆分成多条 R1CS 约束。

`Num2Bits` 中构造线性组合的代码如下：

```circom
var sum_of_bits = 0;
for (var i = 0; i < b; ++i) {
    sum_of_bits += (2 ** i) * bits[i];
}
sum_of_bits === in;
```

#### 2.2.2 完成 `artifacts/writeup.md`

本步骤修改了 `artifacts/writeup.md`，没有修改电路源码。完成后的完整问答如下：

````markdown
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
````



### 2.3 开关电路

#### 2.3.1 实现 `IfThenElse`

`IfThenElse` 首先约束 `condition` 只能取 0 或 1，然后根据 `condition` 的值把 `true_value` 或 `false_value` 赋给输出：

```circom
condition * (1 - condition) === 0;
if (condition) {
    out <== true_value;
} else {
    out <== false_value;
}
```

其中 `condition * (1 - condition) === 0` 是布尔约束。若 `condition` 为 0，则 `out` 等于 `false_value`；若 `condition` 为 1，则 `out` 等于 `true_value`。

分析：

- `condition * (1-condition) === 0` 将控制信号限制为 0 或 1。
- `condition=0` 时输出 `false_value`，`condition=1` 时输出 `true_value`。
- `<==` 同时完成 witness 赋值和等式约束，避免输出被任意篡改。
- 若缺少布尔约束，非 0/1 的输入可能破坏条件选择的正确性。

#### 2.3.2 实现 `SelectiveSwitch`

`SelectiveSwitch` 同样先约束选择信号 `s` 只能为 0 或 1，再根据 `s` 决定是否交换两个输入：

```circom
s * (1 - s) === 0;
if (s) {
    out0 <== in1;
    out1 <== in0;
} else {
    out0 <== in0;
    out1 <== in1;
}
```

当 `s = 0` 时保持输入顺序，当 `s = 1` 时交换两个输出。

分析：

- `s * (1-s) === 0` 保证选择信号只能为 0 或 1。
- `s=0` 时保持顺序，`s=1` 时交换 `in0` 与 `in1`。
- 两个输出均通过 `<==` 约束，确保电路只能得到两种合法排列。
- 在 Merkle 路径中，交换后的 `out0` 和 `out1` 分别是父节点哈希的左、右输入。

#### 2.3.3 测试结果



只运行开关电路测试：

```bash
env PATH=/home/liuyuze/ex6-toolchain/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    ./node_modules/.bin/mocha -s 1s -t 5s \
    test/if_then_else.js test/selective_switch.js
```



开关电路测试结果如下图所示：

![开关电路测试结果](../result/03-switch-circuits.png)

### 2.4 消费电路

#### 2.4.1 实现 `Spend`

`Spend` 根据私有的 `nonce`、Merkle 路径和方向计算承诺所在的 Merkle 根，并约束该根等于公开输入 `digest`：

```circom
component computed_hash[depth + 1];
computed_hash[0] = Mimc2();
computed_hash[0].in0 <== nullifier;
computed_hash[0].in1 <== nonce;

component switches[depth];

for (var i = 0; i < depth; ++i) {
    switches[i] = SelectiveSwitch();
    switches[i].in0 <== computed_hash[i].out;
    switches[i].in1 <== sibling[i];
    switches[i].s <== direction[i];

    computed_hash[i + 1] = Mimc2();
    computed_hash[i + 1].in0 <== switches[i].out0;
    computed_hash[i + 1].in1 <== switches[i].out1;
}

computed_hash[depth].out === digest;
```

计算过程分为以下几步：

1. 使用 `Mimc2(nullifier, nonce)` 计算硬币承诺。
2. 在每一层用 `direction[i]` 控制当前节点与 `sibling[i]` 的左右顺序。
3. 使用 `Mimc2` 计算当前层父节点摘要。
4. 重复直到树根，并约束结果等于 `digest`。

分析：

- `computed_hash[0]` 计算叶子承诺，后续每个元素负责一层父哈希，最终得到根。
- 每层先由 `SelectiveSwitch` 根据方向排列当前节点与 sibling，再调用 `Mimc2` 压缩。
- 最后一层通过 `computed_hash[depth].out === digest` 将路径计算结果绑定到公开根。
- `digest` 和 `nullifier` 公开，`nonce`、sibling 和 direction 私有，证明不暴露具体路径。
- nonce、sibling 或 direction 任意一项错误都会导致根不匹配；防止重复赎回仍需上层协议维护 nullifier 集合。
- 约束数量随深度线性增长，深度 10 的实例包含 4059 条 wire 和 4014 条约束。

#### 2.4.2 测试




运行消费电路测试：

```bash
env PATH=/home/liuyuze/ex6-toolchain/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    ./node_modules/.bin/mocha -s 1s -t 5s test/spend.js
```



Spend 消费电路测试结果如下图所示：

![Spend 消费电路测试结果](../result/04-spend-circuit.png)

### 2.5 计算花费电路的输入

#### 2.5.1 实现 `computeInput`

`computeInput(depth, transcript, nullifier)` 根据完整 coin transcript 重建稀疏 Merkle 树，再返回目标硬币对应 `Spend` 电路所需输入。

实现逻辑如下：

1. 创建指定深度的 `SparseMerkleTree`。
2. 遍历 transcript 中的每一项。
3. 对于只包含一个值的项，直接把该值作为已经计算好的承诺。
4. 对于包含 `(nullifier, nonce)` 的项，使用 `mimc2(nullifier, nonce)` 计算承诺。
5. 把所有承诺依次插入 Merkle 树，同时记录目标 nullifier 对应的承诺和 nonce。
6. 构建整棵树后取得目标承诺的 Merkle 路径。
7. 将根摘要、nullifier、nonce、各层 sibling 和 direction 转换为电路输入格式。

核心代码如下：

```javascript
const smt = new SparseMerkleTree(depth);
let targetCommitment = null;
let targetNonce = null;

for (const element of transcript) {
    let commitment;

    if (element.length === 1) {
        commitment = element[0];
    } else if (element.length === 2) {
        const [entryNullifier, nonce] = element;
        commitment = mimc2(entryNullifier, nonce);

        if (entryNullifier === nullifier) {
            if (targetCommitment !== null) {
                throw new Error("Duplicate nullifier in transcript");
            }
            targetCommitment = commitment;
            targetNonce = nonce;
        }
    } else {
        throw new Error(`Invalid transcript entry: ${element.join(" ")}`);
    }

    smt.insert(commitment);
}

if (targetCommitment === null) {
    throw new Error("Nullifier not found in transcript");
}

const path = smt.path(targetCommitment);
const result = {
    digest: smt.digest,
    nullifier,
    nonce: targetNonce,
};

for (let i = 0; i < depth; i++) {
    const [sibling, siblingIsLeft] = path[i];
    result[`sibling[${i}]`] = sibling.toString();
    result[`direction[${i}]`] = siblingIsLeft ? "1" : "0";
}

return result;
```

`direction[i]` 为 `"1"` 表示同层 sibling 位于当前节点左侧，为 `"0"` 表示 sibling 位于右侧。这与 `SelectiveSwitch` 的输入排列方式一致。

分析：

- 该函数只负责生成 witness，路径正确性最终仍由电路中的 MiMC 和根摘要约束验证。
- transcript 中单项表示已有承诺，两项分别表示 nullifier 与 nonce。
- 必须按原顺序插入承诺，否则叶子位置、路径和根都会改变。
- 遇到目标 nullifier 时记录承诺和 nonce；目标重复或不存在都会报错。
- Merkle 路径从叶子向上返回，并转换为 `sibling[i]` 和 `direction[i]` 字符串字段。
- 字段值使用字符串保存，避免大整数经过 JavaScript Number 时丢失精度。

#### 2.5.2 测试



运行输入计算测试：

```bash
env PATH=/home/liuyuze/ex6-toolchain/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    ./node_modules/.bin/mocha -s 1s -t 5s test/compute_spend_inputs.js
```



computeInput 测试结果如下图所示：

![computeInput 测试结果](../result/05-compute-input.png)

### 2.6 因式分解证明

#### 2.6.1 为因式分解生成证明

本步骤使用 `circuits/example.circom` 中的 `SmallOddFactorization(3, 8)`，证明
`7 × 17 × 19 = 2261`。输入文件内容为：

```json
{
  "product": "2261",
  "factors": ["7", "17", "19"]
}
```

首先编译电路：

```bash
cd /home/liuyuze/ex6-work/Ex6
circom ./circuits/example.circom -o ./artifacts/factor/circuit.json
```

执行 setup，生成证明密钥和验证密钥：

```bash
cd artifacts/factor
snarkjs setup -c circuit.json \
    --pk proving_key.json \
    --vk verification_key.json
```

因式分解的输入内容和 setup 生成文件如下图所示：

![因式分解 setup 与 input.json](../result/02-factor-setup-input.png)

查看电路统计：

```bash
snarkjs info -c circuit.json
```

输出为：

```text
# Wires: 32
# Constraints: 23
# Private Inputs: 3
# Public Inputs: 1
# Outputs: 0
```

计算 witness：

```bash
snarkjs calculatewitness -c circuit.json \
    -i input.json \
    -w witness.json
```

生成 proof 和 public 输入：

```bash
snarkjs proof -w witness.json \
    --pk proving_key.json \
    -p proof.json \
    --pub public.json
```

`public.json` 的内容为：

```json
[
  "2261"
]
```

验证证明：

```bash
snarkjs verify --vk verification_key.json \
    -p proof.json \
    --pub public.json
```

验证结果为：

```text
OK
```

#### 2.6.2 保存文件

将生成的验证密钥和证明分别复制到对应文件：

```bash
cp verification_key.json ../verification_key_factor.json
cp proof.json ../proof_factor.json
```



因式分解证明的电路统计与验证结果如下图所示：

![因式分解证明验证成功](../result/06-factor-proof.png)

### 2.7 赎回证明

#### 2.7.1 生成 Spend10 输入

实验要求针对 `transcript3.txt` 中的 nullifier `10137284576094` 生成深度 10 的 Spend 证明。该 nullifier 对应的 nonce 为 `45192935725965`。

使用已经实现的 `computeInput` 生成电路输入：

```bash
cd /home/liuyuze/ex6-work/Ex6
node src/compute_spend_inputs.js 10 \
    test/compute_spend_inputs/transcript3.txt \
    10137284576094 \
    -o test/circuits/spend10/input.json
```

生成的输入包含：

```text
digest      = 8080087691978198117050369394765307980410920134807546634402909492739124119015
nullifier   = 10137284576094
nonce       = 45192935725965
sibling[0..9]
direction[0..9]
```

#### 2.7.2 编译 Spend10 并执行 setup

本步骤不是重新编写一份深度 10 的电路，而是复用 `Spend(depth)` 模板并固定参数：

```circom
include "../../circuits/spend.circom"

component main = Spend(10);
```

分析：

- `spend.circom` 提供通用模板，`spend10.circom` 只负责固定深度。
- `Spend(10)` 自动生成 10 组 sibling、direction 和选择器，以及 11 个 MiMC 压缩组件。
- 同一模板可复用于深度 0、4、10 等不同测试实例。

编译深度为 10 的 Spend 电路：

```bash
circom ./test/circuits/spend10.circom \
    -o ./test/circuits/spend10/circuit.json
```

执行 setup：

```bash
cd test/circuits/spend10
snarkjs setup -c circuit.json \
    --pk proving_key.json \
    --vk verification_key.json
```



由于深度为 10，私有输入共 21 个，包括 nonce、10 个 sibling 和 10 个 direction。

分析：

- 公开输入为 Merkle 根摘要和待赎回的 nullifier。
- nonce、sibling 和 direction 保持私有，证明只说明这些数据能够计算到公开根。
- 修改公开值或使用不匹配的电路参数会导致验证失败。

Spend10 的 setup 文件与电路统计如下图所示：

![Spend10 setup 与电路统计](../result/07-spend10-setup.png)

#### 2.7.3 生成 witness、proof 并验证

生成 witness：

```bash
snarkjs calculatewitness -c circuit.json \
    -i input.json \
    -w witness.json
```

生成 proof 和公开输入：

```bash
snarkjs proof -w witness.json \
    --pk proving_key.json \
    -p proof.json \
    --pub public.json
```

验证证明：

```bash
snarkjs verify --vk verification_key.json \
    -p proof.json \
    --pub public.json
```

验证结果为：

```text
OK
```

`public.json` 包含两个公开值：

```json
[
  "8080087691978198117050369394765307980410920134807546634402909492739124119015",
  "10137284576094"
]
```

其中第一个值是 Merkle 根 `digest`，第二个值是正在赎回的 `nullifier`。

将最终文件保存对应位置：

```bash
cp verification_key.json ../../../artifacts/verification_key_spend.json
cp proof.json ../../../artifacts/proof_spend.json
```



Spend10 的 witness 生成结果如下图所示：

![Spend10 witness 生成结果](../result/08-spend10-witness.png)

Spend10 的公开输入与证明验证结果如下图所示：

![Spend10 证明验证成功](../result/09-spend10-verify.png)

### 2.8 最终测试

所有电路和输入计算函数完成后，在 OS2026 中运行项目完整测试：

```bash
cd /home/liuyuze/ex6-work/Ex6
npm test
```

测试结果如下：



![完整 npm test 结果](../result/10-final-test.png)

## 3 实验总结

- **约束优先**：Circom 不仅要算出 witness，还必须用 `===` 和 `<==` 把正确性写入 R1CS。
- **控制信号必须合法**：条件选择中的 `condition` 和路径方向中的 `s` 都要先约束为 0 或 1。
- **电路应当模块化**：开关电路可独立测试，并由 `Spend` 逐层复用；`Spend(depth)` 又能实例化不同深度。
- **隐私边界清晰**：nonce 和路径保持私有，Merkle 根与 nullifier 公开；防双花还需上层维护已使用 nullifier。
- **链下生成不代表可信**：`computeInput` 负责生成 witness，最终有效性仍由电路约束决定。
