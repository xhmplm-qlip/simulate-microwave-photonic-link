# 安装与使用

[中文首页](../README.zh-CN.md) · [English](guide.md) · [反馈问题](../FEEDBACK.md)

## 按任务准备环境

| 目标 | 所需环境 |
| --- | --- |
| 询问架构、公式或实验方案 | 支持本地技能的 Codex 客户端和完整技能目录 |
| 在终端运行 IMDD 或检查 CSV | Python 3.10+ 和完整目录，计算只用标准库 |
| 复现案例图 | 上述 Python 环境、Matplotlib、已安装的 Times New Roman 正体与粗体 |
| 实际控制 OptiSystem 工程 | Windows、STA 模式的 Windows PowerShell 5.1 和本机 OptiSystem。随附指南记录的测试版本为 15.0.0.980 |

## 安装技能

如果试用包附带 `.sha256` 文件，解压前可对比文件中的第一串字符与 ZIP 的校验值。将 `trial.zip` 换成实际文件名，在 PowerShell 中运行 `Get-FileHash -Algorithm SHA256 .\trial.zip`，macOS 使用 `shasum -a 256 trial.zip`，Linux 使用 `sha256sum trial.zip`。如果两者不一致，请重新获取试用包。

**本次试用请使用收到的 ZIP**。GitHub 默认分支可能还没有这个版本。完整解压后，找到 `SKILL.md`、`VERSION` 与 `scripts/`、`references/`、`entrypoints/` 并列的目录，保留 `examples/` 和 `tests/`。若目录名带 `-main` 等后缀，请改为 `simulate-microwave-photonic-link`。避免解压出两层同名目录。

在该目录打开终端，先做一次[环境自检](#环境自检)。只想通过命令行计算时，可以直接运行 [IMDD 案例](../examples/01-imdd-link/README.md)或下方的滤波器示例。

在 Codex 中使用时，从下表选择一个[技能安装位置](https://learn.chatgpt.com/docs/build-skills)。如缺少父目录，先建立目录，再放入整个文件夹。

| 使用范围 | 主入口的完整位置 |
| --- | --- |
| 仅当前项目 | `<项目根目录>/.agents/skills/simulate-microwave-photonic-link/SKILL.md` |
| Windows 个人目录 | `%USERPROFILE%\.agents\skills\simulate-microwave-photonic-link\SKILL.md` |
| macOS 或 Linux 个人目录 | `~/.agents/skills/simulate-microwave-photonic-link/SKILL.md` |

**安装公开版时**，可从[仓库首页](https://github.com/xhmplm-qlip/simulate-microwave-photonic-link)选择 **Code → Download ZIP**，或在 PowerShell、Bash 或 Zsh 中执行以下命令，首次安装到个人目录。使用试用包的研究人员可跳过这一步。

```sh
git clone https://github.com/xhmplm-qlip/simulate-microwave-photonic-link.git "$HOME/.agents/skills/simulate-microwave-photonic-link"
cd "$HOME/.agents/skills/simulate-microwave-photonic-link"
```

使用 Git 更新时，在安装目录运行 `git status --short` 检查本地改动。工作区干净时执行 `git pull --ff-only`。使用压缩包更新时，先将实验数据保存在安装目录之外，再换成新版完整目录。

## 环境自检

在主 `SKILL.md` 所在目录运行以下命令。Windows 可将 `python` 换成 `py -3`，macOS 或 Linux 可换成 `python3`。安装依赖、运行自检和仿真时使用同一个解释器。

```sh
python scripts/doctor.py
```

核对输出中的版本与 [VERSION](../VERSION) 和试用包文件名。自检使用临时合成数据，依次验证目录结构、10 km IMDD 增益（−26.0843 dB）、43 行功率扫描和 0.30 GHz 通带。随后检查可选绘图环境和 Windows COM 注册信息，不启动 OptiSystem。仅计算时可以忽略可选项的 `WARN` 和 `SKIP`。基础检查成功返回 0，失败返回 1。加 `--plot` 会实际导出三种临时图片，并将绘图失败计入退出码。

每次仿真请用 `--out` 指向尚未创建的目录，路径有空格时加双引号。所有数据和所选图片都生成成功后，脚本才会创建结果目录。建议把研究数据存放在技能安装目录之外。

## 在 Codex 中验证

1. 从研究项目新建会话。在 CLI 或 IDE 扩展中输入 `$` 或 `/skills`，查看是否出现 `simulate-microwave-photonic-link`。支持递归发现的客户端还会显示 `analyze-microwave-photonics`。
2. 把下面的提问发给 Codex。请在对话框输入，避免在命令行中展开 `$` 变量。

   > 用 $simulate-microwave-photonic-link 找到自带的 IMDD 案例，列出默认生成的三个文件，告诉我怎样运行但不画图。先不要执行。

3. 核对回答是否指向 `examples/01-imdd-link/simulate.py`，并列出 `summary.json`、`waveform.csv` 和 `sweep.csv`。接下来用自然语言试一次。

   > 微波光子测频接收机有两个输入功率下的 VPHS 标定数据。想共用一张反演表，需要先检查什么？

第二个回答应涉及各功率下的独立扫描和跨功率的反演歧义。若自然提问没有调用技能，可以加 `$analyze-microwave-photonics` 或原主入口名重试。两个入口依赖同一套资料。若两次结果不同，欢迎把原问题和差异写入[分流反馈](../FEEDBACK.md)。

## 分析一条滤波器曲线

以下命令均从主 `SKILL.md` 所在的目录执行。把这组模拟数据保存为 UTF-8 编码的 `trace.csv`。第一列单位是 MHz，第二列为 dB 响应。

```csv
frequency_MHz,S21_dB
800,-9
900,-4
1000,-2
1100,0
1200,-2
1300,-4
1400,-9
```

```sh
python scripts/check_passband.py trace.csv --response S21_dB --strict
```

峰值为 0 dB。在 −3 dB 处线性插值后，下、上边缘分别位于 **0.95 和 1.25 GHz**，中心频率为 **1.10 GHz**，带宽为 **0.30 GHz**。下边缘所在的采样区间为 0.90–1.00 GHz，上边缘为 1.20–1.30 GHz。矩形掩膜可使用 `--edge midpoint` 取区间中点。

处理自有数据时，替换文件名并匹配真实列名。第一条命令可直接检查 `input_power_dBm,output_power_dBm,gain_dB` 三列，若有 `frequency_GHz` 也会统计频率范围。第二条命令使用 `frequency_GHz,input_power_dBm,VPHS_V,VMAG_V` 四列，按输入功率分开检查。

```sh
python scripts/check_mwp_export.py link.csv --mode analog --strict
python scripts/check_mwp_export.py sweep.csv --mode detector --group input_power_dBm --strict
```

工具输出 JSON。使用 `--strict` 时，如果输出了 JSON 并返回退出码 2，请检查其中的警告。输入错误会在标准错误流中显示原因。频率列名没有单位时，可指定 `--frequency x --frequency-unit MHz`。若功率和通道同时变化且存在这两列，使用 `--group input_power_dBm channel`。详见[数据格式与检查规则](../references/export-analysis.md)。

两个工具都支持 `--share`，用于生成[公开反馈摘要](../FEEDBACK.md)。摘要只保留检查类型、分组序号、计数和警告。功率及探测器检查的常规报告会保留文件名、列名、分组值和数值，若需在本地记录绝对路径可另用 `--include-path`。

## 生成论文图

在目标 Python 环境中安装[可选绘图依赖](../requirements-plot.txt)，并确认系统已安装 Times New Roman 正体与粗体。若系统限制直接安装 Python 包，可先用 `python -m venv .venv` 创建虚拟环境，后续将 `python` 换成 Windows 的 `.\.venv\Scripts\python.exe` 或 macOS/Linux 的 `./.venv/bin/python`。

```sh
python -m pip install -r requirements-plot.txt
python scripts/doctor.py --plot
python examples/01-imdd-link/simulate.py --plot --out imdd-figures
```

输出目录包含数据文件，以及 `imdd.pdf`、`imdd.svg` 和 `imdd.png`。PDF 嵌入字体，SVG 保留可编辑文字，PNG 为 600 dpi。只需计算结果时，省略 `--plot`。

## 排查 OptiSystem 工程

先复制 `.osd` 工程并保留关联输入文件。在 Windows PowerShell 5.1（`powershell.exe -STA`）中操作时，参考 [COM 指南](../references/optisystem15.md)。只想获取排查步骤时，可在 Codex 中这样提问。

> 用 $simulate-microwave-photonic-link 排查 OptiSystem 15 电端口监视器为空的问题。请说明怎样在批量运行前验证第 3 个扫参点，先不要打开工程。

实际运行时，提供工程副本、布局、器件、端口、迭代索引和输出目录。先检查单点返回的样本数、采样率和信号，再进行批量扫参。

## 常见问题

| 现象 | 优先检查 |
| --- | --- |
| 看不到入口 | 确认 `skills/` 下一级就是包含 `SKILL.md` 的文件夹。打开正确的项目，必要时重启 Codex。 |
| 同名技能出现两次 | 检查个人目录和项目目录，保留需要的版本。 |
| 找不到脚本或模块 | 从主技能目录执行，确认 `scripts/mwp_csv.py` 与两个 CSV 工具位于同一目录。 |
| 终端识别不了 Python | Windows 可试 `py -3 --version`，macOS 或 Linux 可试 `python3 --version`。后续命令中的 `python` 同步替换。 |
| 提示输出目录已存在 | 换用新的 `--out` 目录。已有结果会完整保留。 |
| 出图失败 | 运行 `python scripts/doctor.py --plot` 确认 Matplotlib 和字体。补齐依赖后重试，或省略 `--plot` 仅生成数据。 |
| 缺少频率列或出现重复频点 | 选对频率轴，插值前按通道、配置和扫描轮次分组。 |

在技能根目录运行 `python -B -m unittest discover -s tests -v` 可用临时数据检查脚本。还可以用[中英文题库](../tests/trigger_cases.csv)单独检查技能触发情况。
