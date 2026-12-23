import os
import tifffile
import numpy as np
import glob
import matplotlib.pyplot as plt
from pathlib import Path
from m1dls import event_aligned_plot_functions as pf
from m1dls  import image_processing as ip
from saturation_pulse_energy import get_laser_power_setting


if __name__ == '__main__':

    session = 3

    # ================    Session 1    ==================

    if session == 1:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260328 LongTermMouseImaging/DecMouse/Stack2/'
        step_size = [5, 5, 10, 50]
        power_setting = [(0.3, 5), (5, 20), (20, 100), (100, 100)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1000),
            (1000, 1360),
            (1360, 1690)
        ]

    elif session == 2:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260328 LongTermMouseImaging/DecMouse/Stack3/'
        step_size = [5, 5, 10, 10]
        power_setting = [(0.3, 5), (5, 20), (20, 100), (100, 100)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1000),
            (1000, 1360),
            (1360, 1690)
        ]

    elif session == 3:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260328 LongTermMouseImaging/DecMouse/Stack4/'
        step_size = [5, 5, 10, 10]
        power_setting = [(0.3, 5), (5, 20), (20, 100), (100, 100)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1000),
            (1000, 1360),
            (1360, 1690)
        ]

    elif session == 4:
        data_folder = '/path/to/data/folder/LFoV_longterm/20260328 LongTermMouseImaging/Mouse1/'
        step_size = [20, 20, 20]
        power_setting = [(0.3, 20), (20, 100), (100, 100)]
        # for ii in range(4):
        #     power_setting[ii] = tuple(np.array(power_setting[ii]) * 2)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [
            (0, 1000),
            (1000, 1360),
            (1360, 1690)
        ]


    ip.merge_stack(data_folder, step_size, power_setting, last_depth=last_depth)
    step, n_frames = (20, 304)
    # frames_to_plot = list(range(0, n_frames-10, step)) + list(range(n_frames-10, n_frames))
    frames_to_plot = ip.depth_to_frame(data_folder,
    list(np.arange(0, 1250, 50)) + [1280, 1380, 1480, 1580, 1600, 1650, 1700, 1750, 1800])
    # frames_to_plot = ip.depth_to_frame(data_folder,
    # [-15, 130, 230, 400, 520, 670,
    #     740, 995, 1010, 1025, 1045, 1320, 1520,
    #  1575, 1640, 1740, 1790, 1840, 1920, 1975])

    background_filename = 'Background_00001.tif'
    # background_value = ip.background_mean(Path(data_folder).resolve().parent / background_filename)
    background_value = -2650
    ip.tiff_grid(data_folder=data_folder, THG=False, colors=ip.green_colors,
                 lower_percentile=20, upper_percentile=98, frames_to_plot=frames_to_plot,
                 filename_suffix='', n_cols=5, background_value=background_value)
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
    # ip.calc_EAL(data_folder=data_folder, ranges=ranges)
    ip.make_calibrated_tif(data_folder, apply_contrast_normalization=False,
                           channel=1,
        background_value=ip.background_mean(background_tif='/path/to/data/folder/LFoV_longterm/20260331 LongTermMouseImaging/Background_00001.tif'))
    ip.make_calibrated_tif(data_folder, apply_contrast_normalization=True,
                        lower_percentile=20, upper_percentile=98, channel=1)
    # ip.create_substack(data_folder=data_folder)




