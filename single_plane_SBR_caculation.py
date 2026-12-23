import os
import numpy as np
import tifffile as tiff
import matplotlib.pyplot as plt
from m1dls import event_aligned_plot_functions as pf
from m1dls import image_processing as ip
import matplotlib.gridspec as gridspec
from m1dls import prettyplot as prplt
from roifile import ImagejRoi as Roi


def read_neuron_csv(csv_path):
    data = np.genfromtxt(
        csv_path,
        delimiter=',',
        skip_header=1
    )

    distance = data[:, 0]
    gray_value = data[:, 1]

    return distance, gray_value


def draw_roi(roi, ax, x_offset=0, y_offset=0):
    pts = roi.coordinates()
    if pts is not None and len(pts) > 0:
        # Extract x, y coordinates and apply offset
        x_coords = pts[:, 0] + x_offset
        y_coords = pts[:, 1] + y_offset
        # Close the polygon if it's not already closed
        if not np.array_equal(pts[0], pts[-1]):
            x_coords = np.append(x_coords, x_coords[0])
            y_coords = np.append(y_coords, y_coords[0])
        ax.plot(x_coords, y_coords, color='yellow', lw=2, alpha=0.8)


# ---- LOAD DATA ----
data_folder = '/path/to/data/folder/LFoV_longterm/20260715 LongTermMouseImaging Lightconversion/Mouse1/'
# stack_path = os.path.join(data_folder, "ROI/substack.tif")
# stack = tiff.imread(stack_path)
# img = tiff.imread(os.path.join(data_folder, "ROI/Substack (21).tif"))
photon_conv_factor = 10000

# ---- FIGURE LAYOUT ----
fig = plt.figure(figsize=(5, 4))

gs = gridspec.GridSpec(
    2, 2,
    width_ratios=[2, 2],
    hspace=0.2,
    wspace=0.5
)

ax_n1 = fig.add_subplot(gs[0, 0])
ax_n2 = fig.add_subplot(gs[1, 0])
ax_prof1 = fig.add_subplot(gs[0, 1])
ax_prof2 = fig.add_subplot(gs[1, 1])

# ---- MIDDLE: IMAGE + ROI OVERLAY ----
neuron1 = tiff.imread(os.path.join(data_folder, "ROI/neuron1.tif"))
neuron2 = tiff.imread(os.path.join(data_folder, "ROI/neuron2.tif"))
neuron1_profile = read_neuron_csv(os.path.join(data_folder, "ROI/neuron1.csv"))
neuron2_profile = read_neuron_csv(os.path.join(data_folder, "ROI/neuron2.csv"))
background = read_neuron_csv(os.path.join(data_folder, "ROI/background.csv"))[1].mean()
neuropil1 = np.concatenate([neuron1_profile[1][:3], neuron1_profile[1][-3:]]).mean()
neuropil2 = np.concatenate([neuron2_profile[1][:3], neuron2_profile[1][-3:]]).mean()

neuron1 = ip.scalebar(neuron1, ax=ax_n1, scale_um=10, pixels_per_um=1, padding_right=50, padding_bottom=5,
                      fontsize=12, thickness=2)
ax_n1.imshow(ip.pixel_saturation(neuron1), cmap="gray")
roi = Roi.fromfile(data_folder + "ROI/1.roi")
draw_roi(roi, ax_n1)
ax_n1.set_axis_off()

ax_n2.imshow(ip.pixel_saturation(neuron2), cmap="gray")
roi = Roi.fromfile(data_folder + "ROI/2.roi")
draw_roi(roi, ax_n2)
ax_n2.set_axis_off()

color_set = ['tab:blue', 'tab:orange']

# ---- RIGHT: LINE PROFILES ----
xx = neuron1_profile[0]
xx -= xx[len(xx) // 2]
ax_prof1.plot(xx,neuron1_profile[1]/photon_conv_factor, "-y")
ax_prof1.plot(xx, np.ones(neuron1_profile[1].shape)*neuropil1/photon_conv_factor, '--k', label="Neuropil")
ax_prof1.plot(xx, np.ones(neuron1_profile[1].shape)*background/photon_conv_factor, '--', color='magenta', label="Background")
ax_prof1.set_ylabel("Intensity\n(photons/\npulse)")
ax_prof1.set_ylim(bottom=0)

xx = neuron2_profile[0]
xx -= xx[len(xx) // 2]
ax_prof2.plot(xx, neuron2_profile[1]/photon_conv_factor, "-y")
ax_prof2.plot(xx, np.ones(neuron2_profile[1].shape)*neuropil2/photon_conv_factor, '--k')
ax_prof2.plot(xx, np.ones(neuron2_profile[1].shape)*background/photon_conv_factor, '--', color='magenta')
ax_prof2.set_xlabel("Length (µm)")
ax_prof2.set_ylabel("Intensity\n(photons/\npulse)")
ax_prof2.set_ylim(bottom=0)

prplt.no_box(ax_prof1)
prplt.no_box(ax_prof2)
ax_prof1.minorticks_on()
ax_prof2.minorticks_on()

# ---- SAVE ----
plt.tight_layout()
pf.save_figure(fig, data_folder + "ROI/roi_profiles", png="on")
plt.show()
