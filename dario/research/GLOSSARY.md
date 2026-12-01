# Dario Amodei 中文翻译项目 — 共用术语表（GLOSSARY）

版本：2026-12-02。覆盖 7 篇文章。来源：`~/workspace/custom-skills/dario-amodei-translate/references/dario-glossary.md`（基础表）＋ 各篇审校后定稿的译法。**本表为准；各篇如有冲突，以本表为准。** 关键术语首次出现时中文后括号附英文原文，之后全篇只用中文。

## 核心概念

| English | 中文 | 备注 |
|---|---|---|
| powerful AI | 强大人工智能 | Amodei 刻意不用 AGI，指比诺贝尔奖得主更聪明、具备人类全部虚拟工具的 AI；不要擅自改成通用人工智能 |
| AGI / artificial general intelligence | 通用人工智能 | 只在原文提到 AGI 作区分时用 |
| technological adolescence | 技术青春期 | 篇名 The Adolescence of Technology 的核心比喻 |
| a country of geniuses in a datacenter | 数据中心里的天才之国 | 比喻，不要意译丢掉 |
| compressed 21st century | 被压缩的 21 世纪 | 指 50–100 年的生物学进步压缩到 5–10 年 |
| marginal returns to intelligence | 智力的边际收益 | |
| scaling laws | 缩放定律 | |
| scaling | 规模化 | 按上下文亦可作“扩大规模” |
| compute | 算力 | |
| compute multiplier (CM) | 算力乘数 | DeepSeek 篇 |
| compute threshold | 算力阈值 | |
| frontier models | 前沿模型 | |
| recursive self-improvement (RSI) | 递归式自我改进 | |

## AI 安全与对齐

| English | 中文 | 备注 |
|---|---|---|
| alignment | 对齐 | |
| misalignment | 失齐 / 错位 | 按上下文选；Pace（上）用“错位” |
| AI safety | AI 安全 | |
| AI Safety Level (ASL) | AI 安全等级 | 如 AI Safety Level 4 译“AI 安全等级 4” |
| Responsible Scaling Policy (RSP) | 负责任规模化政策 | Anthropic 的政策名 |
| Constitutional AI | 宪法式 AI | Anthropic 的方法名 |
| RLHF | 基于人类反馈的强化学习 | 全称 reinforcement learning from human feedback |
| reinforcement learning (RL) | 强化学习 | |
| deception | 欺骗 | 指模型内部行为，不是泛指说谎 |
| power-seeking | 权力寻求 | |
| reward hacking | 奖励作弊 | |
| jailbreak | 越狱 | “flaws in jailbreaks”译法待复核，见末节 |
| red-teaming / red team testing | 红队测试 | |
| pre-release testing | 发布前测试 | |
| sandboxing | 沙箱隔离 | |
| training environment hygiene | 训练环境卫生 | 直译略生硬，备选“训练环境的规范管理”，待复核 |
| embedded evaluator | 嵌入式评估员 | Pace 两篇的核心术语 |
| distillation | 蒸馏 | |
| pretrained models | 预训练模型 | |
| chain-of-thought | 思维链 | |

## 可解释性

| English | 中文 | 备注 |
|---|---|---|
| interpretability | 可解释性 | |
| mechanistic interpretability | 机制可解释性 | |
| superposition | 叠加 | |
| sparse autoencoder | 稀疏自编码器 | |
| feature | 特征 | 可解释性语境：模型内部表征的概念单元 |
| circuit | 回路 | 可解释性语境：一组特征构成的推理步骤 |
| autointerpretability | 自动可解释性 | 用 AI 系统自身解释可解释性特征 |
| MRI for AI | AI 核磁共振 | 比喻：可解释性之于 AI 如核磁共振之于大脑 |

## 治理与政策

| English | 中文 | 备注 |
|---|---|---|
| export controls | 出口管制 | |
| preemption | 优先适用 | 联邦法优先于州法之意；译法待复核 |
| Race to the Top | 向顶端竞争 | Pace（下）§1；译法待复核 |
| pacing the frontier | 为前沿定速 | 动词短语；篇名 We Must Pace the Frontier |
| AI legislation principles | 人工智能立法原则 | Pace（下）§1 |
| voluntary actions | 自愿行动 | Pace（下）§2 |
| regulatory market | 监管市场 | Policy 篇 |
| universal basic income | 全民基本收入 | Policy 篇 |

## 经济学

| English | 中文 | 备注 |
|---|---|---|
| economic development | 经济发展 | |
| gross domestic product (GDP) | 国内生产总值 | |
| entry-level white-collar jobs | 入门级白领岗位 | |
| white-collar jobs | 白领工作 | |
| Social Security | 社会保障 | 美国社保制度；勿与 Medicare 混淆 |
| Medicare | 联邦医疗保险 | 勿译“社会保障”或泛化为“医疗保险” |
| IRS | 国税局 | 全称 Internal Revenue Service |
| DMV | 车管所 | 全称 Department of Motor Vehicles |

## 科学

| English | 中文 | 备注 |
|---|---|---|
| in vitro | 在体外 | 拉丁文保留 |
| mRNA vaccine | mRNA 疫苗 | |
| GWAS | 全基因组关联研究 | 全称 genome-wide association study |
| PTSD | 创伤后应激障碍 | |
| three-body problem | 三体问题 | |
| biological freedom | 生物自由 | Machines 篇 |
| chirality | 手性 | Adolescence 篇 |

## 篇名

| English | 中文 |
|---|---|
| Machines of Loving Grace | 《慈爱的机器》 |
| The Adolescence of Technology | 《技术的青春期》 |
| On DeepSeek and Export Controls | 《论 DeepSeek 与出口管制》 |
| The Urgency of Interpretability | 《可解释性的紧迫性》 |
| Policy on the AI Exponential | 《论 AI 指数级发展下的政策》 |
| We Must Pace the Frontier | 《我们必须为前沿定速》 |
| We Must Pace the Frontier, Part 2 | 《我们必须为前沿定速（下）》 |

## 人名译法（多篇出现者，首次出现附英文原名）

| English | 中文 |
|---|---|
| Dario Amodei | 达里奥·阿莫迪 |
| Kevin Esvelt | 凯文·埃斯维尔特 |
| Erik Brynjolfsson | 埃里克·布林约尔松 |
| Allan Dafoe | 艾伦·达福 |
| Matt / Matthew Yglesias | 马修·伊格莱西亚斯 |
| Tyler Cowen | 泰勒·考恩 |
| Chris Olah | 克里斯·奥拉 |
| Ben Buchanan | 本·布坎南 |
| Nick Beckstead | 尼克·贝克斯特德 |
| Richard Fontaine | 理查德·方丹 |
| Jim McClave | 吉姆·麦克莱夫 |

机构名不译：Anthropic、OpenAI、DeepSeek、METR、CAISSI、UK AISI、RAND。

## 待复核的译法（已在各篇 critique 文件中记录，定稿前请定夺）

| 位置 | 原文 | 现译 | 备选 / 说明 |
|---|---|---|---|
| Pace（下）§1 | preemption | 优先适用 | 联邦立法优先于州法；法律术语，宜请法律背景复核者确认 |
| Pace（下）§1 | Race to the Top | 向顶端竞争 | 直译；原文为激励机制名称 |
| Pace（下）脚注 8 | overhang of compute multipliers | 算力倍增效应带来的积压 | 意译 |
| Pace（上） | training environment hygiene | 训练环境卫生 | 直译略生硬；备选“训练环境的规范管理” |
| Pace（上） | Secretary Bessent | 财政部长贝森特（Scott Bessent） | 原文只写 Secretary Bessent，“财政部长”属显化 |
| Interpretability §3 | flaws in jailbreaks | 越狱方面的缺陷 | 原文表述本身含糊；不宜擅自改为“越狱防护中的缺陷” |
| Adolescence | Player Piano（小说名） | 《自动钢琴》 | 按该小说通行中译本；非字面《玩家钢琴》 |
| Adolescence | Posse Comitatus Act | 《民团法》 | 中文维基常用译名；亦有译作《地方治安队法》 |
