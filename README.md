# ultra_deep_3PM

Cite:
Rahman, Monzilur, Chi Liu, Dimitre G. Ouzounov, and Chris Xu. "Three photon microscopy of mouse brain structure and function at 2 mm depth and beyond." bioRxiv (2026): 2026-04.

https://www.biorxiv.org/content/10.64898/2026.04.06.716666v1

## License

This project is licensed under the GNU General Public License v2.0 (GPL-2.0).
See the [LICENSE](LICENSE) file for the full license text.

---

## Overview

This repository contains the Python analysis code used for the bioRxiv manuscript
*"Three photon microscopy of mouse brain structure and function at 2 mm depth and beyond."*
The scripts cover structural and functional three-photon (3P) imaging analysis, including
volume reconstruction, signal-to-background ratio (SBR) quantification, spatial resolution
estimation, laser pulse-energy calibration, GCaMP activity extraction (ΔF/F0), photon-count
normalization, ROI annotation, and figure generation.

All input and output paths are anonymized as `/path/to/data/folder/` or `/path/to/data/folder/...`.
Before running any script, replace these placeholders with your local data paths.

## Requirements

- Python 3.9+
- `numpy`, `scipy`, `pandas`, `matplotlib`, `tifffile`, `roifile`, `opencv-python` (`cv2`, for video cropping only)
- `suite2p` (required only by `process_data_by_suite2p.py`)
- `m1dls` — internal lab utility package providing image processing (`image_processing`),
  event-aligned plotting (`event_aligned_plot_functions`), and publication styling (`prettyplot`).
  Replace with local equivalents or make available on your `PYTHONPATH`.

## Repository Structure

```
.
├── README.md
├── Biorxiv_Supplementary_Videos/   # Supplementary videos for the bioRxiv preprint
├── Supplementary_Videos/           # Final publication supplementary videos
└── *.py                            # Analysis and figure-generation scripts
```

## Script Descriptions

### 1. Data Acquisition, Preprocessing, and ROI Segmentation

| Script | Description |
|---|---|
| `process_data_by_suite2p.py` | Runs Suite2p motion correction, registration, and ROI extraction on one-photon/3P functional imaging sessions (`fs = 6.18 Hz`, 120 × 120 px planes) and saves results. Includes helpers to copy processed outputs between drives. |
| `background_subtraction.py` | Subtracts measured detector background offsets from each channel of dual-channel fluorescence stacks and writes a background-corrected TIFF (`stack_Back_Sub`). |
| `image_filtering.py` | Interactive Matplotlib-based viewer for exploring image stacks; supports percentile clipping, exponential contrast scaling, and saving the processed stack. |
| `annotate_ROIs.py` | Overlays ImageJ ROI contours (`RoiSet`) on the mean fluorescence image of a session with green/black colormaps and saves the annotated figure (`annotated_mean_image`). |
| `old_annotate_ROIs.py` | Earlier version of ROI annotation for the CA1 1 MHz dataset, plotting a selected subset of ROIs over the mean image. |

### 2. Volume Merging and Structural Imaging

| Script | Description |
|---|---|
| `blood_vessel_mouse1.py` | Merges dual-channel blood-vessel imaging stacks acquired with variable axial step sizes into aligned channel volumes, generates the depth index (`stack_depths.npy`), and builds the laser power calibration curve. |
| `blood_vessel_mouse2_session_1.py` | Driver for blood-vessel and structural volume sessions: selects acquisition settings per session (step sizes, power settings, last depth, line-fit ranges), computes laser power calibration from power-meter Excel files, merges stacks, and generates depth-resolved montage/overview figures. |
| `longterm_gcamp8s_mouse.py` | Processes longitudinal GCaMP8s mouse imaging sessions: merges multi-step z-stacks with laser power normalization, and selects depths/frames for structural comparison figures. |
| `gcamp6s_mouse.py` | Processes and visualizes GCaMP6s and GCaMP8s volume sessions; provides functions for side-by-side and RGB-combined depth grids/frames with power-normalized merged stacks. |
| `crop_video.py` | Trims an input video (e.g., Imaris 3D perspective rendering) between specified start and end times using OpenCV and writes the cropped MP4. |
| `draftpad.py` | Exploratory analysis of field-of-view uniformity across imaging depths using per-dimension percentile profiles of calibrated, contrast-normalized OME-TIFF stacks. |

### 3. Signal-to-Background Ratio (SBR) Quantification

| Script | Description |
|---|---|
| `SBR_calculation.py` | Computes SBR from ROI-defined profiles and depth-resolved intensity stacks. Generates ROI montage overlays and plots intensity versus depth (photons/pulse) with SBR estimates. |
| `SBR_caculation_old.py` | Earlier implementation of the SBR workflow (filename retained for provenance) producing the same depth-resolved SBR/intensity analysis and linear SBR slope fit (µm⁻¹ and mm⁻¹). |
| `single_plane_SBR_caculation.py` | Computes SBR at a single imaging plane from ImageJ ROI outlines and intensity line profiles (`neuron1/2`, `background` CSV and `.roi` files), plotting ROI profiles and saving the figure. |

### 4. Spatial Resolution Analysis

| Script | Description |
|---|---|
| `resolution_analysis.py` | Fits a Gaussian (with offset) to lateral resolution measurements of Qdot605/1700 nm samples, converts frame indices to axial position, computes full width at half maximum (FWHM), and saves the resolution figure. |
| `thin_film.py` | Fits a Gaussian to axial intensity profiles of a thin fluorescent film to estimate the axial point-spread-function FWHM and saves the resulting figure. |

### 5. Laser Calibration and Theoretical Modeling

| Script | Description |
|---|---|
| `saturation_pulse_energy.py` | Implements laser power look-up/interpolation between controller settings and measured power at 100/200/500 kHz repetition rates, provides `get_laser_power_setting` for acquisition scripts, and estimates saturation pulse energy (`Esat`). |
| `theoretical_analysis.py` | Models 3P imaging performance: photon flux and photons per pulse as a function of wavelength and pulse energy, interpolation of two-/three-photon cross-sections, and calculation of S3P/S2P ratios and depth-dependent signal (used for Figure S6 and related panels). |

### 6. Functional Activity and Photon-Count Analysis

| Script | Description |
|---|---|
| `deltaF_Fnot_analysis.py` | Computes bleaching-corrected ΔF/F0 traces from Suite2p `Results.csv` ROI fluorescence using a Hamming-windowed low-pass filter and GCaMP8s decay constant (τ = 0.29 s); supports static or moving baseline (F0) and grid-plot outputs. |
| `activity_analysis.py` | Loads ROI mean/area traces, applies photon conversion and background subtraction, and plots population activity traces over a selected time window (event-aligned analysis). |
| `activity_analysis_old.py` | Earlier version of the activity trace analysis using a registered mean-image stack (`.tif`) and Suite2p ROI data. |
| `photon_counts.py` | Converts ROI fluorescence traces to photon-per-second rates using calibration factors, performs bleaching correction via `deltaF_Fnot_analysis`, and plots representative ROI traces and photon-count distributions. |
| `check_deltaF_Fnot_analysis.py` | Utility that loads a saved ΔF/F0 trace (`saved_data/<filename>.npy`), extracts a single-spike segment, and plots it for quality control. |

## General Usage

1. Clone the repository and install the dependencies listed above.
2. Ensure the internal `m1dls` package is importable, or substitute equivalent functions.
3. Replace `/path/to/data/folder/` placeholders in the script you intend to run with your data location.
4. Most scripts are configured by editing the `data_folder` variable (and `session` selector where
   present) at the top of the script, then running:

```bash
python <script_name>.py
```

Output figures are saved alongside the input data via `pf.save_figure(...)` where enabled.

## Notes

- Scripts preserve their original names (including legacy spelling such as `SBR_caculation_old.py`)
  for reproducibility and cross-referencing with the manuscript.
- The `_old` scripts are retained as historical versions; the non-`_old` counterparts are the
  versions used for the final analyses unless otherwise noted.
- Data files (raw stacks, ROI sets, power-meter spreadsheets) are not included in this repository
  and should be requested from the corresponding author.
