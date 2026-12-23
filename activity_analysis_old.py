import os
import tifffile, glob
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.gridspec as gridspec

# Load the mean image
data_folder = '/path/to/data/folder/LFoV/20251211 GCaMP8s mouse/Mouse1/Activity/session_02/registered_raw/'
mean_image = tifffile.imread(glob.glob(data_folder + '*.tif')[0])
# arr = mean_image
# mean_image = arr.reshape(-1, *arr.shape[2:])
fps = 6.18
background_val = -2650
photon_conv_factor = 9628.8
time = np.arange(0, mean_image.shape[0]) * (1 / fps)
mean_image = mean_image + background_val
mean_image_array = mean_image.mean(0).squeeze()
num_of_roi = 10
traces_per_subplot = 999999   # infinite → all in one subplot
y_scale_factor = 0.8

# Load ROI data
roi_data = pd.read_csv(data_folder + 'Results.csv')
# -------------------------
# Create 20% / 80% layout
# -------------------------
fig = plt.figure(figsize=(16, 4))

gs = gridspec.GridSpec(
    1, 2,
    width_ratios=[0.2, 0.8],   # 20% top, 80% bottom
    wspace=0.2                 # small spacing
)

ax_img = fig.add_subplot(gs[0])
ax_traces = fig.add_subplot(gs[1])

# -------------------------
# Top subplot: Mean Image
# -------------------------
ax_img.imshow(mean_image_array, cmap='gray')
ax_img.axis('off')

# -------------------------
# Bottom subplot: Time Courses
# -------------------------
# Find ROI columns
mean_columns = [col for col in roi_data.columns if col.startswith('Mean') and col[4:].isdigit()]
area_columns = [col for col in roi_data.columns if col.startswith('Area') and col[4:].isdigit()]

n_to_plot = min(num_of_roi, len(mean_columns))

ax = ax_traces                # rename for simplicity

for i in range(n_to_plot):

    mean_col= mean_columns[i]
    area_col = area_columns[i]
    jj = i                     # each ROI stacks upward
    offset = jj * y_scale_factor          # vertical separation

    signal = (roi_data[mean_col] - background_val) / photon_conv_factor + offset
    signal = signal * roi_data[area_col] * fps

    ax.plot(time, signal, linewidth=1.2, color='black')

# -------------------------
# Format bottom axis
# -------------------------
ax.set_xlim([1400, 2400])
ax.set_xlabel("Time (s)")

# ---- Custom Y ticks & labels ----
ax.set_yticks([0, 0.25, 0.5])
ax.set_yticklabels(["0", "0.25", "0.5"])
ax.tick_params(axis="y", left=True, labelleft=True)

# ---- Remove real left spine ----
ax.spines['left'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['top'].set_visible(False)

# ---- Draw partial spine 0 → 0.5 ----
x_spine = ax.get_xlim()[0]

ax.plot(
    [x_spine, x_spine],
    [0, 500],
    color='black',
    linewidth=1.2,
    clip_on=False
)

# ax.set_ylabel("Intensity\n(photons)")
ax.set_ylabel("Neurons")
# Extra label next to tick labels
ax.text(
    x_spine - 0.07 * (ax.get_xlim()[1] - ax.get_xlim()[0]),   # slightly left of spine
    0.25,                                                      # middle of tick range
    "Intensity\n(photons/px)",
    va='center',
    ha='right',
    fontsize=12,
    rotation=90
)
plt.tight_layout()

# Save + show
pf.save_figure(fig, data_folder + 'ROIs_04', png='on')
plt.show()

print(f"Plotted {n_to_plot} ROIs in the single bottom subplot")
plt.show()