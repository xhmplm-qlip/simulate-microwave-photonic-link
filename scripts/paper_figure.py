"""Shared Matplotlib settings for quantitative figures. Fonts are not bundled."""
from pathlib import Path

from matplotlib import font_manager, rc_context

FONT = "Times New Roman"
BLUE = "#195B93"
COPPER = "#AD491D"
TEAL = "#00695D"
INK = "#1A2026"


def check_face(weight):
    """Check the matched file. Matplotlib may choose a nearby weight in the same family."""
    expected = {"normal": 400, "bold": 700}[weight]
    label = "Regular" if weight == "normal" else "Bold"
    try:
        props = font_manager.FontProperties(family=FONT, weight=weight, style="normal")
        face = font_manager.get_font(font_manager.findfont(props, fallback_to_default=False))
        table = face.get_sfnt_table("OS/2") or {}
        if (face.family_name != FONT or table.get("usWeightClass") != expected
                or table.get("fsSelection", 0) & 1):
            raise ValueError("Font face mismatch")
    except (ValueError, RuntimeError, OSError) as exc:
        raise ValueError(f"Install {FONT} {label} before rendering figures.") from exc


def paper_style():
    """Return a local rc context and refuse silent substitution of the paper font."""
    for weight in ("normal", "bold"):
        check_face(weight)
    return rc_context({
        "font.family": [FONT], "font.size": 8, "axes.labelsize": 9,
        "axes.labelpad": 3, "axes.linewidth": 0.65, "axes.grid": False,
        "axes.edgecolor": INK, "axes.labelcolor": INK, "text.color": INK,
        "xtick.color": INK, "ytick.color": INK,
        "xtick.direction": "in", "ytick.direction": "in",
        "xtick.top": True, "ytick.right": True,
        "xtick.major.size": 3, "ytick.major.size": 3,
        "xtick.major.width": 0.65, "ytick.major.width": 0.65,
        "xtick.major.pad": 3, "ytick.major.pad": 3,
        "lines.linewidth": 1.2, "legend.fontsize": 7.5,
        "legend.frameon": False, "figure.facecolor": "white",
        "axes.facecolor": "white", "savefig.facecolor": "white",
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "pdf.use14corefonts": False, "text.usetex": False,
        "mathtext.fontset": "custom", "mathtext.rm": FONT,
        "mathtext.it": FONT + ":italic", "mathtext.bf": FONT + ":bold",
    })


def save_paper(fig, stem):
    """Keep the specified physical dimensions for all formats."""
    for suffix in (".pdf", ".svg", ".png"):
        fig.savefig(Path(stem).with_suffix(suffix), dpi=600)
