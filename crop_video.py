import os
import cv2

# ---------- USER INPUT ----------
data_folder ='/path/to/data/folder/Video/'
input_path = "/path/to/data/folder/Imaris_Data/Qdot2Ch/Snapshots/Composite_str_1_2026-02-11T15-11-03.mp4"
output_path = data_folder + "Qdot_3D_perspectives.mp4"
t1 = 4      # start time in seconds
t2 = 5.5     # end time in seconds
# --------------------------------

# Open video
cap = cv2.VideoCapture(input_path)

if not cap.isOpened():
    raise Exception("Error opening video file")

# Get video properties
fps = cap.get(cv2.CAP_PROP_FPS)
frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

print(f"FPS: {fps}")
print(f"Total frames: {total_frames}")

# Convert times to frame indices
start_frame = int(t1 * fps)
end_frame = int(t2 * fps)

# Ensure valid range
start_frame = max(0, start_frame)
end_frame = min(total_frames, end_frame)

# Define codec and output writer
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_path, fourcc, int(fps/3),
                      (frame_width, frame_height))

# Jump directly to start frame
cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

current_frame = start_frame

while current_frame < end_frame:
    ret, frame = cap.read()
    if not ret:
        break

    out.write(frame)
    current_frame += 1

cap.release()
out.release()

print("Video successfully cropped.")
