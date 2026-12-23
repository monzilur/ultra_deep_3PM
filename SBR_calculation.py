import os
import zipfile
import numpy as np
import tifffile as tiff
import matplotlib.pyplot as plt
from roifile import ImagejRoi
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt
from m1dls import image_processing as ip


# ---- LOAD DATA ----
data_folder = "/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/mouse/Stack/"
pixel_per_um = 1
ROI_folder = "ROI/"
step_size = 50
# data_folder = '/path/to/data/folder/LFoV/20251023 BloodVessel/1/'
# data_folder = '/path/to/data/folder/LFoV/20251106 GCaMP Mouse/Stack1/'

stack_path = os.path.join(data_folder, ROI_folder + "substack.tif")
selected_depths = np.load(os.path.join(data_folder, ROI_folder + "selected_depths.npy"))

stack = tiff.imread(stack_path)
stack[stack < 0] = 0

fig, _, _ = ip.create_montage_with_multiple_rois_in_each_plane(
    os.path.join(data_folder, ROI_folder + "substack_normalized.tif"), os.path.join(data_folder, ROI_folder, "RoiSet.zip"),
    lower_percentile=0.01, upper_percentile=99.5, colors=ip.red_colors,
    pixels_per_um=pixel_per_um, scale_um=50, fontsize=7, selected_depths=selected_depths)
plt.show()
pf.save_figure(fig, data_folder + ROI_folder + 'montage', png="on")

import sys
sys.exit()

photon_conv_factor = 10000
num_slices = stack.shape[0]


# ---- LOAD ROIs FROM FIJI ROI ZIP ----
roi_zip_path = os.path.join(data_folder, ROI_folder + "RoiSet.zip")

rois = {}

with zipfile.ZipFile(roi_zip_path, 'r') as z:

    # Preserve the order of ROIs in the Fiji ROI ZIP
    for slice_idx, name in enumerate(z.namelist()):

        if name.endswith('.roi'):

            with z.open(name) as roi_file:
                roi_bytes = roi_file.read()

            roi = ImagejRoi.frombytes(roi_bytes)

            rois[slice_idx] = roi

# ---- MONTAGE ----
cols = 7
rows = int(np.ceil(num_slices / cols))

fig, axes = plt.subplots(rows, cols, figsize=(12, 8))

SBR = []
depths = []

for i in range(len(rois)):

    roi =  rois[i]

    pts = roi.coordinates()

    y, x = pts[:, 1], pts[:, 0]

    name = roi.name.split("-")[0]

    slice_idx = int(name)-1
    ax = axes.flat[slice_idx]
    img = stack[slice_idx]

    depths.append(selected_depths[slice_idx])

    profiles, _ = ip.extract_line_profile_width(
        img,
        (x[0], y[0]),
        (x[-1], y[-1]),
        linewidth=3
    )

    print(profiles.shape)

    # if depths[-1] < 1500:
    #     photon_conv_factor = 2000
    # else:
    #     photon_conv_factor = 10000

    mean_profile = np.mean(profiles, 0) / photon_conv_factor

    xx = np.arange(len(mean_profile)) - int(len(mean_profile) / 2)
    xx = xx/pixel_per_um

    ax.plot(xx, mean_profile, '-k')

    signal_3P =  mean_profile[10:-10].max()#np.mean(np.sort(mean_profile[5:-5])[-3:])

    background = np.mean(
        np.concatenate([
            mean_profile[:5],
            mean_profile[-5:]
        ])
    )

    if background < 0:
        background = 0

    SBR.append(
        (signal_3P - background) / background
    )

    print(
        i,
        ' ',
        name,
        ' SBR: ',
        SBR[-1]
    )

    # Add scale bar / formatting
    prplt.no_box(ax)

    ax.set_title(
        f'{depths[-1]} µm',
        fontsize=10,
        y=0.8,
        x=0.8,
        fontweight='bold',
        color='white',
        pad=8,
        bbox=dict(
            boxstyle="round,pad=0.3",
            facecolor="black",
            alpha=0.7
        )
    )

    # if i <= 13:
    #     ax.set_ylim(0, 2)
    # else:
    #     ax.set_ylim(0, 1)

    # Show xticks and labels only on the last row
    row_idx = i // cols
    col_idx = i % cols


axes[-1, 0].set_xlabel('Length (µm)')
axes[-1, 0].set_ylabel('Intensity\n(photons/pulse)')

for ax in axes.flat[stack.shape[0]:]:
    ax.remove()

plt.tight_layout()

pf.save_figure(
    fig,
    data_folder + ROI_folder + 'SBR_profile',
    png='on'
)


# ---- SBR VS DEPTH ----
fig, ax = plt.subplots(1, 1, figsize=(4, 2.7))

plt.semilogy(depths, SBR, '.k')

prplt.no_box()

plt.xlabel('Depth (µm)')
plt.ylabel('SBR')

ax.minorticks_on()

plt.tight_layout()

pf.save_figure(
    fig,
    data_folder + ROI_folder + 'SBR_vs_depth',
    png='on'
)


# ---- AVERAGE SBR AT EACH DEPTH ----
depths = np.asarray(depths)
SBR = np.asarray(SBR)

unique_depths = np.unique(depths)

mean_SBR = []
sem_SBR = []

for depth in unique_depths:
    values = SBR[depths == depth]

    mean_SBR.append(np.mean(values))

    if len(values) > 1:
        sem_SBR.append(np.std(values, ddof=1) / np.sqrt(len(values)))
    else:
        sem_SBR.append(0)

mean_SBR = np.asarray(mean_SBR)
sem_SBR = np.asarray(sem_SBR)


# ---- SBR VS DEPTH WITH FIT ----
fig, ax = plt.subplots(1, 1, figsize=(4, 2.7))

# Mean ± SEM
ax.errorbar(
    unique_depths,
    mean_SBR,
    yerr=sem_SBR,
    fmt='.k',
    capsize=3,
    markersize=6
)

# Horizontal line at SBR = 1
ax.axhline(1, linestyle='--', color='k')

ax.set_xlabel('Depth (µm)')
ax.set_ylabel('SBR')

ax.set_yscale('log')
ax.minorticks_on()

plt.tight_layout()


pf.save_figure(
    fig,
    data_folder + ROI_folder + 'SBR_vs_depth_with_fit',
    png='on'
)