import os
import numpy as np
import tifffile as tiff
import matplotlib.pyplot as plt
from roifile import ImagejRoi as Roi
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt
from m1dls import  image_processing as ip


# def get_middle_values(mean_profile):
#     n = len(mean_profile)
#     mid = n // 2
#
#     if n % 2 == 0:
#         # Even length → pick middle two
#         return mean_profile[mid - 1: mid + 1]
#     else:
#         # Odd length → pick middle three
#         return mean_profile[mid - 1: mid + 2]
def get_middle_values(mean_profile):
    n = len(mean_profile)
    mid = n // 2

    # Get middle 10 values
    middle10 = mean_profile[mid - 5:mid + 5]

    # Return the 3 largest values
    return np.sort(middle10)[-3:]

# ---- LOAD DATA ----
data_folder = '/path/to/data/folder/LFoV/20251218 Qdot605 mouse/Stack1/'
ROI_folder = "ROI/"
pixels_per_um=1
save = True
# data_folder = '/path/to/data/folder/LFoV/20251023 BloodVessel/1/'
# data_folder = '/path/to/data/folder/LFoV/20251106 GCaMP Mouse/Stack1/'
stack_path = os.path.join(data_folder, ROI_folder + "substack.tif")
stack = tiff.imread(stack_path)
stack[stack < 0] = 0
if save:
    fig, _, _ = ip.create_montage_with_rois(
        os.path.join(data_folder, ROI_folder + "substack_normalized.tif"), lower_percentile=0.1, upper_percentile=99.8,
        pixels_per_um=pixels_per_um)
    pf.save_figure(fig, data_folder + ROI_folder + 'montage', png="on")

photon_conv_factor = 10000
num_slices = stack.shape[0]

# ---- LOAD ROIs ----
roi_folder = os.path.join(data_folder, ROI_folder + "RoiSet")
roi_files = [f for f in os.listdir(roi_folder) if f.endswith(".roi")]
roi_files = sorted(roi_files, key=lambda x: int(x.split('.')[0]))

rois = {}
for slice_idx, fname in enumerate(roi_files):
    path = os.path.join(roi_folder, fname)
    roi = Roi.fromfile(path)
    # assign slice based on numeric part
    if slice_idx not in rois:
        rois[slice_idx] = []
    rois[slice_idx].append(roi)

# ---- MONTAGE ----
cols = 7
rows = int(np.ceil(num_slices / cols))

fig, axes = plt.subplots(rows, cols, figsize=(12, 8))
SBR = []
depths = []
for i in range(rows * cols):
    ax = axes.flat[i]
    if i < num_slices:
        img = stack[i]
        # draw ROIs for this slice
        if i in rois:
            for roi in rois[i]:
                pts = roi.coordinates()
                y, x = pts[:, 1], pts[:, 0]
                name = roi.name
                depths.append(int(name))
                profiles, _ = ip.extract_line_profile_width(img, (x[0], y[0]), (x[-1], y[-1]), linewidth=3)
                print(profiles.shape)
                # if depths[-1] <1500:
                #     photon_conv_factor = 2000
                # else:
                #     photon_conv_factor = 10000
                mean_profile = profiles.mean(0)/photon_conv_factor
                xx = np.arange(len(mean_profile)) - int(len(mean_profile) / 2)
                xx = xx / pixels_per_um
                ax.plot(xx, mean_profile, '-k')

                signal_3P = get_middle_values(mean_profile)
                background = np.mean(np.concatenate([mean_profile[:5], mean_profile[-5:]]))
                if background < 0:
                    background = 0
                SBR.append((signal_3P.max() - background)/ background)
                print(i, ' ', name, ' SBR: ', SBR[-1], background)
                if int(name) >= 1700:
                    label = fr"$I_{{B}}$={background:.2f}"
                    ax.plot(xx, np.ones(mean_profile.shape) * background, '--', color='magenta')

        # add scale bar on first slice
        # Lower the title by adjusting the y coordinate
        prplt.no_box(ax)
        # ax.set_title(i * 100, y=0.8, x=0.8, fontsize=10)  # Reduced from default y=1.0
        if int(name) >= 1700:
            name = name + "µm" + "\n" + label
        else:
            name = name + "µm"

        if background >= 0.5:
            x_pos, y_pos = 0.8, 0.1  # bottom right
        else:
            x_pos, y_pos = 0.8, 0.8  # top right
        ax.set_title(
            f'{name}', fontsize=10, y=y_pos, x=x_pos, fontweight='bold', color='white', pad=8,
            bbox=dict(
                boxstyle="round,pad=0.3",
                facecolor='black',
                edgecolor='none',
                alpha=0.5
            )
        )
        if i >= 13:
            ax.set_ylim(0, 0.65)
        else:
            ax.set_ylim(bottom=0)
        #     ax.set_ylim(0, 0.65)

    # Show xticks and labels only on the last row
    row_idx = i // cols
    col_idx = i % cols

axes[-1, 0].set_xlabel('Length (µm)')
axes[-1, 0].set_ylabel('Intensity\n(photons/pulse)')
for ax in axes.flat[stack.shape[0]:]:
    ax.remove()
plt.tight_layout()
if save:
    pf.save_figure(fig, data_folder + ROI_folder + 'SBR_profile', png='on')


fig, ax = plt.subplots(1, 1, figsize=(4,2.7)) #(2.5,2.7)
plt.semilogy(depths, SBR, '.k')
# plt.plot([0, 2500], [1, 1], '--k')
prplt.no_box()
plt.xlabel('Depth (µm)')
plt.ylabel('SBR')
ax.minorticks_on()
plt.tight_layout()
if save:
    pf.save_figure(fig, data_folder + ROI_folder + 'SBR_vs_depth', png='on')

fig, ax = plt.subplots(1, 1, figsize=(4,2.7))
plt.semilogy(depths, SBR, '.k')
# plt.semilogy(x, y, '.k')

# horizontal line at SBR=1
plt.axhline(1, linestyle='--', color='k')

plt.xlabel('Depth (µm)')
plt.ylabel('SBR')
ax.minorticks_on()
plt.tight_layout()

depths = np.asarray(depths)
SBR = np.asarray(SBR)

# Fit log(SBR) between 1500 and 2000 µm
mask = (depths >= 1500) & (depths <= 2000)

slope, intercept = np.polyfit(
    depths[mask],
    np.log(SBR[mask]),
    1
)

# Fitted line
# depth_fit = np.linspace(1500, 2000, 100)
# SBR_fit = np.exp(intercept + slope * depth_fit)

# plt.semilogy(depth_fit, SBR_fit, '-r')

print(f"SBR slope = {slope:.6f} µm⁻¹")
print(f"SBR slope = {slope * 1000:.3f} mm⁻¹")
if save:
    pf.save_figure(fig, data_folder + ROI_folder + 'SBR_vs_depth_with_fit', png='on')
