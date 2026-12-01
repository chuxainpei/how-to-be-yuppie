# Dario Amodei 网站中文翻译项目 — 文章盘点

盘点日期：2026-12-02；翻译完成日期：2026-12-02。来源：官网 sitemap.xml、首页内链、CONTENT_GUIDE，以及对 7 个 URL 的逐个 curl 核实（全部返回 200）。原文词数与脚注数均为 2026-12-02 自官网取回原文后实测（各篇原文存档见 project/work/*-source.md）；与早期阅读指南估算值略有出入处以实测为准，差异来自计数口径（脚注悬浮提示重复文本、URL token 等）。

注意：官网 sitemap 只列 6 篇文章，没有 `we-must-pace-the-frontier-part-2`；首页也只列 6 篇。Part 2（2026-11-30 发布）由 CONTENT_GUIDE 列出并经核实存在，是本次盘点新增的第 7 篇。官网另有 `/subscribe` 与 `/privacy-policy`，不是文章，不计入。7 篇原文均无正文图片（仅 Interpretability 有一张站外 opengraph 分享图，不在正文内），故 content/ 下无图片文件。

| # | 原标题 | 中文标题 | 类型 | Slug | 来源 URL | 发布日期 | 原文词数 | 脚注数 | 中文字数 | Markdown 文件 | 翻译状态 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Machines of Loving Grace | 《慈爱的机器》 | essay | machines-of-loving-grace | https://darioamodei.com/essay/machines-of-loving-grace | 2024-10-01 | 14,701（正文；脚注另计） | 29 | 24,506 | content/essay/machines-of-loving-grace.zh.md | 已完成 |
| 2 | The Adolescence of Technology | 《技术的青春期》 | essay | the-adolescence-of-technology | https://darioamodei.com/essay/the-adolescence-of-technology | 2026-01-26 | 21,749（正文 19,268＋脚注 2,469） | 46 | 34,692 | content/essay/the-adolescence-of-technology.zh.md | 已完成 |
| 3 | On DeepSeek and Export Controls | 《论 DeepSeek 与出口管制》 | post | on-deepseek-and-export-controls | https://darioamodei.com/post/on-deepseek-and-export-controls | 2025-01-01 | 3,460（正文＋脚注） | 11 | 5,304 | content/post/on-deepseek-and-export-controls.zh.md | 已完成 |
| 4 | The Urgency of Interpretability | 《可解释性的紧迫性》 | post | the-urgency-of-interpretability | https://darioamodei.com/post/the-urgency-of-interpretability | 2025-04-24 | 4,671（正文 3,619＋脚注 1,051） | 11 | 7,716 | content/post/the-urgency-of-interpretability.zh.md | 已完成 |
| 5 | Policy on the AI Exponential | 《论 AI 指数级发展下的政策》 | post | policy-on-the-ai-exponential | https://darioamodei.com/post/policy-on-the-ai-exponential | 2026-06-10 | 5,859（正文 5,489＋脚注 370） | 7 | 9,550 | content/post/policy-on-the-ai-exponential.zh.md | 已完成 |
| 6 | We Must Pace the Frontier | 《我们必须为前沿定速》 | post | we-must-pace-the-frontier | https://darioamodei.com/post/we-must-pace-the-frontier | 2026-09-12 | 3,861（正文） | 1 | 6,299 | content/post/we-must-pace-the-frontier.zh.md | 已完成 |
| 7 | We Must Pace the Frontier, Part 2 | 《我们必须为前沿定速（下）》 | post | we-must-pace-the-frontier-part-2 | https://darioamodei.com/post/we-must-pace-the-frontier-part-2 | 2026-11-30 | 4,377（正文 4,039＋脚注 338） | 8 | 7,252 | content/post/we-must-pace-the-frontier-part-2.zh.md | 已完成 |

合计：原文约 58,678 词，脚注 113 条，中文 95,319 字。7 篇 status 一律为 draft（见 TRANSLATION_REPORT.md 未解决问题第 1 条：本 workspace 无授权证明文件）。

副标题：Machines of Loving Grace — How AI Could Transform the World for the Better；The Adolescence of Technology — Confronting and Overcoming the Risks of Powerful AI；其余 5 篇官网无副标题。

标题说明：Machines 的中文标题按 CONTENT_GUIDE §3 示例用《慈爱的机器》；早期个人阅读草稿曾用《仁慈的机器》，已废弃，见 TRANSLATION_REPORT.md。
