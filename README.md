# 微波光子链路仿真 Skill

这个仓库包含一个 Codex skill，用于辅助设计、比较、验证和后处理微波光子链路仿真。

它面向模拟光链路、光载无线、微波光子滤波、延迟/移相链路、频率变换、波束成形、传感、瞬时测频、幅度/相位/AOA 联合测量等共同研究场景。该 skill 不局限于色散测频；基于色散的 IFM 只是微波光子链路结构中的一种分支。

## 可以帮助什么

- 对比常见微波光子链路结构，例如 IMDD、SSB/DSB、相位调制辅助链路、FM-to-IM 链路、相干/外差链路、光子滤波器、延迟线和测量型链路。
- 规划仿真任务边界：RF 频率范围、功率范围、调制方式、光域处理、探测/读出方式、标定网格和验证指标。
- 检查 OptiSystem 或类似仿真模型中的偏置、带宽、幅值定义、延时、噪声、饱和和数据来源问题。
- 后处理导出的 CSV 数据，并提示相位单调性、AD8302 电压范围和反演歧义风险。

## 仓库内容

```text
.
|-- SKILL.md
|-- agents/
|   `-- openai.yaml
|-- references/
|   `-- mwp-link-reference.md
`-- scripts/
    `-- check_mwp_export.py
```

## 快速使用

将本目录安装或复制到 Codex skills 目录后，可以这样调用：

```text
Use $simulate-microwave-photonic-link to compare architectures, design, validate, and post-process a microwave photonic link simulation.
```

手动检查 CSV 导出文件：

```powershell
python scripts/check_mwp_export.py path/to/export.csv
```

## 共同研究说明

这个 skill 是一个可复用的研究助手指南，而不是固定的仿真工程。用于合作研究时，建议同时提供具体的 OptiSystem 工程文件、导出的监视器数据、硬件假设和目标指标，这样才能把通用链路规则落到具体方案上。
