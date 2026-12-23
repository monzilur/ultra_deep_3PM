import os
import numpy as np
from pathlib import Path

from IPython.core.pylabtools import figsize

from saturation_pulse_energy import get_laser_power_setting
from m1dls import image_processing as ip


if __name__ == '__main__':

    session = 13

    # ================ Light conversion laser ==============
    if session == 7:
        data_folder = '/path/to/data/folder/LFoV/20260722 FITC Acute Lightconversion/Stack/'
        step_size = [20, 20, 20]
        motor_setting = [(0.4, 10, 'ND'), (0.5, 22, '100'), (22, 100, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV/20260722 FITC Acute Lightconversion/20260722Power.xlsx')
        print(power_setting)
        last_depth = -20
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500), (1500, 2000)]

    elif session == 8:
        data_folder = '/path/to/data/folder/LFoV/20260722 FITC Acute Lightconversion/Stack2/'
        step_size = [10, 10, 10, 50]
        motor_setting = [(0.4, 10, 'ND'), (0.5, 22, '100'), (22, 100, '25'), (100, 100, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
                '/path/to/data/folder/LFoV/20260722 FITC Acute Lightconversion/20260722Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500), (1500, 2000)]

    elif session == 9:
        data_folder = '/path/to/data/folder/20260724 FITC Acute Lightconversion/Stack_Back_Sub/'
        step_size = [10, 10, 10, 10]
        motor_setting = [(0.7, 10, 'ND'), (0.5, 22, '100'), (22, 50, '25'), (50, 100, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               '/path/to/data/folder/20260724 FITC Acute Lightconversion/20260724Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 820), (820, 1000), (1000, 1500), (1500, 2000)]

    elif session == 10:
        data_folder = "/path/to/data/folder/20260725 AcuteMouseImaging Lightconversion/Stack_Back_Sub/"
        step_size = [10, 10, 10, 10]
        motor_setting = [(0.8, 10, 'ND'), (0.5, 22, '100'), (22, 50, '25'), (50, 100, '25')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               '/path/to/data/folder/20260724 FITC Acute Lightconversion/20260724Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500), (1500, 2000)]

    elif session == 11:
        data_folder = "/path/to/data/folder/LFoV_longterm/20260715 LongTermMouseImaging Lightconversion/Mouse1/"
        step_size = [10, 10, 10, 10, 10]
        motor_setting = [(0.6, 10, 'ND'), (0.5, 4, '100'), (4, 20, '100'), (20, 25, '100'), (25, 28, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               '/path/to/data/folder/LFoV_longterm/20260715 LongTermMouseImaging Lightconversion/20260715Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750), (750, 950), (950, 1500), (1500, 2000)]

    elif session == 12:
        day_folder = "/path/to/data/folder/20261022 AcuteQdot605-1700nm/"
        data_folder = "/path/to/data/folder/20261022 AcuteQdot605-1700nm/mouse/Merged_stack/"
        step_size = [10, 10, 10, 10, 10]
        motor_setting = [(0.5, 12, 'ND'), (1.1, 50, '100'), (50, 50, '100'), (50, 50, '100'), (50, 50, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               day_folder + '20261022Power.xlsx')
        print(power_setting)
        last_depth = -50
        # Define the ranges for line fitting
        ranges = [(50, 800), (800, 1050), (1050, 2000)]


    elif session == 13:
        day_folder = "/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/"
        data_folder = "/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/mouse/LFoV/"
        step_size = [50, 50]
        motor_setting = [(0.8, 20, 'ND'), (1.8, 49, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               day_folder + '20261106Power.xlsx')
        print(power_setting)
        last_depth = 100
        # Define the ranges for line fitting
        ranges = [(50, 800), (800, 1050), (1050, 2000)]


    elif session == 14:
        day_folder = "/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/"
        data_folder = "/path/to/data/folder/LFoV/20261106 AcuteQdot605-1700nm/mouse/Stack/"
        step_size = [10, 10, 10, 10, 10]
        motor_setting = [(0.2, 0.2, 'ND'), (0.4, 10, 'ND'), (0.9, 15, '100'), (15, 40, '100'), (40, 50, '100')]
        power_setting = ip.read_power_light_conversion(motor_setting,
               day_folder + '20261106Power.xlsx')
        print(power_setting)
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(50, 800), (800, 1050), (1050, 2200)]


    # ================    Session 1    ==================
    elif session == 1:
        day_folder = '/path/to/data/folder/LFoV/20251023 BloodVessel/'
        data_folder = day_folder + '2/'
        step_size = [5, 5, 5, 20, 20]
        power_setting = [(0.4, 2), (2, 18), (18, 50), (50, 100), (100, 100)]
        reprate = [200, 200, 200, 100, 100]
        power_setting = get_laser_power_setting(power_setting, reprate=reprate)
        last_depth = -25
        # Define the ranges for line fitting
        ranges = [(50, 1150),(1200, 1400)]


    elif session == 4:
        data_folder = '/path/to/data/folder/LFoV/20251218 Qdot605 mouse/Stack1/'
        step_size = np.ones(6) * 10
        power_setting = [(0.2, 2.5), (2.5, 10), (10, 20), (20, 60), (60, 100), (100, 100)]
        reprate = np.ones(6) * 100
        motor, pe = ip.read_power("/path/to/data/folder/LFoV/20251218 Qdot605 mouse/20251215Power.xlsx")
        # power_setting = get_laser_power_setting(power_setting, reprate=reprate)
        motor_query = np.array([m for m, _ in power_setting])
        # Interpolate PE
        pe_interp = np.interp(motor_query, motor, pe)
        power_setting_pe = [
            (m, pe_i) for m, pe_i in zip(motor_query, pe_interp)
        ]
        last_depth = -20
        # Define the ranges for line fitting
        ranges = [(0, 750),
            (750, 950),
            (950, 2000),
        ]

    elif session == 5:
        data_folder = '/path/to/data/folder/LFoV/20251216 Qdot605 mouse/Stack2/'
        step_size = np.ones(2) * 10
        power_setting = [(0.05, 4), (4, 20)]
        reprate = np.ones(2) * 100
        motor, pe = ip.read_power("/path/to/data/folder/LFoV/20251216 Qdot605 mouse/20251213Power.xlsx")
        # power_setting = get_laser_power_setting(power_setting, reprate=reprate)
        motor_query = np.array([m for m, _ in power_setting])
        # Interpolate PE
        pe_interp = np.interp(motor_query, motor, pe)
        power_setting_pe = [
            (m, pe_i) for m, pe_i in zip(motor_query, pe_interp)
        ]
        last_depth = 0
        # Define the ranges for line fitting
        ranges = [(0, 750),
                  (750, 950),
                  ]

    elif session == 6:
        data_folder = '/path/to/data/folder/LFoV/20260127 FITC&GCaMP8s resolution stack/FITC/stack1/'
        step_size = [0.5]
        power_setting = [(91, 95)]
        reprate = [100]
        power_setting = get_laser_power_setting(power_setting, reprate=reprate)
        last_depth = 1810

    elif session == 1:
        data_folder = '/path/to/data/folder/LFoV/20251021 BloodVessel/11/'


    # ip.merge_stack(data_folder, step_size, power_setting, last_depth=last_depth, frame_fraction=1)
    # print(np.asarray(power_setting) * 1e-9 * 1e5 * 1e3)
    step, n_frames = (5, 384)
    frames_to_plot = list(range(0, n_frames, step))
    frames_to_plot = ip.depth_to_frame(data_folder, depth_list=[550, 850, 1000, 1400, 1900, 2050, 2200, 2400])#list(np.arange(400, 2450, 400)))
    frames_to_plot = sorted(frames_to_plot)
    background_filename = day_folder + 'Background_CH1_win[63-69]_00001.tif'
    background_value = ip.background_mean(background_filename)#Path(data_folder).resolve().parent / background_filename)
    # ip.tiff_grid(data_folder=data_folder, THG=False, colors=ip.green_colors,
    #              lower_percentile=0.1, upper_percentile=99.8, frames_to_plot=frames_to_plot,
    #              filename_suffix='', n_cols=6, background_value=background_value,
    #              scalebar_color='white', pixels_per_um=2,filter_on=False)

    ip.single_column_tiff_grid(data_folder=data_folder, THG=False, colors=ip.red_colors,
                 lower_percentile=85, upper_percentile=98, frames_to_plot=frames_to_plot,
                 filename_suffix='', background_value=background_value, scale_um= 200, save=True,
                 pixels_per_um=0.384,filter_on=False, n_cols=4, gap=0.01, scalebar_color='white', figsize=(16,8))
    # ip.calc_EAL(data_folder=data_folder, ranges=ranges)
    # ip.make_calibrated_tif(data_folder, apply_contrast_normalization=False, background_value=background_value)
    # ip.make_calibrated_tif(data_folder, apply_contrast_normalization=True, lower_percentile=0.1, upper_percentile=99.8,
    #                        background_value=background_value)
    # selected_depths = np.arange(0, 2300, 100)
    # # selected_depths = np.concatenate([
    # #     np.arange(0, 2000, 50),
    # #     np.arange(2000, 2160, 20),
    # #     np.arange(2150, 2350, 50)
    # # ])
    # selected_depths[0] = 20
    # ip.create_substack(data_folder=data_folder, selected_depths=selected_depths)


