import os
import tifffile
import numpy as np
import glob
import matplotlib.pyplot as plt
from pathlib import Path
from m1dls import event_aligned_plot_functions as pf
from m1dls  import image_processing as ip
from saturation_pulse_energy import get_laser_power_setting


def tiff_grid_rgb_combined(hist=False, frames_to_plot=None):
    from matplotlib.colors import Normalize

    # Load the RGB TIFF file
    tiff_path1 = data_folder + 'merged_channel1.tif'
    tiff_path2 = data_folder + 'merged_channel2.tif'
    stack_depths = np.load(data_folder + 'stack_depths.npy')

    # Read the RGB stack
    stack = tifffile.imread(tiff_path1)
    stack2 = tifffile.imread(tiff_path2)

    print(f"RGB stack shape: {stack.shape}")

    # Select frames: 0,5,...,105 and 106-109
    n_frames = stack.shape[0]
    if frames_to_plot is None:
        frames_to_plot = list(range(3, n_frames))#list(range(0, n_frames - 5, step)) + list(range(n_frames - 5, n_frames))
    n_frames = len(frames_to_plot)

    print(f"Number of frames to plot: {n_frames}")

    # Set up grid
    n_cols = 6  # Adjust as needed
    n_rows = int(np.ceil(n_frames / n_cols))

    # Plot
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(8.27, 11.69))
    axes = axes.ravel()

    for i, frame_num in enumerate(frames_to_plot):

        if frame_num < stack.shape[0]:
            if not hist:

                # Create a copy and normalize each channel separately for better visualization
                display_frame = merge_channels_like_display(stack[frame_num].squeeze(),
                                                            stack2[frame_num].squeeze())

                # Clip values to [0, 1] range
                display_frame = np.clip(display_frame, 0, 1)
                # print(display_frame.shape)
                if i == 0:
                    for cc in range(3):
                        display_frame[:, :, cc] = ip.scalebar(display_frame[:, :, cc], axes[i], scale_um=50, pixels_per_um=1)
                # Display the combined RGB image
                axes[i].imshow(display_frame)

            else:
                # For histogram mode, show both channels
                plt.sca(axes[i])
                red_data = stack[frame_num, ..., 0].flatten()
                green_data = stack[frame_num, ..., 1].flatten()

                plt.hist(red_data, alpha=0.7, color='red', label='Red', bins=50)
                plt.hist(green_data, alpha=0.7, color='green', label='Green', bins=50)
                plt.legend()

            axes[i].set_title(f'{stack_depths[frame_num]} $\mu m$', fontfamily='Arial', fontsize=11)
        axes[i].axis('off')

    # Hide unused subplots
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')
        axes[j].set_visible(False)

    plt.tight_layout()
    if hist:
        filename = 'hist_grid_combined'
    else:
        filename = 'str_grid_combined'

    pf.save_figure(fig, data_folder + filename, png="on")
    plt.show()


def merge_channels_like_display(red, green):
    """
    Merge channels as if they were individually displayed with percentile normalization
    """
    # Apply the same normalization you use for display
    vmin_red = np.percentile(red, 0)
    vmax_red = np.percentile(red, 99.9)
    vmin_green = np.percentile(green, 20)
    vmax_green = np.percentile(green, 98)

    # Normalize each channel exactly like your display
    red_norm = (red - vmin_red) / (vmax_red - vmin_red)
    green_norm = (green - vmin_green) / (vmax_green - vmin_green)

    # Clip to [0,1] range
    red_norm = np.clip(red_norm, 0, 1)
    green_norm = np.clip(green_norm, 0, 1)

    # Create RGB image
    merged = np.zeros((*red.shape, 3))
    merged[..., 0] = red_norm  # Red channel
    merged[..., 1] = green_norm  # Green channel

    return merged


# You can also create a version that shows individual channels side by side for comparison
def tiff_grid_rgb_side_by_side():
    from matplotlib.colors import Normalize

    # Load the RGB TIFF file
    ch1_tiff_path = data_folder + 'merged_channel1.tif'
    ch2_tiff_path = data_folder + 'merged_channel2.tif'
    stack_depths = np.load(data_folder + 'stack_depths.npy')

    # Read the RGB stack
    stack1 = tifffile.imread(ch1_tiff_path)
    stack2 = tifffile.imread(ch2_tiff_path)
    stack1 -= -2700
    stack2 -= -2700

    print(f"Stack shape. ch1: {stack1.shape}, ch2: {stack2.shape}")

    # Select frames
    depths_to_plot = [300, 500, 800, 1000, 1400, 1600, 1800, 1900]#np.arange(1200, 2200, 200) #[50, 300, 500, 800, 1000]
    frames_to_plot = np.array([
        np.argmin(np.abs(stack_depths - d))
        for d in depths_to_plot
    ])

    n_cols = len(frames_to_plot)  # Still use 6 as base since we have pairs

    # Create colormaps
    from matplotlib.colors import LinearSegmentedColormap
    red_cmap = LinearSegmentedColormap.from_list('red_cmap', [(0, 0, 0), (1, 0, 0)])
    green_cmap = LinearSegmentedColormap.from_list('green_cmap', [(0, 0, 0), (0, 1, 0)])


    # Plot
    fig, axes = plt.subplots(
        3, n_cols,
        figsize=(10, 4.05),
        gridspec_kw={'wspace': 0, 'hspace': 0}
    )

    for i, frame_num in enumerate(frames_to_plot):
        if frame_num < stack1.shape[0]:
            ch1_frame = stack1[frame_num]
            ch2_frame = stack2[frame_num]
            vmin_red = np.percentile(ch1_frame, 0.01)
            vmax_red = np.percentile(ch1_frame, 99.5)
            vmin_green = np.percentile(ch2_frame, 0.01)
            vmax_green = np.percentile(ch2_frame, 99.5)

            # Plot red channel
            axes[2, i].imshow(ch1_frame, cmap=red_cmap, vmin=vmin_red, vmax=vmax_red,
                # norm=Normalize(vmin=vmin_red, vmax=vmax_red),
            )

            # Plot green channel
            axes[1, i].imshow(ch2_frame, cmap=green_cmap, vmin=vmin_green, vmax=vmax_green,
            )

            merged = merge_channels_like_display(ch1_frame, ch2_frame)
            merged = np.clip(merged, 0, 1)
            if i == 0:
                for cc in range(2):
                    merged[..., cc] = ip.scalebar(merged[..., cc], axes[0, i], pixels_per_um=1, scale_um=50,
                                                  padding_right=80, fontsize=10)
                merged[..., 2] = np.minimum(merged[..., 0], merged[..., 1])  # blue only where they overlap

            merged = np.clip(merged, 0, 1)
            axes[0, i].imshow(merged)
            axes[0, i].set_title(f'{stack_depths[frame_num]} µm',
                                      fontfamily='Arial', fontsize=10, color='black', fontweight='bold')

            axes[1, i].axis('off')
            axes[2, i].axis('off')
            ax = axes[0, i]
            # Hide ticks
            ax.set_xticks([])
            ax.set_yticks([])
            # Hide spines
            for spine in ax.spines.values():
                spine.set_visible(False)

    plt.tight_layout()

    filename = 'str_grid_side_by_side'
    pf.save_figure(fig, data_folder + filename, png="on")
    plt.show()


if __name__ == '__main__':

    session = 4

    # ================    Session 1    ==================

    if session == 11:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260925 LongTermGCaMP8&6 Lightconversion/GCaMP6s/'
        step_size = [20, 20, 50]
        motor_setting = [(0.5, 10, 'ND'), (0.5, 20, '100'), (30, 65, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV_longterm/20260925 LongTermGCaMP8&6 Lightconversion/20260925Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500)]

    if session == 12:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260925 LongTermGCaMP8&6 Lightconversion/GCaMP8s/'
        step_size = [10, 10, 10, 10]
        motor_setting = [(0.7, 0.7, 'ND'), (0.7, 10, 'ND'), (0.5, 21, '100'), (21, 60, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV_longterm/20260925 LongTermGCaMP8&6 Lightconversion/20260925Power.xlsx')
        print(power_setting)
        last_depth = -100
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500)]

    if session == 13:
        data_folder = '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/Mouse1R/Stack_FoV1/'
        step_size = [10, 10, 10, 10]
        motor_setting = [(0.5, 12, 'ND'), (0.5, 2, '100'), (2, 10, '100'), (10, 22, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/20261005Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500)]

    if session == 14:
        data_folder = '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/mouse2_bleed/Stack_fixed/'
        step_size =  [10, 10, 10, 10, 10]
        motor_setting = [(0.5, 10, 'ND'), (0.4, 1.5, '100'), (1.5, 22, '100'), (22, 22, '100'),  (50, 60, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/20261005Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500)]

    if session == 15:
        data_folder = '/path/to/data/folder/LFoV_longterm/20261016 LongTermGCaMP8 LightConversion/stack/'
        step_size =  [10, 10, 10, 10, 10]
        motor_setting = [(0.5, 10, 'ND'), (0.4, 1.5, '100'), (1.5, 22, '100'), (20, 22, '100'),  (50, 60, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/20261005Power.xlsx')
        print(power_setting)
        last_depth = 1290
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500)]

    if session == 1:
        data_folder = '/path/to/data/folder/LFoV/20251030 GCaMP6S/Stack1/'
        step_size = [5, 5, 450]
        power_setting = [(0.2, 4), (4, 14), (14, 100)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1000),
            (1000, 1360),
            (1360, 1690)
        ]


    if session == 2:
        data_folder = '/path/to/data/folder/LFoV/20251030 GCaMP6S/Stack2/'
        step_size = [10, 10, 50]
        # power_setting = [(0.4, 5), (5, 12), (12, 100)]
        power_setting = [(1.17, 23.22), (23.22, 54), (54, 500)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1070),
            (1070, 1180),
            (1200, 1690)
        ]

    if session == 3:
        data_folder = '/path/to/data/folder/LFoV/20251106 GCaMP Mouse/Stack1/'
        step_size = [5, 5, 5, 50]
        power_setting = [(0.3, 3), (3, 20), (25, 100), (100, 100)]
        reprate = [500, 500, 100, 100]

        power_setting = get_laser_power_setting(power_setting, reprate)
        for ii in range(2):
            power_setting[ii] = tuple(np.array(power_setting[ii]))
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1500),
            (1500, 2100)
        ]

    if session == 4:
        day_folder = "/path/to/data/folder/LFoV/20251106 GCaMP Mouse/"
        data_folder = day_folder + "Stack2/"
        step_size = [50, 50, 50]
        power_setting = [(0.3, 24), (45, 100), (100, 100)]
        reprate = [500, 100, 100]
        # power_setting = get_laser_power_setting(power_setting, reprate)
        motor_setting = [(0.3, 24, '25'), (45, 100, '100'), (100, 100, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               day_folder + '20251106 Power.xlsx')
        print(power_setting)
        last_depth = -150
        # Define the ranges for line fitting
        ranges = [
            (200, 1400),
            # (1350, 1800)
        ]

    if session == 5:
        data_folder = '/path/to/data/folder/LFoV/20251120 GCaMP8s Mouse/Stack1/'
        step_size = [5, 5, 5, 5, 50]
        power_setting = [(0.2, 1.5), (1.5, 7), (7, 60), (60, 100), (100, 100)]
        reprate = [500, 500, 100, 100, 100]

        last_depth = -5
        # Define the ranges for line fitting
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    if session == 6:
        data_folder = '/path/to/data/folder/LFoV/20251120 GCaMP8s Mouse/Stack2/'
        step_size = [0.5]
        power_setting = [(100, 100)]
        reprate = [100]

        last_depth = 1600
        # Define the ranges for line fitting
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    if session == 7:
        data_folder = '/path/to/data/folder/LFoV/20251120 GCaMP8s Mouse/Stack3/'
        step_size = [50]
        power_setting = [(0.2, 100)]
        reprate = [100]

        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    if session == 8:
        data_folder = '/path/to/data/folder/LFoV/20251211 GCaMP8s mouse/Mouse1/Stack1/'
        step_size = [5, 5, 5, 5, 10]
        power_setting = [(0, 1.5), (1.5, 7), (7, 40), (40, 100), (100,100)]
        reprate = [100, 100, 100, 500, 500]
        power_setting = get_laser_power_setting(power_setting, reprate)
        last_depth = -15
        # Define the ranges for line fitting40
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    if session == 9:
        data_folder = '/path/to/data/folder/LFoV/20260205 GCaMP8s mPFC/Stack/'
        step_size = [50, 50, 50]
        power_setting = [(0.3, 22), (20, 100), (100, 100)]
        reprate = [100, 100, 500]
        power_setting = get_laser_power_setting(power_setting, reprate)
        last_depth = -15
        # Define the ranges for line fitting
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    if session == 10:
        data_folder = '/path/to/data/folder/LFoV/20260205 GCaMP8s mPFC/Activity/StackREF/'
        step_size = [50, 50, 50, 50, 50]
        power_setting = [(0.3, 20), (20, 75), (75, 100), (100, 100), (100, 100)]
        reprate = [500, 100, 100, 100, 100]
        power_setting = get_laser_power_setting(power_setting, reprate)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (200, 750),
            (750, 900),
            (900, 1800)
        ]

    ip.merge_stack(data_folder, step_size, power_setting, last_depth=last_depth)
    print(np.asarray(power_setting) * 1e-9 * 1e5 * 1e3)
    step, n_frames = (5, 215)
    frames_to_plot = list(range(0, n_frames, step))
    frames_to_plot = ip.depth_to_frame(data_folder, depth_list=[340, 630, 910, 1510, 1760, 1920])
    frames_to_plot = sorted(frames_to_plot)
    # frames_to_plot = ip.depth_to_frame(data_folder,
    # [-15, 130, 230, 400, 520, 670,
    #     740, 995, 1010, 1025, 1045, 1320, 1520,
    #  1575, 1640, 1740, 1790, 1840, 1920, 1975])

    background_filename = 'Background_00001.tif'
    # background_value = ip.background_mean(Path(data_folder).resolve().parent / background_filename)
    background_value = 0#-2779.5
    # ip.tiff_grid(data_folder=data_folder, THG=True, colors=ip.gray_colors,
    #              lower_percentile=0.1, upper_percentile=99.5, frames_to_plot=frames_to_plot,
    #              filename_suffix='', n_cols=6, background_value=background_value, pixels_per_um=1)

    # ip.single_column_tiff_grid(data_folder=data_folder, THG=False, colors=ip.green_colors,
    #              lower_percentile=0.01, upper_percentile=99.8, frames_to_plot=frames_to_plot,
    #              filename_suffix='', background_value=background_value,
    #              pixels_per_um=2,filter_on=True, n_cols=2, gap=0.01, scalebar_color='white', figsize=(3, 4.5))
    # montage_size = 30
    # for nn, start in enumerate(range(0, n_frames, montage_size)):
    #     end = min(start + montage_size, n_frames)  # handle last chunk
    #     frames_to_plot = range(start, end)
    #     ip.tiff_grid(data_folder=data_folder, THG=False, colors=ip.green_colors,
    #                  lower_percentile=35, upper_percentile=99, frames_to_plot=frames_to_plot,
    #                  filename_suffix='_deep' + str(nn), n_cols=5, background_value=background_value)

    # ip.tiff_grid(data_folder=data_folder, THG=True, colors=[(0, 0, 0), (1, 1, 1)], frames_to_plot=[3, 25, 30, 35, 50, 82, 112, 123, 149, 155, 170, 191, 199, 203, 212, 220, 240, 280, 319, 320, 322, 324, 328, 329, 332, 335, 337, 340, 347, 348] + list(range(350, 374, 2)))
    # tiff_grid_rgb_combined(hist=False, frames_to_plot=list(range(10,46)))
    # tiff_grid_rgb_side_by_side()
    ip.calc_EAL(data_folder=data_folder, ranges=ranges)
    # ip.make_calibrated_tif(data_folder, apply_contrast_normalization=False,
    #                        channel=1,
    #     background_value=background_value)
    # ip.make_calibrated_tif(data_folder, apply_contrast_normalization=True,
    #                     lower_percentile=0.01, upper_percentile=99.5, channel=1, background_value=background_value)
    # selected_depths = np.arange(50, 2250, 50)
    # # selected_depths = np.concatenate([
    # #     np.arange(0, 1800, 100),
    # #     np.arange(1800, 2050, 50)
    # # ])
    # selected_depths[0] = 50
    # ip.create_substack(data_folder=data_folder, selected_depths=selected_depths)




