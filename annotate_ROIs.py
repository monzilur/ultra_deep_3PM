from m1dls import event_aligned_plot_functions as pf
from m1dls import image_processing as ip
from m1dls import prettyplot as prplt
from roifile import ImagejRoi as Roi
import tifffile
import matplotlib.pyplot as plt
import os
import numpy as np
import zipfile
from roifile import ImagejRoi

prplt.set_fontsize(16)

# Load the mean image
data_folder = "/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/mouse2_bleed/session_02/photon_counts/"
# roi_to_plot = list(np.arange(0, 38))
# Load ROI data
roi_folder = os.path.join(data_folder, "RoiSet")
mean_image_path = os.path.join(data_folder, "mean_image.tif")

# Read image
mean_image = tifffile.imread(mean_image_path)
rois = {}

fig = plt.figure(figsize=(5, 5))
from matplotlib.colors import LinearSegmentedColormap

green_cmap = LinearSegmentedColormap.from_list(
    "black_to_green",
    [(0, 0, 0), (0, 1, 0)]  # black → green
)

roi_zip_path = os.path.join(data_folder, "RoiSet.zip")

rois = []

with zipfile.ZipFile(roi_zip_path, 'r') as z:
    for ff, name in enumerate(z.namelist()):  # preserves Fiji order
        if name.endswith('.roi'):
            with z.open(name) as roi_file:
                roi_bytes = roi_file.read()
                roi = ImagejRoi.frombytes(roi_bytes)
                rois.append(roi.name + '.roi')

        roi_id = ff + 1
        # roi = Roi.fromfile(path)
        # Get ROI polygon coordinates
        coords = roi.coordinates()

        # Scale coordinates if image was resized
        scale_x = mean_image.shape[1] / 120
        scale_y = mean_image.shape[0] / 120

        x = coords[:, 0] * scale_x
        y = coords[:, 1] * scale_y

        # Compute centroid
        cx = x.mean()
        cy = y.mean()

        # Overlay ROI ID
        plt.text(
            cx,
            cy,
            str(roi_id),
            color='red',
            fontsize=18,
            ha='center',
            va='center'
        )
ax = plt.gca()
vmin = np.percentile(mean_image, 5)
vmax = np.percentile(mean_image, 99.5)
mean_image = np.clip((mean_image - vmin) / (vmax - vmin), 0, 1)
padding_bottom = 10
padding_right = 240
thickness = 4
mean_image = ip.scalebar(mean_image, ax=ax, pixels_per_um=3, scale_um=10, thickness=thickness, fontsize=24,
                         padding_bottom=padding_bottom, padding_right=padding_right)
# Convert to RGB using the green colormap
rgb = green_cmap(mean_image)[..., :3]
# plt.imshow(mean_image, cmap=green_cmap)
h, w = mean_image.shape

# Define corner region where the scalebar is located
y1 = h - padding_bottom - thickness
y2 = h - padding_bottom + 10

x1 = w - padding_right - 30  # approximate scalebar length region
x2 = w - padding_right

corner = mean_image[y1:y2, x1:x2]

# Mask only inside this corner
mask = corner == corner.max()

# Set to white
rgb[y1:y2, x1:x2][mask] = [1, 1, 1]

plt.imshow(rgb)
plt.axis('off')
plt.tight_layout()
pf.save_figure(fig, data_folder + 'annotated_mean_image', png='on')
plt.show()
