# Research feedback · 研究人员试用反馈

[English overview](README.md) · [中文首页](README.zh-CN.md) · [Existing issues / 已有问题](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues) · [New issue / 新建反馈](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new/choose)

English and Chinese are both welcome. A single observation about your workflow can help. If the same issue is already open, add your result there.

欢迎用中文或英文反馈。一次真实的试用体验就很有帮助。若已有相同问题，可以直接在原讨论下补充复现结果。

## Choose a form · 选择反馈类型

| Form / 表单 | Useful details / 最有帮助的信息 |
| --- | --- |
| [Trial feedback or idea · 试用建议](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new?template=01-feedback.yml) | What worked, what slowed you down, or a research case you need. 哪一步有帮助、哪一步卡住、希望新增什么案例。 |
| [Skill selection · 触发与分流](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new?template=02-routing.yml) | Original prompt, expected action, actual skill or guide, and what changed after explicitly naming it. 原始提问、预期流程、实际分流及点名重试结果。 |
| [Model or calculation · 物理模型与计算](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new?template=03-results.yml) | Assumptions, units, observed result and an independent reference value. 建模假设、单位、实际值和独立参考值。 |
| [Setup or runtime · 安装与运行](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new?template=04-runtime.yml) | Last successful step, failing command, error excerpt and environment. 最后成功的一步、失败命令、报错片段和运行环境。 |

**Working from a trial ZIP?** If the forms are unavailable, copy the short text below into a [plain issue](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new) or send it back through the channel where you received the package. Fill in only the relevant lines.

**使用试用压缩包时**，若页面尚未显示表单，可以把下面几行粘贴到[普通 Issue](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues/new)，或通过收到试用包的原渠道回复。只填写与问题相关的内容即可。

```text
Task or original prompt / 研究任务或原始提问
What happened / 实际现象
What would help or what I expected / 希望改进的地方或预期结果
Small example and units / 最小样例与单位
Version or ZIP date, tools and OS / 版本或包日期、工具和系统
```

## Example · 反馈示例

> I tested the 10 km IMDD example. The RF gain matched −26.0843 dB. Could the example also show how changing the photodiode load affects the gain? I would compare 25 Ω and 50 Ω at the same photocurrent.

> 我复现了 10 km IMDD 案例，射频增益与 −26.0843 dB 一致。能否增加探测器负载对增益影响的示例？我想在相同光电流下对比 25 Ω 和 50 Ω。

## Sharing research data · 分享研究数据

Run `python scripts/doctor.py` to find the skill version. For a public issue, both CSV tools can generate a compact diagnostic with `--share`. Review it before posting. Keep full reports and `--include-path` output local.

运行 `python scripts/doctor.py` 可查看技能版本。两个 CSV 工具都可用 `--share` 生成反馈摘要，省略路径、列名、分组标签和测量值。提交前请检查摘要，完整报告及 `--include-path` 输出留在本地。

```sh
python scripts/check_mwp_export.py imdd-output/sweep.csv --mode analog --share --output feedback.json
```

Public issues are visible to anyone. Replace private measurements with a small synthetic example that preserves the behavior. Keep units, column headings, reference planes and the relevant software versions. For a Git checkout, `git rev-parse --short HEAD` gives the revision. For a trial ZIP, its filename or date is enough.

公开 Issue 任何人都能看到。可用仍能复现现象的合成数据替换未公开实测数据，保留列名、单位、参考平面和相关软件版本。不要粘贴私有路径、设备地址、账号、密钥或未获准分享的工程。Git 用户可用 `git rev-parse --short HEAD` 查询版本，试用包用户提供文件名或日期即可。
