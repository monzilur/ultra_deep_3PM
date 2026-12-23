import os
import tifffile
import numpy as np
from m1dls import event_aligned_plot_functions as pf
from blood_vessel_mouse2_session_1 import calc_EAL


def merge_stack():
    tiff = ['Stack1_00001.tif', 'Stack_00002.tif', 'Stack_00003.tif',
            'Stack_00004.tif', 'Stack_1900_2100_00001.tif',
            'SinglePlane_2100_00001.tif']

    channel1_frames = []
    channel2_frames = []

    for ii in range(0, 3):
        stack = tifffile.imread(data_folder + tiff[ii])

        # Put every other frame in two separate channels
        channel1_frames.append(stack[0::2][:-1])  # Even frames: 0, 2, 4...
        channel2_frames.append(stack[1::2][:-1])  # Odd frames: 1, 3, 5...

    # Process 4th file (10 micron step size) with frame averaging
    stack_4 = tifffile.imread(data_folder + tiff[3])
    ch1_4 = stack_4[0::2]  # Even frames
    ch2_4 = stack_4[1::2]  # Odd frames

    # Process 5th file (50 micron step size) with frame averaging
    stack_5 = tifffile.imread(data_folder + tiff[4])
    ch1_5 = stack_5.mean(1).squeeze()[:, 0]  # Even frames
    ch2_5 = stack_5.mean(1).squeeze()[:, 1]  # Odd frames

    # Process 6th file (a single depth) with frame averaging
    stack_6 = tifffile.imread(data_folder + tiff[5])
    ch1_6 = stack_6.mean(axis=0)[0]  # Even frames
    ch2_6 = stack_6.mean(axis=0)[1] # Odd frames

    # Average every 8 frames for 10 micron data to match 5 micron resolution
    def average_every_n(frames, n=8):
        num_frames = len(frames) // n * n  # Use only complete groups
        averaged = np.mean(frames[:num_frames].reshape(-1, n, *frames.shape[1:]), axis=1)
        return averaged

    ch1_4_avg = average_every_n(ch1_4, 8)
    ch2_4_avg = average_every_n(ch2_4, 8)

    print(np.concatenate(channel1_frames, axis=0).shape)

    # Add averaged frames to channels
    channel1_frames.append(ch1_4_avg[:-1])
    channel2_frames.append(ch2_4_avg[:-1])

    print(np.concatenate(channel1_frames, axis=0).shape)

    # ch1_5[-1] = ch1_6
    # ch2_5[-1] = ch2_6

    # Add averaged frames to channels
    channel1_frames.append(ch1_5[1:])
    channel2_frames.append(ch2_5[1:])


    # Concatenate all frames
    merged_channel1 = np.concatenate(channel1_frames, axis=0)
    merged_channel2 = np.concatenate(channel2_frames, axis=0)

    # Save results
    tifffile.imwrite(data_folder + 'merged_channel1.tif', merged_channel1)
    tifffile.imwrite(data_folder + 'merged_channel2.tif', merged_channel2)

    print(f"Merged Channel 1 shape: {merged_channel1.shape}")
    print(f"Merged Channel 2 shape: {merged_channel2.shape}")

    stack_depths = np.concatenate([np.arange(0, 340)*5, np.arange(0, 25)*10 + 5*340,
                             np.arange(0, 4)* 50 + 5*340+250])

    power_curve = np.concatenate([np.logspace(np.log10(0.3), np.log10(3), 170),
                                  np.logspace(np.log10(3), np.log10(11), 50),
                                  np.logspace(np.log10(11), np.log10(40), 120),
                                  np.logspace(np.log10(40), np.log10(100), 26),
                                  np.ones((3))*100])


    np.save(data_folder + 'stack_depths.npy', stack_depths)
    np.save(data_folder + 'power_curve.npy', power_curve)

def create_power_curve():
    EAL = 300
    PZ = 2
    P0 = lambda z: PZ / np.exp(-z / EAL)
    for z in range(0, 2000, 100):
        print(z, ': {:.2f}'.format(100 * P0(z) * 1e-3))


if __name__ == '__main__':
    data_folder = '/path/to/data/folder/LFoV/20251021 BloodVessel/11/'
    # merge_stack()
    calc_EAL(data_folder=data_folder, ranges=[(0, 830), (830, 1120), (1120, 1690)])
    # create_power_curve()



