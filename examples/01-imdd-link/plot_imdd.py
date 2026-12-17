"""Render the exported IMDD waveforms and sweep at double-column width."""
import csv
import json
from pathlib import Path
import sys


def series(path, column):
    with path.open(newline="", encoding="utf-8") as stream:
        return [float(r[column]) for r in csv.DictReader(stream)]


def render(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
    try:
        from paper_figure import BLUE, COPPER, INK, TEAL, paper_style, save_paper
    finally:
        sys.path.pop(0)

    result = json.loads((out / "summary.json").read_text(encoding="utf-8"))
    link, point = result["parameters"], result["operating_point"]
    wave, sweep = out / "waveform.csv", out / "sweep.csv"
    time = series(wave, "time_ns")
    power = series(sweep, "input_power_dBm")
    with paper_style():
        fig, axes = plt.subplots(2, 2, figsize=(178/25.4, 116/25.4))
        fig.subplots_adjust(left=.111, right=.975, bottom=.108, top=.94,
                            hspace=.46, wspace=.32)
        a, b, c, d = axes.flat
        for ax, tag, label in zip(axes.flat, "abcd", (
                "MZM drive voltage (mV)", "AC load voltage (mV)",
                "RF link gain (dB)", "SNR (dB)")):
            ax.text(-.225, 1.045, f"({tag})", transform=ax.transAxes, weight="bold",
                    fontsize=10, ha="left", va="bottom")
            ax.set_ylabel(label)
            ax.set_xlabel("Time (ns)" if ax in (a, b) else "RF input power (dBm)")
            ax.yaxis.set_major_locator(MaxNLocator(5))
            ax.margins(y=.14)
        for ax, signal, color in ((a, [v*1e3 for v in series(wave, "drive_V")], BLUE),
                                  (b, series(wave, "load_ac_mV"), TEAL)):
            ax.plot(time, signal, color=color)
            end = link["cycles"] / link["frequency_GHz"]
            ax.set_xticks([end * i / 4 for i in range(5)])
            ax.set_xlim(0, end)
        c.axhline(result["small_signal_gain_dB"], color=INK, lw=.85, ls=(0, (4, 3)),
                  label="Small-signal limit", zorder=3)
        for ax, name, color in ((c, "gain_dB", BLUE), (d, "snr_dB", TEAL)):
            ax.plot(power, series(sweep, name), color=color, label="Time-domain model")
            ax.plot(point["input_power_dBm"], point[name], "o", ms=4.7,
                    markeredgewidth=.55, markeredgecolor="white", color=COPPER,
                    label=f"Operating point ({point['input_power_dBm']:g} dBm)", zorder=4)
            ax.set_xticks([-30, -20, -10, 0, 10])
            ax.set_xlim(-31.5, 13.5)
        c.legend(loc="lower left", borderaxespad=.5, handlelength=2.3)
        d.text(.05, .92, f"Noise bandwidth: {link['noise_bandwidth_Hz']/1e6:g} MHz",
               transform=d.transAxes, va="top")
        save_paper(fig, out / "imdd")
        plt.close(fig)
