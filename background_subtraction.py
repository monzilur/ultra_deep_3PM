import os
import numpy as np
import tifffile


# =========================
# SETTINGS
# =========================

data_folder = "/path/to/data/folder/20260724 FITC Acute Lightconversion/Stack/"

filename = "stack1_850-0_zoom20_10-0.7%_5fra_step10um_100kHz_ND1.2_00001.tif"

# stack1_850-0_zoom20_10-0.7%_5fra_step10um_100kHz_ND1.2_00001.tif
# stack2_1800-850_zoom20_22-0.5%_5fra_step10um_100kHz_00001.tif
# stack3_2000-1800_zoom20_50-22%_10fra_step10um_25kHz_00001.tif
# stack4_2250-2000_zoom20_100-50%_40fra_step10um_25kHz_00001.tif

# Background to subtract from each channel
#            CH1     CH2
# 25     -4830    3145
# 100   -4799    3073

background = {
    0: -4799,   # Channel 1 background
    1: 3073    # Channel 2 background
}

# background = {
#     0: -4830,   # Channel 1 background
#     1: 3145    # Channel 2 background
# }

# Output filename
output_path = "/path/to/data/folder/20260724 FITC Acute Lightconversion/Stack_Back_Sub/" + filename


# =========================
# LOAD
# =========================

input_path = os.path.join(data_folder, filename)

stack = tifffile.imread(input_path)

print("Original shape:", stack.shape)
print("Original dtype:", stack.dtype)

if stack.ndim != 5:
    raise ValueError(
        f"Expected a 5D stack (Z, T, C, Y, X), but got shape {stack.shape}"
    )

Z, T, C, Y, X = stack.shape

if C != 2:
    raise ValueError(f"Expected 2 channels, but found {C} channels.")


# =========================
# BACKGROUND SUBTRACTION
# =========================

# Convert to a signed type so subtraction does not wrap around
corrected = stack.astype(np.int32)

for c in range(C):

    bg = background[c]

    print(f"Subtracting background {bg} from channel {c + 1}")

    corrected[:, :, c, :, :] -= bg


# Prevent negative values
corrected[corrected < 0] = 0


# Convert back to original dtype
corrected = corrected.astype(stack.dtype)


# =========================
# SAVE
# =========================

tifffile.imwrite(
    output_path,
    corrected,
    photometric="minisblack"
)

print("\nDone!")
print("Output:", output_path)
print("Output shape:", corrected.shape)
print("Output dtype:", corrected.dtype)