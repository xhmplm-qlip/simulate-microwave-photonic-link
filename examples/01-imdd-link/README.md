# IMDD 基础案例 · 从射频驱动到接收端信噪比

[English](README.en.md) · [项目首页](../../README.zh-CN.md) · [安装指南](../../docs/guide.zh-CN.md)

用一个 1 GHz 单音驱动正交偏置的马赫–曾德尔调制器（MZM），经过有损光纤后由 PIN 光电二极管直接探测。比较时域仿真的基波增益与小信号解析解，再扫输入功率观察增益压缩。

## 运行

以下命令从 Skill 根目录执行。计算和 CSV 验证只用 Python 3.10+ 标准库，无需 OptiSystem、NumPy 或 MATLAB。每次给 `--out` 指定一个尚未创建的目录。所有文件生成成功后才会一起写入目标目录。若目录已存在，脚本会停止并保留上次结果。

```sh
python examples/01-imdd-link/simulate.py --out imdd-output
python scripts/check_mwp_export.py imdd-output/sweep.csv --mode analog --strict
```

安装 Matplotlib 和 Times New Roman 后，加 `--plot` 可生成四联图。只运行数值仿真无需这些绘图依赖。第二条命令将传输距离增加到 20 km，并把结果放入另一个目录。

```sh
python examples/01-imdd-link/simulate.py --out imdd-paper --plot
python examples/01-imdd-link/simulate.py --fiber-km 20 --input-dbm -10 --out imdd-20km
```

| 输出文件 | 内容 |
| --- | --- |
| `summary.json` | 技能版本、参数、工作点、采样设置、各项噪声电流谱密度和解析校验 |
| `waveform.csv` | 256 个时域采样点，包含驱动电压、MZM 输出光功率、PIN 入射光功率、光电流和负载交流电压 |
| `sweep.csv` | −30 至 +12 dBm 的 43 个输入功率点，步长 1 dB |
| `imdd.pdf`、`imdd.svg`、`imdd.png` | 加 `--plot` 时生成，宽 178 mm，PDF 嵌入 Times New Roman，SVG 保留可编辑文本，PNG 为 600 dpi |

![默认工作点的驱动与接收波形、增益压缩及信噪比](preview.png)

**图 1　正交偏置下的 IMDD 链路响应。** (a) MZM 电驱动。(b) 去掉直流分量后的负载电压。(c) 基波链路增益，黑色虚线为小信号极限。(d) 在 1 MHz 等效噪声带宽内的信噪比。橙色圆点标出所选输入功率，蓝色和绿色实线分别连接 43 个仿真工作点。导出的 SVG 需在装有 Times New Roman 的环境中查看。

## 默认参数和参考平面

| 位置 | 参数 |
| --- | --- |
| MZM 电输入 | 1 GHz，−10 dBm 实际送达 50 Ω，峰值 0.100 V |
| 连续光源 | 10 dBm，即 10 mW |
| MZM | 半波电压 4 V，最大透射时插损 3 dB，正交偏置另减半 |
| 光纤 | 10 km，衰减 0.2 dB/km，只计损耗并去掉共同传播延时 |
| PIN | 响应度 0.8 A/W，理想电流源驱动单个 50 Ω 负载 |
| 噪声 | 290 K，RIN 为 −155 dBc/Hz，等效噪声带宽 1 MHz |
| 采样 | 每周期 128 点，共 2 周期，采样率 128 GSa/s |

示例假定 MZM 和 PIN 在所用频带内响应平坦，忽略色散、啁啾、暗电流与探测器饱和。`--input-dbm` 只选择时域波形和摘要的工作点，功率扫描范围保持不变。其余参数集中在 [simulate.py](simulate.py) 的 `Link` 中。

## 复核计算

公式使用 W、V、A、Ω 和 Hz。`Pmax` 是 MZM 最大透射时的输出光功率，`Tf` 是光纤功率透射率，`ρ` 是 PIN 响应度。

```text
Vpk = sqrt(2 Rin Pin)
v(t) = Vpk cos(2πft)
Pmax = Plaser × 10^(−ILmax/10)
Pmzm(t) = Pmax × [1 + cos(π/2 + πv(t)/Vπ)] / 2
Tf = 10^(−αL/10)
i(t) = ρ Tf Pmzm(t)
Idc = ρ Tf Pmax / 2
Gsmall = (π Idc / Vπ)² Rin RL
```

对去直流的光电流进行整周期正余弦投影，得到基波峰值 `I1pk`。输出基波功率为 `I1pk² RL / 2`。MZM 工作在负斜率正交点，负载交流电压与驱动反相。大信号时部分功率转入谐波，因此仅用基波计算增益。

用单边电流噪声谱密度估算负载电压噪声。热噪声、散粒噪声和基于平均光电流的 RIN 项相互独立。波形文件保存确定性信号，噪声通过指定带宽解析积分。

```text
Si = 4 kB T / RL + 2 q Idc + 10^(RIN_dBc_Hz/10) Idc²
Vnoise² = Si B RL²
Pnoise_equiv = Vnoise² / RL
SNR_dB = 10 log10(Pfundamental / Pnoise_equiv)
```

这里的 `noise_floor_dBm` 是同一负载上的等效积分噪声功率。1 MHz 指接收机等效噪声带宽，2 ns 波形记录用于基波投影。噪声项定义参见 [Chalmers 光电探测噪声分析，第 5.2 节](https://publications.lib.chalmers.se/records/fulltext/156453.pdf#page=27) 和 [RIN 测量说明](https://web.ece.ucsb.edu/oewiki/images/7/7a/Lightwave_Signal_Analyzers_Measure_Relative_Intensity_Noise.pdf#page=4)。

## 预期结果

| 默认工作点 | 结果 |
| --- | ---: |
| PIN 平均入射光功率 | 1.58114 mW |
| 平均光电流 | 1.26491 mA |
| 基波输出电功率 | −36.08430 dBm |
| 链路增益 | −26.08430 dB |
| 小信号解析增益 | −26.07760 dB |
| 1 MHz 内等效噪声 | −102.10561 dBm |
| 信噪比 | 66.02131 dB |

脚本自动检查直流电流和 −30 dBm 时的小信号增益。默认小信号偏差约 0.000067 dB。把光纤长度从 10 km 改为 20 km 时，光功率多损失 2 dB，基波电功率多损失 4 dB。这个对照可检查光功率与射频电功率的换算。
