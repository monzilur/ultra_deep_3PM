import os
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt
from scipy.signal import fftconvolve
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.gridspec as gridspec

prplt.set_fontsize(16)

# Load the mean image
data_folder = '/path/to/data/folder/Fig2/DG/1725_4/'
fps = 6.18
suffix = '2'
ind = np.arange(int(500 * fps), int(1750 * fps))
avg_window = int(fps*3)

# Load ROI data
roi_data = pd.read_csv(data_folder + 'Results.csv')
mean_columns = [col for col in roi_data.columns if col.startswith('Mean') and col[4:].isdigit()]
area_columns = [col for col in roi_data.columns if col.startswith('Area') and col[4:].isdigit()]

roi_to_plot = np.arange(1,len(mean_columns))#

photon_conv_factor = 10000
background_val = -2650
traces_per_subplot = 999999   # infinite → all in one subplot
y_scale_factor = 0.8
n_to_plot = len(roi_to_plot)

# -------------------------
# Create 20% / 80% layout
# -------------------------
fig = plt.figure(figsize=(5, 5))

gs = gridspec.GridSpec(
    n_to_plot, 1,              # n rows, 1 column
    height_ratios=[1] * n_to_plot,
    hspace=0
)

# -------------------------
# Bottom subplots: each ROI trace
# -------------------------
time = np.arange(0, roi_data[mean_columns[0]].shape[0]) * (1 / fps)
kernel = np.ones(avg_window) / avg_window

for i in range(n_to_plot):
    ax = fig.add_subplot(gs[i])  # subplot for this ROI

    mean_col = mean_columns[roi_to_plot[i]]
    area_col = area_columns[roi_to_plot[i]]

    signal = (roi_data[mean_col] - background_val) / photon_conv_factor
    signal = signal * roi_data[area_col] * fps

    running_avg = fftconvolve(signal, kernel, mode="same")
    ax.plot(time[ind], signal[ind], linewidth=0.5, color='black')
    ax.plot(time[ind], running_avg[ind], linewidth=2, color='gray')
    ylim = ax.get_ylim()
    # ax.set(ylim=[700, ylim[1]])

    n_bottom = int(0.7 * len(running_avg))
    bottom_vals = np.partition(running_avg, n_bottom)[:n_bottom]
    bottom_mean = bottom_vals.mean()

    yticks = [int(bottom_mean/100)*100, int(running_avg.max()/100)*100]
    ax.set_yticks(yticks)
    ax.set_yticklabels([str(yticks[0]), str(yticks[-1])])
    # ax.set_xlim([0, 360])

    # Y-axis formatting
    if i == n_to_plot-1:
        ax.set_ylabel(f"Photons per sec\n#{roi_to_plot[i]}")
    else:
        ax.set_ylabel(f"#{roi_to_plot[i]}")
    ax.tick_params(axis="y", left=True, labelleft=True)

    # Optional: set nice y-limits automatically
    # ax.set_ylim([signal.min()*0.9, signal.max()*1.1])

    # Remove top/right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    # Only xlabel for last subplot
    if i == n_to_plot - 1:
        ax.set_xlabel("Time (s)")
    else:
        ax.set_xticklabels([])

plt.tight_layout()
pf.save_figure(fig, data_folder + 'ROIs_' + suffix, png='on')
plt.show()
#
# fig = plt.figure(figsize=(5, 5))
# plt.imshow(mean_image_array, cmap='gray')
# plt.axis('off')
# pf.save_figure(fig, data_folder + 'mean_image_smooth', png='on')

print(f"Plotted {n_to_plot} ROIs in separate subplots")