import numpy as np
import tifffile as tif
import glob
from m1dls import image_processing as ip
import os
import matplotlib.pyplot as plt
from m1dls import event_aligned_plot_functions as pf

data_folder = '/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/mouse/LFoV/'
filelist = sorted(glob.glob(os.path.join(data_folder, 'calibrated_stack_contrast_normalized.ome.tif')))
print(filelist)
file = filelist[0]
stack = tif.imread(file)
print(stack.shape)


import numpy as np
import matplotlib.pyplot as plt


def fov_uniformity(stack, percentile=99.5, offset=1.2,
                   figsize=(12, 8), selected_depths=None):

    fig, axes = plt.subplots(1, 2, figsize=figsize)

    for i, img in enumerate(stack):

        # Brightest 0.5% along each dimension
        x_profile = np.percentile(img, percentile, axis=0)
        y_profile = np.percentile(img, percentile, axis=1)

        # Normalize each profile independently
        if x_profile.max() > 0:
            x_profile = x_profile / x_profile.max()

        if y_profile.max() > 0:
            y_profile = y_profile / y_profile.max()

        # Vertical offset for each slice
        vertical_offset = i * offset

        # Label with imaging depth if available
        if selected_depths is not None:
            label = f'{selected_depths[i]} µm'
        else:
            label = f'Slice {i+1}'

        pixel_size_um = 2.6

        axes[0].plot(
            np.arange(len(x_profile)) * pixel_size_um,
            x_profile + vertical_offset,
            label=label
        )

        axes[1].plot(
            np.arange(len(y_profile)) * pixel_size_um,
            y_profile + vertical_offset,
            label=label
        )

    axes[0].set_title('X-axis FOV uniformity')
    axes[1].set_title('Y-axis FOV uniformity')

    for ax in axes:
        ax.set_xlabel('FOV position (µm)')
        ax.set_ylabel('Normalized intensity + offset')
        ax.legend(fontsize=9)

    plt.tight_layout()

    return fig, axes

fig, axes = fov_uniformity(
    stack[::4],
    percentile=99.8,
    offset=2
)
plt.show()