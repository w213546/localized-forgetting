## Overall Score：7.5/10 — `MAJOR_REVISION`

**核心数值转录质量很高，但目前还不能认定为可直接提交。** 主要问题不是结果表抄错，而是：实验协议不足以复现、摘要对局部保护作用的表述超过确认性证据、平稳误报范围遗漏一个场景，以及少数相关工作描述不准确。

以下基于所贴源码与数据逐项核对；未调用 shell 或文件工具。引用真实性另查了原始论文页面。**未提供的四幅 PDF 图、编译日志、逐 seed 原始结果和预注册记录，不属于本次独立验证完成的范围。**

## Blocking / Must-Fix Issues

### 1. 实验流和关键运行参数缺失，属于可复现性问题

**文件：** `paper/sec/5_experiments.tex`，Experimental Setup。

**原文：**

> “We evaluate 16 frozen configurations on 11 streams…”

后面的分类只解释了流属于哪种类型，**没有充分定义实验条件**。尤其缺少：

| 流 | 当前材料能支持的解释 | 正文仍须补充 |
|---|---|---|
| `S0`、`S0_mix` | 两个平稳场景 | 两者区别；`mix` 是否涉及随时间变化的任务比例 |
| `S1_sev`、`S1_mod` | 同类局部退化的严重／中等版本 | 目标模型、区域、两个保留概率 \(r_e\)、起止轮次 |
| `S1_unseen` | 独立的局部干预场景 | **究竟什么未见过**：模型、区域、干预组合，还是 DEV 调参条件 |
| `S2_seq` | 多事件顺序干预 | 每个事件的模型、区域、时间，以及是否重叠 |
| `S3_global` | 一个目标模型跨整个查询空间退化 | 明确不是所有模型同时退化；给出强度与时间 |
| `Recovery` | 有限时间退化后恢复 | 恢复轮次、恢复到何种质量矩阵 |
| `LT_clean` | 长尾分布下，部分区域退化、稀有区域保持不变 | 八个域、采样比例、哪些域计入 RareClean |
| `LT_drift` | 稀有域受到干预 | 两个事件的完整定义及事件期间实际暴露量 |

另外，全文没有给出固定评价 **\(\lambda\) 的数值**、warm-start **\(N_0\)**、主编码器完整标识及维度。模型池只有延迟段落提及“11 models”，没有列出组成；`BestFixed`、`Cheapest` 的选择依据也未定义。

**必须修复：** 用冻结配置补充一张紧凑协议表，并说明 warm-start 的来源、反馈分配方式、是否计入 \(T\)、是否与评价查询重叠，以及跨 seed 是否重复使用查询。将 `BestFixed` 的选模数据来源写清楚，避免读者误以为使用 TEST 结果挑选。

**这里不能提供经过验证的具体参数替换值：所贴材料没有这些值。不能依据场景名称猜测。**

---

### 2. 局部保护作用被写成了确认性结论

**文件：** `paper/sec/0_abstract.tex`。

**原文：**

> “while local support protects rare, unchanged domains under imbalanced localized drift.”

**文件：** `paper/sec/1_intro.tex`，第三项发现。

**原文：**

> “local support reduces rare-domain collateral”

H2 的事实是：

- RL 对五个比较对象的点估计全部更低；
- **只有 DL 通过 Holm 校正**；
- 对最直接检验局部支持作用的 GT-m、GT-d，校正后均为 \(p=0.08426\)；
- ST、LC-dev 的 RareClean 均比 RL 更低。

因此，这些结果支持“方向性优势”，尚不足以把优势归因为已确证的局部保护效应。

**建议直接替换摘要对应部分：**

> “while local decay yields directionally lower rare-clean gap than triggered global decay under imbalanced localized drift.”

引言相应改为：

> “On LT_clean, RL has lower mean RareClean than the global-decay controls, although neither comparison survives H2 correction.”

还应保留一个数学边界：**核支持之外的记录不变，不等于支持之外查询的预测不变。** 查询的 top-\(k\) 邻居可能包含支持内记录，路由反馈也会随动作变化。

---

### 3. 硬重置、平稳安全性和失败机制的表述需要限定

**文件：** `paper/sec/0_abstract.tex`。

**原文：**

> “Hard resets adapt better to severe shifts…”

针对核心 BGE 实验：

- `S1_sev`，HR−RL：\(-5.98\pm6.81\)，原始 \(p=0.0782\)；
- `LT_clean`，HR−RL：\(-11.05\pm11.48\)，原始 \(p=0.05733\)；
- **五流宏平均**的 HR 优势才通过 H1 校正：\(p_{\mathrm{Holm}}=0.02269\)。

**准确替换：**

> “Hard reset lowers the localized-drift macro gap but incurs a stationary long-tail penalty relative to soft decay.”

**文件：** `paper/sec/6_conclusion.tex`，第三条实践规则。

**原文：**

> “avoiding hard reset's \(9.89\)-point stationary long-tail penalty … (\(1279.3\) vs. stationary \(1281.0\))”

括号比较的是 RL 与 ST，却用于解释 HR 与 RL 的差异，比较对象错位。并且 RL−ST 的结果：

\[
-1.6283\pm5.5099,\qquad p_t=0.520580
\]

只支持未发现差异，不能证明软衰减不存在平稳损失。

**准确替换：**

> “On LT_S0, soft decay has lower gap than hard reset (1279.3 vs. 1289.2; paired difference −9.89, exploratory within-stream Holm \(p=0.048\)); its difference from stationary memory is inconclusive.”

两句因果解释也需要降级：

| 文件及原文 | 问题 | 可直接替换的表达 |
|---|---|---|
| `sec/6_conclusion.tex`：“where re-exploration outweighs drift” | `S1_mod` 的性能差异没有单独识别“重探索”机制 | “where stationary memory achieves lower gap in our evaluated setting” |
| 同文件：“single-arm bandit feedback causes recovery lockout” | 给出的 post-recovery gap 没有直接测量锁出或重新选择延迟 | “higher post-recovery gaps are consistent with delayed reuse under single-arm feedback” |

`Recovery` 的解释还应明确限于恢复后的切片：RL、HR 的**全流** gap 仍低于 ST，不能把局部恢复损失推广为整个恢复场景更差。

---

### 4. 平稳误报率范围漏掉了 `S0_mix`

**文件：** `paper/sec/6_conclusion.tex`。

**原文：**

> “despite \(1.7\)--\(2.5\) alarms per 1,000 checks, at least one trigger fires in \(6/10\) balanced and \(10/10\) long-tail stationary seeds”

这只对应 RL 的 `S0` 和 `LT_S0`，遗漏同属平衡流的 `S0_mix`：

| RL 平稳流 | 每千次检查误报 | 至少一次触发 |
|---|---:|---:|
| `S0` | 1.71 | 6/10 |
| `S0_mix` | **2.84** | **10/10** |
| `LT_S0` | 2.46 | 10/10 |

**完整准确替换：**

> “For RL, stationary alarm rates are 1.71, 2.84, and 2.46 per 1,000 checks on S0, S0_mix, and LT_S0, with at least one alarm in 6/10, 10/10, and 10/10 seeds, respectively.”

必须指明是 **RL**；其他触发方法的误报率并不都落在这个范围内。

---

### 5. 方法描述仍有未定义分支和术语错位

**文件：** `paper/sec/4_method.tex`。

**原文：**

> “let \(\mathcal N_m(x)\) contain the top-\(k\) cosine neighbors among non-deleted records”

Eq. (3) 在空邻居集上没有定义：最大值、归一化和 \(n_{\mathrm{eff}}\) 均无法计算。必须说明不足 \(k\) 个记录时的处理，以及没有可用记录时的质量先验、成本先验和探索项。不能默认 toy diagnostic 中的 \(0.200\) 就是实际路由器先验。

检测器也缺少决定行为的规则：

- 一个观察进入最近 anchor，还是所有 \(K_r(x)>0\) 的 anchor？
- reference/recent buffer 的容量与淘汰方式；
- 未触发时 recent buffer 如何滑动；
- 触发后 reference 是替换还是合并；
- 多个 anchor 同轮触发时如何处理；
- 反馈插入、检测、衰减的先后顺序。

Table 1 只给出了时钟参数，未定义 LocalClock 更新公式；SlidingWindow 的 \(W=500\) 是全局轮次年龄还是每模型记录数也不清楚。

**术语修复：**

- Table 1 明确使用 **local detector + global update support**。因此摘要、引言、结论中的 “global triggers” 应统一改成 **“triggered global decay”**，不要让读者误认为存在另一种全局检测器。
- “Periodic clock” 改成 **“Clock / arrival-driven aging”**，与表注一致。
- Eq. (4) 的更新符号是合理的，但 “primal-dual gradient ascent update” 不够准确。对奖励最大化问题的常见拉格朗日约定，这是对偶下降方向。最稳妥替换为 **“projected budget-multiplier update”**。
- 相关工作中的 “unsupervised … retrieval memories” 应改为 **“unsupervised anchors and domain-label-free retrieval memories”**；memory 使用了观察到的质量反馈，并不是完全无监督。

---

### 6. 两处文献机制归属应修正

**文件：** `paper/sec/2_related_work.tex`。

**原文：**

> “kernel/ensemble methods … apply global restarts or discounting.”

这将四项工作放进了不准确的共同机制：

- Hong 等：变化检测后重启；
- R-PERP：重启式 phased elimination；
- NeuralPES：预测采样与神经集成，并使用有限近期 replay buffer；
- \(C_3\)：核回归式参考记忆，通过追加新样本、移除旧样本适应变化。

后两项不能简单归为“全局重启或折扣”。参见 [NeuralPES 原文](https://arxiv.org/html/2310.07786v2)、[\(C_3\) 原文](https://arxiv.org/html/2603.16755v1)。

**建议替换：**

> “Other approaches use change-detection restarts or restarting elimination, while NeuralPES combines predictive exploration with recent replay and \(C_3\) supports adaptation through removal of older reference samples.”

将四个引用分别放在对应分句。

**文件：** `paper/sec/4_method.tex`。

**原文：**

> “Inspired by block-wise mean-shift monitoring~\cite{howard2021}”

Howard 等的论文建立的是 time-uniform confidence sequences，不能直接充当这里这个固定阈值、双缓冲区统计量的出处。现有免责声明是正确的，但仍应修正引用关系。[Howard 等原文](https://arxiv.org/abs/1810.08240)

**建议替换：**

> “Unlike time-uniform confidence sequences~\cite{howard2021}, our detector is an empirically calibrated sequential heuristic…”

另一个应收紧的句子是：

> “Both assume stationary episodic memories…”

改成：

> “Neither evaluates selective forgetting under the silent-regression protocol studied here.”

这比把 kNN-Router 和支持模型增删的 ContextualRouter 一概描述为“假设平稳”更准确。[ContextualRouter 原文介绍](https://aclanthology.org/2026.eacl-srw.22/)

---

### 7. 极小数值错误与 ground-truth 内部冲突

**文件：** `paper/sec/1_intro.tex`，第三项发现。

**原文：**

> \(p_{\mathrm{Holm}}\leq0.0072\)

实际较大的值是 **0.007227**，严格大于 0.0072。虽然不改变统计结论，但作为上界不准确。

**修复：** 改为 \(p_{\mathrm{Holm}}<0.0073\)，或分别报告两个近似值。

**文件：** `docs/forgetting_mechanism_unit_proof.json`，`key_takeaways[3]`。

其文字写成：

> “50.28% … 0.3978 … 3.67”

但同文件 \(q=600\) 的轨迹与给定公式支持：

- **50.29%**；
- **0.3976**；
- **3.7692，显示为 3.77**。

**论文这里是正确的，应修 JSON 的陈旧文字，不应反过来修改论文。** 同时将引言的 “posterior weight” 改成 “normalized retrieval weight”；这里没有建立贝叶斯后验。

## Recommended High-Value Polish

### 1. 明确探索性检验范围，并披露硬重置结论的敏感性

`S1_mod` 与 `LT_S0` 的 within-stream Holm 结果数值正确，但建议显式写成 **exploratory within-stream Holm**，并提供这些家族包含哪些比较。消融和次级稳健性段落统一加一句：

> “Unless otherwise stated, ablation and secondary-check \(p\)-values are unadjusted and exploratory.”

还有一个值得用一句话披露的结果：

- H1 中 RL−HR 的配对 \(t\) 检验：Holm \(p=0.02269\)；
- Wilcoxon 原始 \(p=0.01953\)；
- 用**相同八比较 H1 家族**做 Holm 校正，得到约 **0.0586**。

因此，硬重置宏平均优势**对检验选择敏感**。这不推翻预指定的主检验，但不能暗示所有敏感性检验都支持同一个显著性结论。

### 2. 修两个表注，明确宏平均的尺度

Table 2 当前写：

> “RareClean is … mean gap across all 16 frozen methods.”

容易读成“对方法求平均”。改为：

> “RareClean reports each method’s mean per-query gap on rare clean queries in LT_clean.”

同时补充：

> “LocMacro is the unweighted mean of cumulative gaps over the five named streams, whose lengths differ.”

当前 LocMacro 不是长度归一化的平均每查询损失。算法和数据没有错，但应让读者知道 5,000-query 流与 2,800-query 流混合后的含义。

### 3. Table 4 有五个舍入边界，须直接从未舍入结果格式化

其余单元格与给定 JSON 一致。下面五项的输入恰好落在显示精度的中点：

| 单元格 | 给定 JSON | 论文 |
|---|---:|---:|
| `S1_sev` medium，RL quality | 0.68045 | 0.6804 |
| `LT_clean` tight，PB quality | 0.61325 | 0.6132 |
| `LT_clean` medium，RL RareClean | 0.25945 | 0.2595 |
| MiniLM `S3_global`，HR gap | 824.45 | 824.5 |
| MiniLM `LT_clean`，GT-m RareClean | 0.26245 | 0.2625 |

如果将 JSON 小数视为精确值并采用统一十进制四舍五入，前两项应为 **0.6805、0.6133**。但这些 JSON 均值本身可能已经舍入，**不能据此认定论文的未舍入计算错误**。

最佳修复是统一从完整精度的 seed 汇总值生成表格，避免二次舍入；不建议手工改这五格。

### 4. 保留数学骨架，补充必要限定

| 对象 | 审核结论 |
|---|---|
| Eq. (1) | 正确；成本归一化一致，realized oracle gap 与理论 regret 已区分 |
| Eq. (2) | 正确；同一对齐掩码内的恒等式成立，重叠切片不相加的说明很好 |
| Eq. (3) | 非空邻居集上正确；归一化权重及 Kish ESS 对共同缩放不变 |
| Eq. (4) | 成本单位、预算单位与反馈时序一致；需补参数并修更新名称 |
| Eq. (5) | 形式自洽；0.04 是**方差下限**；不能按标准正态或顺序有效检验解释 |
| \(\lambda,\lambda_t,\lambda_{\mathrm{ridge}}\) | 区分清楚，没有混用 |
| \(K_r,O,S,\eta_{\mathrm{eff}}\) | 定义一致；“匹配支持内平均 log 强度，而非总质量”表述准确 |
| \(\tau\) | 同时用于温度和时间戳，建议温度改为 \(\kappa\) |
| 探索 bonus | 建议称 “UCB-inspired exploration bonus”；Kish ESS 本身不提供置信覆盖保证 |

Discounted LinUCB 的机制说明还应给出 \(\mathbf b_m\) 的更新以及实验中的 ridge、特征和截距设置；只有 \(A_m\) 更新不足以复现所报预测轨迹。

### 5. 文献和基线定位：主要通过，但补一句实现边界

正文的 **27 个不同引用键全部在 `main.bib` 中有定义**，没有发现缺键或重复定义。作者、题名、年份核对未发现明确错配；BibTeX key 中的年份后缀不决定实际出版年份，例如 `dal2025` 的 `year={2022}` 本身不是错误。

六个重点对象的定位如下：

| 对象 | 结论 |
|---|---|
| ParetoBandit | \(\gamma=0.997\)、预算 pacing、staleness exploration 的描述有原文支持；需明确 PB 是当前实验接口下的实现，而非完整系统复现。[原文](https://arxiv.org/html/2604.00136v2) |
| DR-Sparse | rolling-window estimation、shared budgets、shadow audits 的概括基本准确；不能暗示本论文直接实测击败它。[原文](https://arxiv.org/html/2609.00662v1) |
| CMETA | 局部 context bins、arm elimination 与自适应尺度定位准确，已有 locality 工作得到充分承认。[原文](https://arxiv.org/html/2307.05341v2) |
| SAM-kNN | 双记忆及冲突样本清理的定位合理；partial feedback 是有效区别。[原文](https://noah.nrw/ubbihs/download/pdf/5133397) |
| dLinUCB | slave 创建／淘汰描述准确；“adaptation, not exact reproduction”值得保留。[原文](https://arxiv.org/html/1805.09365v1) |
| kNN-Router | 简单 kNN 与复杂学习路由器竞争的描述有支持；避免把经验 locality 写成无条件规律。[原文](https://arxiv.org/abs/2505.12601) |

建议给 `ParetoBanditStyle` 增加与 MS 对称的一句实现限定，并说明主实验固定 \(\lambda\)、次级实验共享 pacing 的具体改动。

### 6. 在八页内优先给实验定义腾空间

建议删去 Related Work 开头的元叙述：

> “avoiding overclaimed novelty where localized adaptation already exists.”

并压缩引言四项发现中已经在实验节重复的数值。把空间优先用于协议表、关键参数及一行敏感性说明。

“Representation preprocessing … exceeding the effect of forgetting support”也宜限定为：

> “On the tested streams, the representation ablation produces larger observed gap changes than the matched local–global support comparison.”

这些结果没有检验“表征 × 遗忘支持”的完整交互，不能推广为普遍排序。

**仅靠 Page 8 约一英寸空白，未必能补齐全部协议缺口；通过删除重复数字重新分配版面，比继续缩字距更合适。**

## Verified Strengths

**数值核对账本：**

| 范围 | 核对结果 |
|---|---|
| Table 2 | **208 个数值单元格**与主表／RareClean 提供值一致；13 列最小值加粗正确 |
| Table 3 | **19 行**差值、CI 半宽、原始 \(p\)、Holm \(p\) 和决策均与提供数据一致 |
| Table 4 | 未发现确定的非边界数值错误；五个舍入中点已单列 |
| 运行数量 | \(16\times11\times10=1760\)；\(12\times5\times10=600\)；合计2360；次级420+400=820，算术一致 |
| 数据切分 | 36,478−3,000=33,478；99.69%=100%−0.31%；GSM8K 问题尾部覆盖100%一致 |
| 机制例子 | cutoff 598、bonus 0.0546→0.1773、重现权重50.29%、均值0.3976、ESS3.77、局部结果0.7619/21/4.76%均一致 |
| 参数模型诊断 | 0.7791→0.5381、radius 0.220→0.778 与给定轨迹一致 |
| 主结论数值 | 宏平均改善30.1740、HR优势5.2432、全局差15.1107/24.9483、平稳HR惩罚9.8937均一致 |
| 消融 | absolute-mass、cutoff、clock、强度、Naive-Z、uncentering 的方向和所报范围均一致 |
| 检测失败 | `LT_drift` RL为1/10、0/10，HR为3/10、0/10，引用准确 |
| 恢复切片 | RL79.2、HR82.1、ST67.6、DL72.0一致 |
| 预算检查 | RL−PB质量增益0.0098–0.0180、所报 \(p\) 上界、3.66%超支及7.48%欠支均一致 |
| MiniLM | 所报配对差及 \(p\) 值一致；15.441789显示为15.4正确 |
| 延迟 | 所有范围及RL单点值均符合所给精度；没有将离线路由开销冒充端到端延迟 |

尤其应当**保留**：

- 明确区分 timing、support、action strength，避免把全部收益归于 locality。
- 如实展示 `S1_mod`、`S3_global`、`Recovery`、`LT_drift` 的失败边界。
- 承认 centering 是弱点、cutoff 的构造反例不代表平均场景。
- 明确非拒绝不等于等效、点态 CI 不等于多重校正 CI。
- 明确半合成干预、估计成本、非精确预算匹配与启发式检测器的局限。
- 使用反事实效用恒等式控制 oracle 变化的解释，方法论上扎实。

最后，**2,250/1,640 次哈希检查、\(1.14\times10^{-13}\) 残差、50/50复现、100,000步数值差0.0、零 TEST 开发期访问及预注册时间顺序**，所贴材料没有相应独立日志或记录。这些应标记为“作者报告，当前审计材料不足以复核”，而不是列入已独立通过的检查。