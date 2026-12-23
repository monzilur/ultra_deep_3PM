import tifffile
from matplotlib.colors import LinearSegmentedColormap
from m1dls import image_processing as ip

gfp_cmap = LinearSegmentedColormap.from_list('gfp', ip.gray_colors)

import numpy as np
import cv2
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
import os
import tifffile as tiff

# ---------------------------
# Utilities
# ---------------------------

def to_uint8(img):
    img = img.astype(np.float32)
    img -= img.min()
    if img.max() > 0:
        img /= img.max()
    return (img * 255).astype(np.uint8)

def percentile_clip(img, p_low, p_high):
    lo, hi = np.percentile(img, (p_low, p_high))
    img = np.clip(img, lo, hi)
    return img

def exp_scale(img, alpha=5.0):
    img = img.astype(np.float32) / 255.0
    out = np.exp(alpha * img) - 1
    out /= (np.exp(alpha) - 1)
    return (out * 255).astype(np.uint8)

# ---------------------------
# Filter pipeline
# ---------------------------

def process_image(
    img,
    p_low,
    p_high,
    gaussian_k,
    clahe_clip,
    gamma,
    unsharp_strength,
    exp_alpha,
):
    # Percentile clipping FIRST (very important)
    img = percentile_clip(img, p_low, p_high)

    img = to_uint8(img)

    if gaussian_k > 0:
        k = int(gaussian_k) * 2 + 1
        img = cv2.GaussianBlur(img, (k, k), 0)

    if clahe_clip > 0:
        img = cv2.createCLAHE(
            clipLimit=clahe_clip, tileGridSize=(8, 8)
        ).apply(img)

    if gamma != 1.0:
        img = np.power(img / 255.0, gamma)
        img = (img * 255).astype(np.uint8)

    if unsharp_strength > 0:
        blur = cv2.GaussianBlur(img, (0, 0), 1.0)
        img = cv2.addWeighted(
            img, 1 + unsharp_strength,
            blur, -unsharp_strength, 0
        )

    if exp_alpha > 0:
        img = exp_scale(img, exp_alpha)

    return img

# ---------------------------
# Interactive viewer
# ---------------------------

def interactive_viewer(stack, source_fname="stack.npy"):
    is_stack = stack.ndim == 3

    fig, ax = plt.subplots()
    plt.subplots_adjust(left=0.28, bottom=0.52)

    img_disp = ax.imshow(
        to_uint8(stack[0] if is_stack else stack),
        cmap="gray"
    )
    ax.set_title("Image enhancement playground")
    ax.axis("off")

    # ---------------- Sliders ----------------
    ax_frame   = plt.axes([0.28, 0.45, 0.65, 0.03])
    ax_plow    = plt.axes([0.28, 0.40, 0.65, 0.03])
    ax_phigh   = plt.axes([0.28, 0.36, 0.65, 0.03])
    ax_gauss   = plt.axes([0.28, 0.31, 0.65, 0.03])
    ax_clahe   = plt.axes([0.28, 0.26, 0.65, 0.03])
    ax_gamma   = plt.axes([0.28, 0.21, 0.65, 0.03])
    ax_unsharp = plt.axes([0.28, 0.16, 0.65, 0.03])
    ax_exp     = plt.axes([0.28, 0.11, 0.65, 0.03])

    s_frame = Slider(
        ax_frame, "Frame", 0,
        stack.shape[0]-1 if is_stack else 0,
        valinit=0, valstep=1
    )

    s_plow    = Slider(ax_plow,  "Percentile low",  0, 20, valinit=1)
    s_phigh   = Slider(ax_phigh, "Percentile high", 80, 100, valinit=99)
    s_gauss   = Slider(ax_gauss, "Gaussian", 0, 10, valinit=1)
    s_clahe   = Slider(ax_clahe, "CLAHE", 0, 5, valinit=2)
    s_gamma   = Slider(ax_gamma, "Gamma", 0.2, 4, valinit=1)
    s_unsharp = Slider(ax_unsharp, "Unsharp", 0, 2, valinit=0.8)
    s_exp     = Slider(ax_exp, "Exponential", 0, 8, valinit=0)

    # ---------------- Update function ----------------
    def update(val):
        idx = int(s_frame.val) if is_stack else None
        img = stack[idx] if is_stack else stack

        out = process_image(
            img,
            p_low=s_plow.val,
            p_high=s_phigh.val,
            gaussian_k=s_gauss.val,
            clahe_clip=s_clahe.val,
            gamma=s_gamma.val,
            unsharp_strength=s_unsharp.val,
            exp_alpha=s_exp.val,
        )

        img_disp.set_data(out)
        fig.canvas.draw_idle()

    for s in [s_frame, s_plow, s_phigh, s_gauss, s_clahe,
              s_gamma, s_unsharp, s_exp]:
        s.on_changed(update)

    # ---------------- Save stack button ----------------
    ax_save = plt.axes([0.4, 0.01, 0.18, 0.08])
    btn_save = Button(ax_save, "Save stack")

    def save_stack(event):
        base, ext = os.path.splitext(source_fname)
        outname = f"{base}_filtered"

        out = np.zeros_like(stack, dtype=np.uint8)

        for i in range(stack.shape[0]) if is_stack else [None]:
            img = stack[i] if is_stack else stack
            processed = process_image(
                img,
                p_low=s_plow.val,
                p_high=s_phigh.val,
                gaussian_k=s_gauss.val,
                clahe_clip=s_clahe.val,
                gamma=s_gamma.val,
                unsharp_strength=s_unsharp.val,
                exp_alpha=s_exp.val,
            )
            if is_stack:
                out[i] = processed
            else:
                out = processed

        if ext.lower() in [".tif", ".tiff"]:
            tiff.imwrite(outname + ".tif", out)
            print(f"Saved TIFF stack → {outname}.tif")
        else:
            np.save(outname + ".npy", out)
            print(f"Saved NumPy stack → {outname}.npy")

    btn_save.on_clicked(save_stack)

    plt.show()

# ---------------------------
# Example usage
# ---------------------------

if __name__ == "__main__":
    # Example: load a stack or single image
    # --- PARAMETERS ---
    data_folder = '/path/to/data/folder/LFoV/20260205 GCaMP8s mPFC/Activity/StackREF/ROI/'
    # stack= tifffile.imread(data_folder + 'substack.tif')
    fname = "substack.tif"
    output_path = data_folder + fname
    #
    # cleaned_stack = stack[10]
    # print(cleaned_stack.shape)
    #
    # # -----------------------------
    # # STEP 3 — SAVE RESULT
    # # -----------------------------
    # tifffile.imwrite(output_path, cleaned_stack, bigtiff=True)
    # print("Saved:", output_path)
    stack = tifffile.imread(output_path)
    # fig, ax = plt.subplots(1, 2, figsize=(10,4))
    # ax1, ax2 = ax
    #
    # gamma = 0.5
    # stack = np.power(stack / 255.0, gamma) * 255
    # stack.astype(np.uint8)
    #
    # ax1.imshow(stack, cmap=gfp_cmap)
    #
    # ax2.hist(stack.ravel(), bins=20, color='black')
    # plt.show()
    interactive_viewer(stack, source_fname=fname)