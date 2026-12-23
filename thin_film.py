
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os

from m1dls import prettyplot as prplt
from m1dls import event_aligned_plot_functions as pf


# ==========================================================
# Gaussian model
# ==========================================================
def gaussian(x, a, b, c, d):
    return a * np.exp(-((x - b) / c) ** 2) + d


prplt.set_fontsize(10)


# ==========================================================
# Load CSV data
# ==========================================================
data_folder =  '/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/axial_res/'

data = pd.read_csv(
    os.path.join(data_folder, "Values.csv")
)

# Axial sampling interval (µm)
step_size = 0.4

frame = data["Frame"].values.astype(float) * step_size

# Center axial range around zero
# frame = frame - (frame.max()-frame.min()) / 2

# Background correction and normalization
background = -4929
mean_intensity = (
    data["Mean"].values.astype(float) - background
) / 10000

# Remove invalid values
valid = np.isfinite(frame) & np.isfinite(mean_intensity)
frame = frame[valid]
mean_intensity = mean_intensity[valid]


# ==========================================================
# Gaussian fit
# ==========================================================
baseline = np.mean(
    np.concatenate([
        mean_intensity[:3],
        mean_intensity[-3:]
    ])
)

a0 = max(np.max(mean_intensity) - baseline, 1e-9)
b0 = frame[np.argmax(mean_intensity)]
c0 = (frame.max() - frame.min()) / 4
d0 = baseline

p0 = [a0, b0, c0, d0]

popt, pcov = curve_fit(
    gaussian,
    frame,
    mean_intensity,
    p0=p0,
    bounds=(
        [0, frame.min(), 1e-9, -np.inf],
        [np.inf, frame.max(), np.inf, np.inf]
    ),
    maxfev=10000
)

a, b, c, d = popt


# ==========================================================
# Analytical FWHM
# ==========================================================
fwhm_value = 2 * np.sqrt(np.log(2)) * abs(c)

fwhm_start = b - fwhm_value / 2
fwhm_end = b + fwhm_value / 2

halfMax = d + a / 2
maxVal = d + a

print(f"Gaussian center: {b:.3f} µm")
print(f"Gaussian amplitude: {a:.4f}")
print(f"Gaussian offset: {d:.4f}")
print(f"Gaussian width c: {c:.4f} µm")
print(f"Axial FWHM: {fwhm_value:.3f} µm")


# ==========================================================
# Fitted curve
# ==========================================================
x_fit = np.linspace(
    min(frame.min(), fwhm_start),
    max(frame.max(), fwhm_end),
    2000
)

y_fit = gaussian(x_fit, *popt)


# ==========================================================
# Plotting
# ==========================================================
fig, ax = plt.subplots(figsize=(5, 3))

# Original data
ax.plot(
    frame,
    mean_intensity,
    'bo',
    ms=8,
    label="Original Data"
)

# Gaussian fit
ax.plot(
    x_fit,
    y_fit,
    'k-',
    lw=3,
    label="Gaussian Fit"
)

# Half maximum
ax.hlines(
    y=halfMax,
    xmin=fwhm_start,
    xmax=fwhm_end,
    colors='red',
    linestyles='--',
    linewidth=2,
    alpha=0.7
)

# FWHM boundaries
ax.axvline(
    fwhm_start,
    linestyle='--',
    color='green',
    linewidth=2
)

ax.axvline(
    fwhm_end,
    linestyle='--',
    color='green',
    linewidth=2
)

# Shaded FWHM region
ax.axvspan(
    fwhm_start,
    fwhm_end,
    color=(0.9, 0.9, 0.7),
    alpha=0.3
)

# Peak marker
ax.plot(
    b,
    maxVal,
    'ro',
    markersize=10
)

# FWHM annotation
ax.text(
    b+15,
    halfMax,
    f"FWHM = {fwhm_value:.2f} µm",
    ha='center',
    va='bottom',
    fontsize=12,
    color='black'
)

# Labels
prplt.xlabel("Depth (µm)")
prplt.ylabel("Mean Intensity (a.u.)")

ax.legend(loc="upper right")
ax.grid(True, alpha=0.3)

prplt.no_box()
plt.tight_layout()

pf.save_figure(
    fig,
    os.path.join(data_folder, 'resolution'),
    png='on'
)

plt.show()
