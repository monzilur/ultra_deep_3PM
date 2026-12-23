import os
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt
from scipy.signal import fftconvolve
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.gridspec as gridspec
from deltaF_Fnot_analysis import get_deltaF_Fnot, bleach_correct

prplt.set_fontsize(16)

# Load the mean image
data_folder = '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/mouse2_bleed/session_02/photon_counts/'
fps = 6.18
suffix = '4.0'
ind = np.arange(int(0 * fps), int(550 * fps))
avg_window = int(fps*3)

# Load ROI data
roi_data = pd.read_csv(data_folder + 'Results.csv')
mean_columns = [col for col in roi_data.columns if col.startswith('Mean') and col[4:].isdigit()]
area_columns = [col for col in roi_data.columns if col.startswith('Area') and col[4:].isdigit()]

roi_to_plot =  [1, 8, 13]#np.arange(0,len(mean_columns))#[14, 31, 38]#

photon_conv_factor = 10000
background_val = -2650
traces_per_subplot = 999999   # infinite → all in one subplot
y_scale_factor = 0.8
n_to_plot = len(roi_to_plot)

# -------------------------
# Create 20% / 80% layout
# -------------------------
fig = plt.figure(figsize=(4, 5))

gs = gridspec.GridSpec(
    n_to_plot, 1,              # n rows, 1 column
    height_ratios=[1] * n_to_plot,
    hspace=0.2,
)
fig.subplots_adjust(left=0.35, right=0.98)
# -------------------------
# Bottom subplots: each ROI trace
# -------------------------
time = np.arange(0, roi_data[mean_columns[0]].shape[0]) * (1 / fps)
kernel = np.ones(avg_window) / avg_window
all_F0 = []
for i in range(n_to_plot):
    ax = fig.add_subplot(gs[i])  # subplot for this ROI

    mean_col = mean_columns[roi_to_plot[i]]
    area_col = area_columns[roi_to_plot[i]]

    signal = (roi_data[mean_col] - background_val) / photon_conv_factor
    signal = signal * roi_data[area_col] * fps

    ax.plot(time[ind] - time[ind][0], signal[ind], linewidth=0.5, color='black')
    ylim = ax.get_ylim()
    ylim = [ylim[0], ylim[-1] + 200]
    ax.set(ylim=[0, ylim[-1]])
    ax.set_yticks(np.arange(0, ylim[-1], int(ylim[-1]/5)))

    _, _, F0, rms = get_deltaF_Fnot(fps, signal)
    all_F0.append(F0)
    print(roi_to_plot[i], F0)

    # Y-axis formatting : {int(rms)}: {int(np.sqrt(F0))}
    ax.set_ylabel(f"{roi_to_plot[i]+1}\nPhotons\nper sec")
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
pf.save_figure(fig, data_folder + 'photon_counts_' + suffix, png='on')
plt.show()
#
all_F0 = np.array(all_F0)

print(np.where(all_F0 < 150)[0] + 1)
bins = np.arange(100, all_F0.max()+25, 25)

fig = plt.figure(figsize=(5, 5))
counts, edges = np.histogram(all_F0, bins=bins)
# centers = (edges[:-1] + edges[1:]) / 2
# width = edges[1] - edges[0]
# plt.bar(centers, counts, width=width, edgecolor='white', color='black')
plt.hist(all_F0, bins=bins, color='black')
ax = plt.gca()
xlim = ax.get_xlim()
interval = 100
start = np.ceil(xlim[0] / interval) * interval   # first tick inside range
end   = np.ceil(xlim[1] / interval) * interval  # last tick inside range

ax.set_xticks(np.arange(start, end + 1, interval))
plt.xlabel('Photons per sec')
plt.ylabel('Number of neurons')
# plt.xlim([bins[0], bins[-1]+25])

# pf.save_figure(fig, data_folder + 'photon_hist', png='on')
plt.show()
# print(edges, counts)
print(f"Plotted {n_to_plot} ROIs in separate subplots")