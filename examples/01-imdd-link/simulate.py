"""Single-tone MZM IMDD link. Run with Python 3.10+ and the standard library."""
import argparse
import csv
from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import sys
import tempfile

Q = 1.602176634e-19  # C
K_B = 1.380649e-23  # J/K


@dataclass(frozen=True)
class Link:
    laser_dBm: float = 10.0
    vpi_V: float = 4.0
    max_transmission_loss_dB: float = 3.0
    fiber_km: float = 10.0
    loss_dB_per_km: float = 0.2
    responsivity_A_W: float = 0.8
    drive_ohm: float = 50.0
    load_ohm: float = 50.0
    frequency_GHz: float = 1.0
    temperature_K: float = 290.0
    rin_dBc_Hz: float = -155.0
    noise_bandwidth_Hz: float = 1e6
    samples_per_cycle: int = 128
    cycles: int = 2

    @property
    def peak_optical_W(self):
        """MZM output at maximum transmission, before the quadrature factor."""
        return 1e-3 * 10 ** ((self.laser_dBm - self.max_transmission_loss_dB) / 10)

    @property
    def fiber_transmission(self):
        return 10 ** (-self.loss_dB_per_km * self.fiber_km / 10)

    @property
    def ideal_dc_A(self):
        return self.peak_optical_W * self.fiber_transmission * self.responsivity_A_W / 2

    @property
    def small_signal_gain_dB(self):
        slope = self.ideal_dc_A * math.pi / self.vpi_V
        return 10 * math.log10(slope**2 * self.drive_ohm * self.load_ohm)


def dbm(watts):
    return 10 * math.log10(watts * 1e3)


def noise_psd(link, dc):
    """Independent one-sided current densities across one load, in A²/Hz."""
    return {
        "thermal": 4 * K_B * link.temperature_K / link.load_ohm,
        "shot": 2 * Q * dc,
        "rin": 10 ** (link.rin_dBc_Hz / 10) * dc**2,
    }


def simulate(link, input_dBm):
    """Direct time sampling at quadrature. Refer all times to the delayed RF input."""
    vpk = math.sqrt(2 * link.drive_ohm * 1e-3 * 10 ** (input_dBm / 10))
    n = link.cycles * link.samples_per_cycle
    angles = [math.tau * k / link.samples_per_cycle for k in range(n)]
    drive = [vpk * math.cos(a) for a in angles]
    optical = [link.peak_optical_W * (1 + math.cos(math.pi/2 + math.pi*v/link.vpi_V)) / 2
               for v in drive]
    received = [p * link.fiber_transmission for p in optical]
    current = [p * link.responsivity_A_W for p in received]
    dc = math.fsum(current) / n
    ac = [i - dc for i in current]
    # Peak fundamental from a coherent two-sided Fourier projection. Exclude harmonics.
    x = 2 * math.fsum(i * math.cos(a) for i, a in zip(ac, angles)) / n
    y = 2 * math.fsum(i * math.sin(a) for i, a in zip(ac, angles)) / n
    p_rf = (x*x + y*y) * link.load_ohm / 2
    p_noise = math.fsum(noise_psd(link, dc).values()) * link.noise_bandwidth_Hz * link.load_ohm
    gain = dbm(p_rf) - input_dBm
    metrics = {
        "frequency_GHz": link.frequency_GHz, "input_power_dBm": input_dBm,
        "output_power_dBm": dbm(p_rf), "gain_dB": gain,
        "compression_dB": link.small_signal_gain_dB - gain,
        "drive_peak_V": vpk, "pd_optical_mean_mW": 1e3 * math.fsum(received) / n,
        "pd_dc_mA": dc * 1e3, "noise_floor_dBm": dbm(p_noise),
        "snr_dB": dbm(p_rf) - dbm(p_noise),
    }
    waveform = [
        {"time_ns": k / (link.frequency_GHz * link.samples_per_cycle),
         "drive_V": drive[k], "mzm_output_mW": optical[k] * 1e3,
         "pd_input_mW": received[k] * 1e3, "pd_current_mA": current[k] * 1e3,
         "load_ac_mV": ac[k] * link.load_ohm * 1e3}
        for k in range(n)
    ]
    return metrics, waveform


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def run(link, input_dBm, out, plot=False):
    """Publish one complete dataset. Keep earlier runs intact even if plotting fails."""
    out = Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError("Output already exists. Choose a new --out directory for this run.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".imdd-", dir=out.parent) as work:
        stage = Path(work) / "run"
        stage.mkdir()
        result = write_results(link, input_dBm, stage, plot)
        stage.rename(out)
    return result


def write_results(link, input_dBm, out, plot):
    point, waveform = simulate(link, input_dBm)
    sweep = [simulate(link, p)[0] for p in range(-30, 13)]
    checks = {
        "dc_relative_error": abs(point["pd_dc_mA"] / (link.ideal_dc_A * 1e3) - 1),
        "small_signal_error_dB_at_minus30_dBm": abs(sweep[0]["gain_dB"] - link.small_signal_gain_dB),
    }
    if checks["dc_relative_error"] > 1e-10 or checks["small_signal_error_dB_at_minus30_dBm"] > 0.001:
        raise ValueError(f"Analytical cross-check failed: {checks}")
    summary = {
        "skill_version": (Path(__file__).resolve().parents[2] / "VERSION").read_text(
            encoding="utf-8").strip(),
        "model": "Numerical MZM IMDD, quadrature, loss-only fiber, one PIN load",
        "parameters": asdict(link), "operating_point": point,
        "sample_rate_Hz": link.frequency_GHz * 1e9 * link.samples_per_cycle,
        "sample_count": len(waveform), "small_signal_gain_dB": link.small_signal_gain_dB,
        "noise_current_psd_A2_per_Hz": noise_psd(link, point["pd_dc_mA"] / 1e3),
        "checks": checks,
    }
    write_csv(out / "waveform.csv", waveform)
    write_csv(out / "sweep.csv", sweep)
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    if plot:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        try:
            from plot_imdd import render
        finally:
            sys.path.pop(0)
        render(out)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("imdd-output"))
    parser.add_argument("--fiber-km", type=float, default=Link.fiber_km)
    parser.add_argument("--input-dbm", type=float, default=-10,
                        help="Operating point in the -30 to +12 dBm sweep")
    parser.add_argument("--plot", action="store_true", help="Render PDF, SVG and 600 dpi PNG with Matplotlib and Times New Roman")
    args = parser.parse_args()
    if not -30 <= args.input_dbm <= 12:
        parser.error("--input-dbm must be in [-30, 12]")
    if not math.isfinite(args.fiber_km) or args.fiber_km < 0:
        parser.error("--fiber-km must be finite and nonnegative")
    try:
        result = run(Link(fiber_km=args.fiber_km), args.input_dbm, args.out, args.plot)
    except ModuleNotFoundError as exc:
        if args.plot and exc.name == "matplotlib":
            parser.error("Install Matplotlib with python -m pip install -r requirements-plot.txt "
                         "or omit --plot.")
        parser.error(f"Missing module {exc.name}. Run python scripts/doctor.py.")
    except OSError as exc:
        parser.error(f"{type(exc).__name__}: check the skill files and --out directory permissions")
    except (ValueError, ArithmeticError, RuntimeError, ImportError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
