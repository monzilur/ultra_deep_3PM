import os
from m1dls import event_aligned_plot_functions as pf
from m1dls import prettyplot as prplt
from scipy.signal import fftconvolve
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import matplotlib.gridspec as gridspec
from scipy.ndimage import percentile_filter

fig_w = 3

def get_deltaF_Fnot(fs, signal, moving_F0=False):
    # signal: 1D fluorescence trace
    # time: corresponding time vector

    # --- GCaMP8s decay constant ---
    tau = 0.29  # seconds

    # Window length in samples
    window_length = int(np.round(tau * fs))

    # enforce odd window length
    if window_length % 2 == 0:
        window_length += 1

    # --- Hamming window ---
    window = np.hamming(window_length)
    window /= window.sum()

    # --- Low-pass filter using FFT convolution ---
    F_filtered = fftconvolve(signal, window, mode='same')

    # --- Baseline RMS noise (std-like) from bottom 20% ---
    # --- Baseline RMS: bottom 20% ---
    if moving_F0:
        F0 = percentile_filter(F_filtered, percentile=10, size=240)
        # --- ΔF/F ---
        dff= (F_filtered - F0) / F0
    else:
        F0 = np.percentile(F_filtered, 20)
        dff = (F_filtered - F0) / F0
    baseline_vals = F_filtered[F_filtered <= F0]
    baseline_mean = np.sqrt(np.mean(baseline_vals ** 2))
    baseline_rms = np.sqrt(np.mean((baseline_vals - baseline_mean) ** 2))

    return dff, F_filtered, baseline_mean, baseline_rms

def bleach_correct(F):
    F = np.asarray(F, dtype=float)

    # Time vector
    t = np.arange(len(F))

    # Linear fit: F = m*t + b
    m, b = np.polyfit(t, F, 1)

    # Fitted bleaching trend
    F_fit = m * t + b

    # Normalize trend to preserve overall signal scale
    F_fit_norm = F_fit / np.mean(F_fit)

    # Correct fluorescence
    F_corrected = F / F_fit_norm

    return F_corrected


def deltaF_Fnot(moving_F0=False, suffix=''):
    prplt.set_fontsize(14)
    filename = '1510'
    # Load the mean image
    data_folder = '/path/to/data/folder/LFoV_longterm/20261006 LongTermGCaMP8 LightConversion/Mouse1R/FoV1/session_05/'
    roi_to_plot = [1, 2, 3, 8, 9]#list(np.arange(20, 40)) #[5, 9, 10, 12, 17, 18, 19, 31, 34, 36, 38]
    scalebar_pad = 0.2
    ylim = [-0.5, 2]
    dx = 10
    dy = 0.5
    fps = 6.18
    ind = np.arange(int(0 * fps), int(340* fps))
    avg_window = int(fps*1)

    # Load ROI data
    roi_data = pd.read_csv(data_folder + 'Results' + suffix + '.csv')
    mean_columns = [col for col in roi_data.columns if col.startswith('Mean') and col[4:].isdigit()]
    area_columns = [col for col in roi_data.columns if col.startswith('Area') and col[4:].isdigit()]
    if not roi_to_plot:
        roi_to_plot = np.arange(0,len(mean_columns))#
    else:
        roi_to_plot = list(np.array(roi_to_plot) - 1)

    background_val = -2700
    traces_per_subplot = 999999   # infinite → all in one subplot
    y_scale_factor = 0.8
    n_to_plot = len(roi_to_plot)
    photon_conv = 10000

    # -------------------------
    # Create 20% / 80% layout
    # -------------------------
    fig = plt.figure(figsize=(fig_w, 3))
    gs = gridspec.GridSpec(
        n_to_plot, 1,              # n rows, 1 column
        height_ratios=[1] * n_to_plot,
        hspace=0
    )


    # -------------------------
    # Bottom subplots: each ROI trace
    # -------------------------
    time = np.arange(0, roi_data[mean_columns[0]].shape[0]) * (1 / fps)
    kernel = np.ones(avg_window) / avg_window
    dFF_list = []
    for i in range(n_to_plot):
        ax = fig.add_subplot(gs[i])  # subplot for this ROI

        mean_col = mean_columns[roi_to_plot[i]]
        area_col = area_columns[roi_to_plot[i]]

        signal = (roi_data[mean_col] - background_val)
        signal = signal * roi_data[area_col] * fps/photon_conv

        dff, F, F0, rms = get_deltaF_Fnot(fps, signal[ind], moving_F0=moving_F0)
        # ax.plot(time[ind], signal[ind], linewidth=0.5, color='black')    if i == n_to_plot:
        dFF_list.append(dff)

        ax.plot(time[ind]-time[ind][0], dff, linewidth=0.5, color='black')
        # running_avg = fftconvolve(dff, kernel, mode="same12, 13, 22, 25, 28")
        # ax.plot(time[ind]-time[ind][0], running_avg, linewidth=2, color='gray')
        ax.set(ylim=ylim)
        ax.set_xlim((time[ind]-time[ind][0])[[0, -1]])

        # Y-axis formatting : {int(rms)}: {int(np.sqrt(F0))}
        ax.set_ylabel(f"{roi_to_plot[i] + 1}", rotation=0, ha='right', va='top', labelpad=10)
        ax.tick_params(axis="y", left=True, labelleft=True)

        # Optional: set nice y-limits automatically
        # ax.set_ylim([signal.min()*0.9, signal.max()*1.1])

        # Remove top/right spines
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.set_yticks([])

        # Only xlabel for last subplot
        if i == n_to_plot - 1:
            ax.set_xlabel("Time (s)")
        else:
            ax.set_xticklabels([])

        if i == 0:#n_to_plot - 1:
            # Create a new axes above the existing ax
            ax_top = ax.inset_axes([0, 0.8, 1, 1])
            ax_top.plot(time[ind] - time[ind][0], dff, linewidth=0.5, color='white')
            ax_top.set(ylim=ylim)
            ax_top.set_xlim((time[ind] - time[ind][0])[[0, -1]])
            # Remove axes decorations
            ax_top.set_axis_off()
            prplt.add_scalebar(ax_top, dx=dx, dy=dy, xlabel=str(dx) + ' s', ylabel=pf.deltaFF0_string + ' = ' + str(dy),
                               loc='upper right', pad=scalebar_pad)

    plt.tight_layout()
    if moving_F0:
        suffix = 'moving_F0' + suffix
    pf.save_figure(fig, data_folder + 'deltaF_Fnot_' + suffix, png='on')
    # plt.show()
    # dFF_list = np.asarray(dFF_list)
    # np.save('saved_data/' + filename, dFF_list)
    # fig = plt.figure(figsize=(5, 5))
    # plt.imshow(mean_image_array, cmap='gray')
    # plt.axis('off')
    # pf.save_figure(fig, data_folder + 'mean_image_smooth', png='on')

    print(f"Plotted {n_to_plot} ROIs in separate subplots")
    return fig, data_folder


def deltaF_Fnot_grid():
    from PIL import Image
    from io import BytesIO

    params = [
        {'moving_F0': False, 'suffix': ''},
        {'moving_F0': True, 'suffix': ''},
        {'moving_F0': False, 'suffix': '_Mean_1_1_3'},
        {'moving_F0': True, 'suffix': '_Mean_1_1_3'},
        {'moving_F0': False, 'suffix': '_Mean_1_1_5'},
        {'moving_F0': True, 'suffix': '_Mean_1_1_5'},
    ]

    images = []

    for p in params:
        fig, data_folder = deltaF_Fnot(**p)

        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=600, bbox_inches='tight')
        buf.seek(0)

        images.append(Image.open(buf).convert('RGB').copy())

        plt.close(fig)

    # Create 2 x 3 montage
    cols = 3
    rows = 2

    w, h = images[0].size

    montage = Image.new('RGB', (cols * w, rows * h), 'white')

    for i, img in enumerate(images):
        x = (i // rows) * w
        y = (i % rows) * h
        montage.paste(img, (x, y))

    # Display montage
    grid_fig = plt.figure(figsize=(fig_w*2.5, 8))
    plt.imshow(montage)
    plt.axis('off')
    pf.save_figure(grid_fig, data_folder + 'deltaF_Fnot_grid', png='on')
    plt.show()


if __name__ == '__main__':
    deltaF_Fnot_grid()
    # deltaF_Fnot_grid()


