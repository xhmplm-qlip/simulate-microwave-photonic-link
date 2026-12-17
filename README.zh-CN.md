# 微波光子链路仿真与分析 Skill

[English](README.md) · **简体中文** · [安装与使用](docs/guide.zh-CN.md) · [提交反馈](FEEDBACK.md) · [参与贡献](CONTRIBUTING.zh-CN.md) · [科研引用](#科研引用)

这套工具可以帮你比较微波光子链路方案、仿真强度调制直接探测（IMDD）链路、检查实测射频响应。Python 脚本可独立运行。在 Codex 中，你还可以直接描述研究问题，让它协助分析标定曲线或排查 OptiSystem 工程。

**首次试用**　完整解压试用包，在 `SKILL.md` 所在目录运行 `python scripts/doctor.py`，对照压缩包文件名和[更新记录](CHANGELOG.md)核对[版本号](VERSION)。GitHub 默认分支可能仍是旧版。

## 从一条 1 GHz 链路开始

光纤加长 10 km，射频增益会下降多少？先用 1 GHz 单音驱动正交偏置的马赫–曾德尔调制器（MZM），经过 10 km 光纤后，由 PIN 光电二极管驱动 50 Ω 负载。

在包含 `SKILL.md` 的目录打开终端。只需 **Python 3.10 或更高版本**，无需安装 Codex、OptiSystem 或第三方 Python 包。按本机环境，也可以把 `python` 换成 `python3` 或 `py -3`。

每次运行请给 `--out` 指定一个**尚未创建的目录**，第二条命令中的目录名要与第一条一致。

```sh
python examples/01-imdd-link/simulate.py --out imdd-output
python scripts/check_mwp_export.py imdd-output/sweep.csv --mode analog --strict
```

调制器实际输入 **−10 dBm** 时，打开 `imdd-output/summary.json`，应看到负载基波功率约 **−36.0843 dBm**、射频增益约 **−26.0843 dB**。第二条命令应报告 43 行数据，`warnings` 为空。两个 CSV 分别保存时域波形和输入功率扫描结果。

```sh
python examples/01-imdd-link/simulate.py --fiber-km 20 --out imdd-20km
```

把光纤加长到 20 km 后，射频增益降至 **−30.0843 dB**。案例只考虑光纤损耗。光功率多衰减 2 dB，探测到的射频电流幅值随光功率同比例下降，负载电功率与电流平方成正比，因此射频功率多衰减 4 dB。

![MZM 驱动与接收端交流电压、输入功率扫描下的链路增益和信噪比](examples/01-imdd-link/preview.png)

[查看模型公式与预期结果](examples/01-imdd-link/README.md) · [重新生成论文图](docs/guide.zh-CN.md#生成论文图)

## 在 Codex 中使用

将**整个目录**放在研究项目的 `.agents/skills/simulate-microwave-photonic-link/` 下，也可以安装到个人目录。[安装指南](docs/guide.zh-CN.md)提供试用压缩包、Git、Windows、macOS 和 Linux 的操作步骤及验证方法。

可以直接用中英文提问。例如，“这份微波光子滤波器的扫频数据以 MHz 为单位，请按通道给出 3 dB 通带边缘，统一换算成 GHz，并列出每个边缘所在的采样区间。”

| 当前任务 | 建议提供的信息 | 推荐入口 |
| --- | --- | --- |
| 设计或仿真链路 | 射频范围、链路结构、驱动幅度定义和目标指标 | [`$simulate-microwave-photonic-link`](SKILL.md) |
| 方案比较或数据分析 | 研究问题、列名、单位和扫参条件 | [`$analyze-microwave-photonics`](entrypoints/analyze-microwave-photonics/SKILL.md) |
| 排查 OptiSystem 工程 | 软件版本、异常现象、器件、端口和迭代编号 | [`$simulate-microwave-photonic-link`](SKILL.md) |

两个入口共用同一套专业资料和脚本。若客户端只显示主入口，仍可用它处理全部任务。实际通过 COM 控制仿真软件需要 Windows PowerShell 5.1 和本机安装的 OptiSystem。理论分析与 CSV 处理可独立完成。

## 按研究问题查找资料

| 研究问题 | 对应指南 |
| --- | --- |
| 光载无线系统中 SSB 和 DSB 如何取舍？怎样兼顾带宽和线性度？ | [架构比较与选型](references/mwp-link-reference.md) |
| 偏置、峰值与有效值、阻抗或采样窗口会怎样影响结果？ | [建模与排错](references/modeling.md) |
| 如何从 `.osd` 工程读取指定扫参点的监视器数据？ | [OptiSystem 15 与 COM](references/optisystem15.md) |
| 增益列与输入输出功率是否一致？怎样测量通带边缘？ | [离线检查与 CSV 格式](references/export-analysis.md) |
| 不同功率下的 VPHS 能否共用反演表？如何平均跨越 ±180° 的 I/Q 相位？ | [标定与反演](references/readout-calibration.md) |
| 哪些频率会落到同一中频？怎样验证镜像抑制和光梳信道覆盖？ | [变频与信道化](references/frequency-conversion.md) |

## 反馈试用结果

如果遇到漏触发、分流错误、计算结果与理论不符，或希望补充某个研究方向的案例，欢迎[用中文或英文反馈](FEEDBACK.md)。通常一条原始提问、几行合成数据和一个带单位的预期结果就能帮助复现。

[查看已有问题](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link/issues) · [中英文测试题库](tests/trigger_cases.csv) · [科研绘图规范](references/figures.md)

## 科研引用

如果研究结果使用了本工具，请引用实际运行的版本。可导入 [BibTeX 条目](CITATION.bib)，或使用[引用元数据](CITATION.cff)。版本号可从 `summary.json` 的 `skill_version` 或 `python scripts/doctor.py` 输出中取得。建议将压缩包的 SHA-256 校验值和仿真参数一同存档。

> xhmplm-qlip (2026). *Microwave Photonics for Codex* (Version 0.2.0-beta.2) [Computer software]. [GitHub](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link).

物理模型请另引所采用的原始文献。本项目采用 [MIT 许可证](LICENSE)。分享可复现案例或修正计算问题，请参阅[中文贡献指南](CONTRIBUTING.zh-CN.md)。
