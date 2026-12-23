import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
from m1dls import prettyplot as prplt
from m1dls import event_aligned_plot_functions as pf

# -----------------------------
# Gaussian model with offset
# -----------------------------
def gaussian(x, a, b, c, d):
    return a * np.exp(-((x - b) / c) ** 2) + d


prplt.set_fontsize(10)
# -----------------------------
# Load CSV data
# -----------------------------
data_folder = '/path/to/data/folder/LFoV/20261022 AcuteQdot605-1700nm/axial_res/'
data = pd.read_csv(data_folder + "Values.csv")
frame = data["Frame"].values*0.4
frame = frame - int(frame[-1]/2)
background = -4929
mean_intensity = (data["Mean"].values-background)/10000

all_frame = data["Frame"].values*0.4
all_frame = all_frame - int(all_frame[-1]/2)
all_intesnsity = (data["Mean"].values-background)/10000

# -----------------------------
# Gaussian Fit
# -----------------------------
# Initial parameter guesses
baseline = np.mean(np.concatenate((mean_intensity[:3], mean_intensity[-3:])))
a0 = np.max(mean_intensity) - baseline
b0 = frame[np.argmax(mean_intensity)]
c0 = (frame.max() - frame.min()) / 4
d0 = baseline
p0 = [a0, b0, c0, d0]

popt, pcov = curve_fit(gaussian, frame, mean_intensity, p0=p0)
a, b, c, d = popt


# -----------------------------
# Generate fitted curve
# -----------------------------
x_fit = np.linspace(frame.min(), frame.max(), 1000)
y_fit = gaussian(x_fit, a, b, c, d)

maxVal = y_fit.max()
actual_max_frame = x_fit[np.argmax(y_fit)]

baseline = d  # the constant offset from the Gaussian fit
halfMax = baseline + (maxVal - baseline) / 2

# FWHM
above = y_fit >= halfMax
fwhm_frames = x_fit[above]
fwhm_start = fwhm_frames.min()
fwhm_end = fwhm_frames.max()
fwhm_value = fwhm_end - fwhm_start


# -----------------------------
# Plotting
# -----------------------------
fig = plt.figure(figsize=(5, 3.5))

plt.plot(all_frame, all_intesnsity, 'bo', ms=8)
plt.plot(x_fit, y_fit, 'k-', lw=3)
plt.grid(True)

# Half max line
# Plot half-maximum line ONLY between FWHM start and end
plt.hlines(
    y=halfMax,
    xmin=fwhm_start,
    xmax=fwhm_end,
    colors='red',
    linestyles='--',
    linewidth=2,
    alpha=0.7
)

# Add text centered between FWHM start & end
plt.text(
    (fwhm_start + fwhm_end)/2+15,      # X = center of FWHM region
    halfMax,                   # Slightly above the line
    f"FWHM = {fwhm_value:.2f} µm",
    ha='center',
    va='bottom',
    fontsize=12,
    color='black',
    # bbox=dict(facecolor='white', edgecolor='red', boxstyle='round,pad=0.2')
)


# FWHM boundaries
plt.axvline(fwhm_start, linestyle='--', color='green', linewidth=2)
plt.axvline(fwhm_end, linestyle='--', color='green', linewidth=2)

# FWHM shaded region
plt.fill_between([fwhm_start, fwhm_end],
                 [plt.ylim()[0], plt.ylim()[0]],
                 [plt.ylim()[1], plt.ylim()[1]],
                 color=(0.9, 0.9, 0.7), alpha=0.3)

# Max point
plt.plot(actual_max_frame, maxVal, 'ro', markersize=12)

# Labels
prplt.xlabel("Depth (µm)")
prplt.ylabel("Mean Intensity\n(Photons/Pulse)")
prplt.no_box()
plt.legend([
    "Original Data", "Gaussian Fit",
    # "Half-Maximum", "FWHM Boundaries",
    # "FWHM Region", "Peak Maximum"
], loc="upper right")
#
# plt.xlim([all_frame.min() - 0.5, all_frame.max() + 0.5])
# plt.ylim([1, mean_intensity.max() * 1.5])
plt.tight_layout()
pf.save_figure(fig, data_folder + 'resolution', png='on')
plt.show()

