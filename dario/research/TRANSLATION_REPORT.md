# Dario Amodei 网站中文翻译项目 — 翻译报告（TRANSLATION_REPORT）

日期：2026-12-02。项目根目录：`~/workspace/dario-amodei-translations/project/`。
本报告只覆盖内容翻译与准备，不涉及网站开发、构建、发布或部署（均未做）。

## 1. 交付物清单

| 交付物 | 位置 |
|---|---|
| 7 篇中文译文（Markdown） | `content/essay/` 2 篇、`content/post/` 5 篇（见 §2） |
| 文章盘点 | `INVENTORY.md`（已更新原文词数、脚注数、中文字数、翻译状态） |
| 共用术语表 | `GLOSSARY.md` |
| 本报告 | `TRANSLATION_REPORT.md` |
| 项目规范 | `CONTENT_GUIDE.md`（工程方提供，原样附入 ZIP） |
| ZIP 归档 | `dario-amodei-zh.zip`（内含 `content/`、`INVENTORY.md`、`GLOSSARY.md`、`TRANSLATION_REPORT.md`、`CONTENT_GUIDE.md`，可直接交给工程代理集成） |
| 过程文件（原文存档、分析、提示词、草稿、审校记录、提取脚本） | `work/`（不进 ZIP，备查） |

## 2. 逐篇完整性

原文均于 2026-12-02 自官网 curl 取回并解析（Next.js 渲染 HTML 的 main-content 区与 Footnotes 区；提取时跳过脚注悬浮提示 span，避免脚注文本重复混入正文）。中文字数为汉字数（不含 front matter）。

| # | 文章 | 原文词数 | 脚注 | 中文字数 | 标题锚点 | 图片 | 状态 |
|---|---|---|---|---|---|---|---|
| 1 | 《慈爱的机器》Machines of Loving Grace | 14,701（正文） | 29 | 24,506 | 7 个 ## | 无 | 完成，draft |
| 2 | 《技术的青春期》The Adolescence of Technology | 21,749 | 46 | 34,692 | 6 个 ##（12 个 ### 原文无 id，故无锚点） | 无 | 完成，draft |
| 3 | 《论 DeepSeek 与出口管制》On DeepSeek and Export Controls | 3,460 | 11 | 5,304 | 3 个 ## | 无 | 完成，draft |
| 4 | 《可解释性的紧迫性》The Urgency of Interpretability | 4,671 | 11 | 7,716 | 4 个 ## | 无（仅站外 opengraph 分享图，不在正文内） | 完成，draft |
| 5 | 《论 AI 指数级发展下的政策》Policy on the AI Exponential | 5,859 | 7 | 9,550 | 6 个 ## | 无 | 完成，draft |
| 6 | 《我们必须为前沿定速》We Must Pace the Frontier | 3,861（正文） | 1 | 6,299 | 5 个 ## | 无 | 完成，draft |
| 7 | 《我们必须为前沿定速（下）》We Must Pace the Frontier, Part 2 | 4,377 | 8 | 7,252 | 3 个 ## | 无 | 完成，draft |

合计：原文约 58,678 词，脚注 113 条，中文 95,319 字。

## 3. 翻译方法

- 流程：refined 精翻（分析 → 提示词 → 起草 → 审校 → 修订 → 润色）。超过 4,000 词的文章分块翻译（Machines 5 块、Adolescence 6 块、Interpretability 3 块、Policy 3 块、Pace（下）3 块）；不足 4,000 词的整篇一次翻译后审校。
- 风格：formal + academic，严谨克制书面语；保留 hedging（could/might/would/if 一律译出条件义），不把条件句翻成断言。
- 术语：共用 `GLOSSARY.md`，关键术语首次出现时中文后括号附英文原文。
- 格式：严格按 CONTENT_GUIDE：front matter 齐全（`translator: ''`、`status: draft`）、正文从 `##` 开始不写 h1、标题锚点 `{#...}` 取自原文 id、脚注放文末 `[^n]:` 形式、全角标点、站内链接用 `/darioamodei/<type>/<slug>/` 绝对形式加尾斜杠。
- 流程偏差：各篇翻译代理为 depth 2 子代理，无法再派生子代理，故“每块一个子代理并行起草”改为由同一代理按共用术语表与提示词逐块顺序起草、再统一审校；术语一致性由最后的逐段对照保证，各篇 QA 均通过。

## 4. QA 结果（2026-12-02，协调员复查全部 7 篇终稿）

| 检查项 | 结果 |
|---|---|
| front matter 齐全（title_zh/title_en/type/slug/date 加引号/source_url/description_zh 2–3 句/translator:''/status:draft；两篇 essay 有 subtitle 字段，其余 5 篇无） | 7/7 通过 |
| status 一律 draft，无 approved | 7/7 通过 |
| 正文无 h1 | 7/7 通过 |
| 脚注引用与定义一一对应（引用数 = 定义数，编号连续） | 7/7 通过，共 113 条 |
| 汉字后半角 `, ; : ! ?` | 7 篇均为 0 处 |
| “一定会 / 必然会” | 6 篇 0 次；Adolescence 各 1 次，经核对均为原文肯定语气（见 §5 第 2 条），非条件翻断言 |
| 热链图片（`![](https://…)`、`<img>`） | 7 篇均为 0；7 篇原文均无正文图片 |
| 站内内链尾斜杠 | 复查发现 Pace（上）2 处缺尾斜杠，已修复；复查后 0 处缺失；正文无残留 darioamodei.com 链接 |
| “仁慈的机器”残留（旧译名） | 0 处 |
| 人名译法跨篇一致 | 复查发现 Kevin Esvelt 在 Machines 为“埃斯韦尔特”、Adolescence 为“埃斯维尔特”，已统一为“埃斯维尔特”，并写入 GLOSSARY.md |

各篇翻译代理的逐段对照（段落、列表项、标题、链接、数字日期）均已通过，详见各篇审校记录（`work/*-critique.md`）。

## 5. QA 发现并改掉的最重要的几个问题

1. **漏链接**：DeepSeek 篇补 2 处 Epoch AI 成本链接；Policy 篇补 7 处链接（§4 的 5 个维基链接、§5《技术的青春期》内链、脚注 [^4] 链接）；Adolescence 篇补 5 处链接（《慈爱的机器》《为什么未来不需要我们》《黑镜》、脚注 13《安德的游戏》、脚注 31《民团法》）；Interpretability 篇补 2 处站内链接；Pace（下）补 2 处链接（上篇站内链接、CAISSI 的 nist.gov 链接）。
2. **错译**：Machines 篇 “highly hedged” 由“高度设防”改为“措辞极为谨慎”；Medicare/IRS 由“社会保障/税收”统一为“联邦医疗保险/国税局”；Interpretability 篇 “do justice to the full story”“rally support”误译已修正；Policy 篇 §5“军队”重复已删。
3. **强调丢失**：Pace（下）恢复 10 处斜体强调；Pace（上）补 2 处漏掉的着重；Policy 篇恢复 *and* 的强调；Adolescence 篇补 6 处斜体、18 处术语首现英文。
4. **提取缺陷**：官网脚注引用内嵌 `aria-hidden` 悬浮提示（含脚注全文），初版提取会把脚注在正文中重复一遍、词数虚增约 300–400 词；DeepSeek、Pace（下）、Interpretability、Policy 四篇均已修复提取脚本并重新核实词数。
5. **格式问题**：Machines 篇修复 1 处断链（波波维奇维基链接括号全角化）、脚注 [^14] 续行缩进、补 1 处 ⁂ 分隔符、删“## 脚注”标题（构建器自带）；Pace（上）2 处内链补尾斜杠（协调员复查时修复）。

## 6. 未解决问题

1. **授权证明缺失，status 全为 draft**：用户称已获作者授权，但本 workspace 里没有任何授权证明文件。按 CONTENT_GUIDE 的 gate，`status: approved` 只能在授权核实后设置，故 7 篇 `status` 一律为 `draft`，`translator` 一律为 `''`（译者姓名待用户补）。需用户提供授权证明（或注明存放位置）后，再由工程方改 status 并发布。本项目不声称已发布或已部署。
2. **Machines 篇标题改名**：《仁慈的机器》（早期个人阅读草稿）改为《慈爱的机器》，以 CONTENT_GUIDE §3 示例标题为准；全文件已无“仁慈”残留。
3. **Machines 篇脚注 [^1] 挂接位置**：原文脚注 1 注释的是篇名出处（Brautigan 的诗），挂在 h1 标题上；删除 h1 后为满足“每个定义都被引用”的构建要求，暂挂在第一段末尾（仍为全文第一个引用，自动编号不变）。如希望更严谨，可改为正文首段译者注说明。
4. **待复核的译法**（已列入 GLOSSARY.md 末节）：preemption→“优先适用”、Race to the Top→“向顶端竞争”、Pace（下）脚注 8 “overhang of compute multipliers”意译、Pace（上）“training environment hygiene”→“训练环境卫生”、“Secretary Bessent”补“财政部长”显化、Interpretability“flaws in jailbreaks”→“越狱方面的缺陷”、Adolescence《Player Piano》→《自动钢琴》、《Posse Comitatus Act》→《民团法》。
5. **未做构建验证**：按任务要求未运行 `build.py` / `scripts/publish.sh`，未在本地渲染检查。建议工程方集成后构建时确认脚注悬浮、目录锚点与 `---` 分隔符渲染正常；另请注意 Adolescence 的 12 个 ### 标题原文无 id、无锚点，Pace（上）`{#why-pace-}` 锚点末尾连字符为官网 id 原样、非笔误，Pace（上）未设“## 脚注”标题（构建器自动生成，另加会重复）。
6. **原文笔误照原文翻译**：Policy 篇脚注 [^4] “Jevon’s paradox”（应为 Jevons）、§3 “to reduce to the need…” 多余的 to；Machines 篇脚注 [^19] 引号未闭合，原文如此，均未擅自“纠正”。
7. **词数差异说明**：INVENTORY 早期估算值（Machines 15,228 词、Adolescence 22,050 词、DeepSeek 3,546 词、Interpretability 4,738 词、Policy 5,955 词）与实测值略有出入，原因见 §2 表头说明，以实测为准。
