# 参与微波光子链路仿真与分析 Skill 的开发

[English](CONTRIBUTING.md) · **简体中文** · [项目首页](README.zh-CN.md) · [试用反馈](FEEDBACK.md)

即使没有修改代码，也欢迎提交可复现的研究问题。例如，导出 CSV 时改变保留的小数位数，导致同一组增益数据的核验结果发生变化。提供两行样例和预期容差就能帮助定位原因。

## 反馈研究结果

1. 从[反馈指南](FEEDBACK.md)选择表单。使用试用包时，也可通过收到试用包的渠道回复。附上 `python scripts/doctor.py` 输出的版本号。
2. 写出能复现现象的最短命令或原始提问，列出实际结果、预期结果、单位、参考平面，以及用于核对的公式、仪器设置或资料来源。
3. 用合成数据替换私有测量记录，提交前检查 `--share` 摘要。移除个人路径、设备地址、账号、未公开设计和密钥。

## 提交改动

通过公开仓库参与时，先 Fork 仓库，在独立分支完成一项修改，再提交 Pull Request。说明研究问题、关键假设、测试方法和结果。试用包用户也可通过原渠道提供针对该版本的小型补丁。

| 改动内容 | 建议提供的验证依据 |
| --- | --- |
| 链路模型或计算 | 标明光电参考平面、阻抗、峰值或有效值、单位和带宽，附一组独立计算及一个边界条件。 |
| 新案例或响应曲线 | 提供精简的合成数据、预期输出和可复现命令。分别标明数值仿真、仿真软件导出和实验测量。 |
| 触发与任务分流 | 提供中英文自然提问、预期首选指南及一个相近反例。参照[评测方法](tests/trigger-cases.md)，固定模型和客户端再比较。 |
| 科研绘图 | 遵循[绘图规范](references/figures.md)，核对 Times New Roman 正体与粗体、物理单位及印刷尺寸下的可读性。 |

修改用户操作步骤时同步更新中英文说明。请确保贡献的材料可按 [MIT 许可证](LICENSE) 分发。厂商手册、论文和第三方数据集请链接到原始来源。安装程序、字体文件、原始采集记录和私有 `.osd` 工程请留在本地。

## 在技能根目录测试

使用 Python 3.10 或更高版本。基础测试使用标准库和合成数据，不启动 OptiSystem，也不向模型发送提问。

```sh
python scripts/doctor.py
python -B -m unittest discover -s tests -v
python scripts/release.py
```

涉及绘图时，安装[绘图依赖](requirements-plot.txt)后运行 `python scripts/doctor.py --plot`。涉及 COM 时，说明使用的仿真软件版本及在工程副本上验证的操作。在 Pull Request 中列出尚未测试的平台。

## 核验收到的试用包

将 ZIP 和同名 `.zip.sha256` 文件放在一起，先按[安装指南](docs/guide.zh-CN.md)核对校验值。如果在压缩包旁边直接解压出了技能文件夹，请在包含 `SKILL.md` 的目录打开终端。此时原 ZIP 在上一级目录。

```sh
python scripts/release.py --verify ../simulate-microwave-photonic-link-v0.2.0-beta.2.zip
```

如果已移动技能文件夹，请把参数换成用双引号括起的 ZIP 实际路径。脚本会校验文件摘要，逐项比对压缩包与本地源码，再从新的临时目录解压运行测试。

## 制作试用包

维护者需同步更新 [VERSION](VERSION)、[更新记录](CHANGELOG.md)首条记录、[CITATION.cff](CITATION.cff)、[CITATION.bib](CITATION.bib) 和两个 README 中的引用信息，使用本次试用日期及实际版本号。若创建标签，名称为 `v` 加版本号。增删文件时核对[分发清单](release-files.txt)，只有清单中的文件会进入 ZIP。

同步更新中英文贡献指南中的压缩包文件名，再按顺序运行以下命令。前两条需要联网获取引用校验工具和指定版本的格式规范。打包脚本本身可离线使用。

```sh
python -m pip install check-jsonschema==0.40.0
python -m check_jsonschema --schemafile https://raw.githubusercontent.com/citation-file-format/citation-file-format/396f738fb025b1d8acdb02a56ffc923f95dc8999/schema.json --default-filetype yaml CITATION.cff
python scripts/release.py --plot --out dist
```

脚本会在临时目录解压并运行测试，全部通过后才写入压缩包和同名 `.sha256` 文件。目标文件已存在且内容不同时会停止。维护者可用以下命令复查自己生成在 `dist/` 下的文件。

```sh
python scripts/release.py --verify dist/simulate-microwave-photonic-link-v0.2.0-beta.2.zip
```

[自动化工作流](.github/workflows/check.yml)在 Windows、macOS 和 Ubuntu 上运行基础测试，随后校验引用格式并检查分发包。手动运行或推送匹配的版本标签时，工作流将压缩包和校验文件保留 14 天供下载。公开发布由维护者另行决定。
