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
data_folder = '/path/to/data/folder/Fig2/CA1/1MHz/'
roi_to_plot = list(np.arange(29, 35))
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

roi_id = 1
# roi_files = sorted([f for f in os.listdir(roi_folder) if f.endswith(".roi")])
roi_zip_path = os.path.join(data_folder, "RoiSet.zip")

rois = []

with zipfile.ZipFile(roi_zip_path, 'r') as z:
    for name in z.namelist():   # preserves Fiji order
        if name.endswith('.roi'):
            with z.open(name) as roi_file:
                roi_bytes = roi_file.read()
                roi = ImagejRoi.frombytes(roi_bytes)
                rois.append(roi.name + '.roi')

print(f"Loaded {len(rois)} ROIs in Fiji order.")
roi_files = rois

roi_to_plot = np.arange(1,len(roi_files)) #[1, 2, 4, 6, 7, 8, 9]#

for ff, fname in enumerate(roi_to_plot):
    fname = roi_files[fname]
    path = os.path.join(roi_folder, fname)
    roi_id = ff + 1
    roi = Roi.fromfile(path)
    # Get ROI polygon coordinates
    coords = roi.coordinates()

    # Scale coordinates if image was resized
    scale_x = mean_image.shape[1]/120
    scale_y = mean_image.shape[0]/120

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
vmin = np.percentile(mean_image, 0)
vmax = np.percentile(mean_image, 99.5)
mean_image = np.clip((mean_image - vmin) / (vmax - vmin), 0, 1)
mean_image = ip.scalebar(mean_image, ax=ax, pixels_per_um=1, scale_um=10, thickness=4, fontsize=24,
                         padding_bottom=100, padding_right=50)
plt.imshow(mean_image, cmap=green_cmap)
plt.axis('off')
plt.tight_layout()
pf.save_figure(fig, data_folder + 'annotated_mean_image_old', png='on')
plt.show()
