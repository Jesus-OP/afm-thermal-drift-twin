"""Full-HD slides for the narrated video (one slide per narration segment).

Writes docs/video/slides/slide_XX.png (1920x1080) and docs/video/video_slides.pdf.
The narration for each slide is in docs/video/segments/XX.txt.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
OUT = ROOT / "docs" / "video"
(OUT / "slides").mkdir(parents=True, exist_ok=True)

DARK = "#23373b"
ACCENT = "#e8711a"
TEXT = "#191919"
GREY = "#6b6b6b"
URL = "github.com/Jesus-OP/afm-thermal-drift-twin"
W, H, DPI = 19.2, 10.8, 100


def new_slide(title, n):
    fig = plt.figure(figsize=(W, H), dpi=DPI)
    fig.patch.set_facecolor("white")
    if title:
        fig.patches.append(plt.Rectangle((0, 0.885), 1, 0.115, transform=fig.transFigure, color=DARK, zorder=-1))
        fig.text(0.03, 0.942, title, color="white", fontsize=38, va="center", ha="left", weight="normal")
    fig.text(0.03, 0.025, URL, color=GREY, fontsize=15, va="center")
    fig.text(0.97, 0.025, f"{n}", color=GREY, fontsize=15, va="center", ha="right")
    return fig


def image(fig, name, rect):
    ax = fig.add_axes(rect)
    ax.imshow(Image.open(FIG / f"{name}.png"))
    ax.set_axis_off()
    return ax


def bullets(fig, items, x, y, dy=0.105, size=27, width=None):
    for i, it in enumerate(items):
        fig.text(x, y - i * dy, it, fontsize=size, color=TEXT, va="top", ha="left", wrap=True)


def big_number(fig, x, y, value, label, size=64):
    fig.text(x, y, value, fontsize=size, color=ACCENT, weight="bold", va="top", ha="left")
    fig.text(x, y - 0.105, label, fontsize=24, color=TEXT, va="top", ha="left")


def caption(fig, text, y=0.12, size=30):
    fig.text(0.5, y, text, fontsize=size, color=TEXT, ha="center", va="center")


slides = []

# 1 -- title
fig = new_slide(None, 1)
fig.text(0.5, 0.85, "When Heat Bends the Image", fontsize=64, color=DARK, ha="center", weight="bold")
fig.text(0.5, 0.765, "A calibrated digital twin of thermal drift in AFM", fontsize=34, color=TEXT, ha="center")
image(fig, "fig03_reference_vs_distorted_A", [0.06, 0.13, 0.88, 0.58])
fig.text(0.5, 0.085, "Microscopy Hackathon 3  ·  challenge 2.10", fontsize=22, color=GREY, ha="center")
slides.append(fig)

# 2 -- synthetic instrument
fig = new_slide("A synthetic instrument stands in for the microscope", 2)
image(fig, "fig01_twin_states_sensors_drift_A", [0.02, 0.06, 0.48, 0.81])
bullets(fig, ["5 thermal nodes:\nstage, holder, scanner, frame, head",
              "PI heater that saturates;\nheating powered, cooling passive",
              "4 holder sensors with lag,\nbias, noise and quantisation",
              "X/Y/Z drift: expansion, bending,\nclamp hysteresis, creep, noise",
              "Hidden states are never shown\nto the model we fit"],
        0.53, 0.83, dy=0.15, size=27)
slides.append(fig)

# 3 -- identified twin
fig = new_slide("The twin: three thermal modes plus linear creep", 3)
fig.text(0.5, 0.79, r"$d_k(t)=\sum_{m=1}^{3} A_{km}\,\mathrm{LP}_{\tau_m}[u](t)+v_k\,t+c_k$",
         fontsize=44, color=TEXT, ha="center", va="center")
fig.text(0.5, 0.67, r"$\tau_m$ in s,   $A_{km}$ in nm/K,   $v_k$ in nm/min,   $u$ = holder sensor",
         fontsize=26, color=GREY, ha="center", va="center")
image(fig, "fig10_posterior_taus", [0.08, 0.21, 0.84, 0.43])
caption(fig, "Calibrated on ONE programme with time-stamped particle tracking: 1173 observations, 0.64 nm", y=0.15, size=28)
slides.append(fig)

# 4 -- validation
fig = new_slide("Held-out validation: programmes never used for fitting", 4)
image(fig, "fig08_validation_heldout", [0.02, 0.06, 0.58, 0.81])
big_number(fig, 0.63, 0.82, "2–6 nm", "error on drifts of up to 1.5 µm")
big_number(fig, 0.63, 0.57, "3", "unseen programmes, incl. a ramp\nthat saturates the heater", size=64)
big_number(fig, 0.63, 0.30, "73–99 %", "coverage of 90 % bootstrap bands", size=64)
slides.append(fig)

# 5 -- correction
fig = new_slide("Per-pixel correction and live scanner steering", 5)
image(fig, "fig12_correction_example_D_heating", [0.01, 0.47, 0.68, 0.40])
image(fig, "fig17_prospective_scan", [0.01, 0.06, 0.68, 0.40])
fig.text(0.71, 0.82, "10 K/min ramp,\nin-frame distortion:", fontsize=27, color=TEXT, va="top")
fig.text(0.71, 0.67, "none 48 nm\nclassical 16 nm", fontsize=27, color=GREY, va="top")
fig.text(0.71, 0.555, "twin 2 nm", fontsize=46, color=ACCENT, weight="bold", va="top")
fig.text(0.71, 0.37, "Live steering:\nregion offset", fontsize=27, color=TEXT, va="top")
fig.text(0.71, 0.24, "500 → 13 nm", fontsize=46, color=ACCENT, weight="bold", va="top")
slides.append(fig)

# 6 -- forecast
fig = new_slide("Forecasting drift from the known heating programme", 6)
image(fig, "fig14_forecast_horizons", [0.03, 0.25, 0.94, 0.58])
caption(fig, "20 min ahead:  twin ≈ 12 nm  ·  persistence 195 nm  ·  linear extrapolation 370 nm", y=0.15)
slides.append(fig)

# 7 -- agent
fig = new_slide("Should a Claude agent decide when to scan?", 7)
image(fig, "fig15_agent_vs_rules", [0.02, 0.25, 0.96, 0.60])
caption(fig, "Held-out B and E:  Claude 2.70  ·  best rule 2.48  ·  oracle 3.15   (n = 6, small)", y=0.165)
fig.text(0.5, 0.095, "Claude's transcripts exposed a bug in our forecast; fixed and reported", fontsize=24,
         color=GREY, ha="center", va="center")
slides.append(fig)

# 8 -- inverse design
fig = new_slide("Designing the heating programme instead of waiting", 8)
image(fig, "fig16_inverse_design", [0.03, 0.25, 0.94, 0.58])
caption(fig, "Time until the drift is quiet:  4 K/min ramp 15.1 min  ·  best plain ramp 9.3 min", y=0.165, size=28)
fig.text(0.5, 0.10, "twin-designed overshoot 7.2 min (checked on the ground truth)", fontsize=30, color=ACCENT,
         weight="bold", ha="center", va="center")
slides.append(fig)

# 9 -- negatives + reproducibility
fig = new_slide("What failed, and how to reproduce it", 9)
bullets(fig, ["Parametric Bayesian bands: about 10 % coverage (fixed by block bootstrap)",
              "Kalman filter on registered offsets: 3.9 → 49 nm (inherits registration bias)",
              "BIC picks degenerate models: we select only identifiable ones",
              "Our first input forecast had a bias bug, found via the agent"],
        0.05, 0.82, dy=0.105, size=29)
fig.patches.append(plt.Rectangle((0.05, 0.13), 0.90, 0.25, transform=fig.transFigure, color="#f3f3f3", zorder=-1))
fig.text(0.08, 0.33, "pip install -r requirements.txt", fontsize=30, family="monospace", color=TEXT, va="center")
fig.text(0.08, 0.255, "python scripts/run_all.py", fontsize=30, family="monospace", color=TEXT, va="center")
fig.text(0.08, 0.175, URL, fontsize=30, color=ACCENT, weight="bold", va="center")
slides.append(fig)

pngs = []
for i, fig in enumerate(slides, 1):
    p = OUT / "slides" / f"slide_{i:02d}.png"
    fig.savefig(p, dpi=DPI, facecolor="white")
    plt.close(fig)
    pngs.append(Image.open(p).convert("RGB"))
pngs[0].save(OUT / "video_slides.pdf", save_all=True, append_images=pngs[1:], resolution=100)
print("wrote", len(pngs), "slides", pngs[0].size)
