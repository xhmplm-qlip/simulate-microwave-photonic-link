# Release notes · 更新记录

[English overview](README.md) · [中文首页](README.zh-CN.md) · [Version](VERSION)

## 0.2.0-beta.2 · 2026-12-17

Local trial ZIP · 本地试用包

- Added the MIT license, English and Chinese contribution guides, Citation File Format metadata and a BibTeX entry.
- Added cross-platform test jobs and a local release check that tests the unpacked ZIP and verifies its SHA-256 digest.
- 新增 MIT 许可证、中英文贡献指南、科研引用元数据和 BibTeX 条目。
- 新增跨平台测试工作流和本地发布检查，解压试用包后执行测试并核验 SHA-256 校验值。

## 0.2.0-beta.1 · 2026-12-17

Local trial ZIP · 本地试用包

- **Installation** — `python scripts/doctor.py` checks the numerical workflow using temporary data. Add `--plot` to require a successful figure export. The IMDD summary records the skill version.
- **Privacy** — The CSV checker saves the basename by default. Both CSV tools support `--share` for diagnostic summaries and omit invalid cell contents from errors.
- **Calculation** — Power-pair tables work without frequency. The gain check accepts a deviation of exactly 0.05 dB.
- **Figures** — The renderer verifies both Times New Roman faces. Each IMDD run requires a new `--out` directory and publishes data and optional plots together.

- **安装**　`python scripts/doctor.py` 用临时数据检查数值流程，加 `--plot` 可验证完整出图。IMDD 摘要记录技能版本。
- **隐私**　CSV 检查默认仅记录文件名。两个工具支持 `--share` 反馈摘要，报错时省略原始单元格内容。
- **计算**　支持无频率列的输入输出功率表，修正恰好相差 0.05 dB 时增益核验结果不一致的问题。
- **绘图**　检查 Times New Roman 正体和粗体。每次仿真使用新的 `--out` 目录，数据和选定的图片同时生成成功后再交付。
