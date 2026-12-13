#!/usr/bin/env python3
import matplotlib
matplotlib.use('Agg') # To plot without a display environment.

import numpy as np
import matplotlib.pyplot as plt
import cv2
import av
import os
from scipy.optimize import curve_fit

# Parameters
N = 10                  # Number of particles
length = 1              # Length between particles
num_frames = 100        # Number of frames in the simulation

# Initialize positions and angles
angles = np.zeros(N)  # Initial angles
positions = np.zeros((N, 2))  # Positions of each particle in 2D space

# List to store radii of the minEnclosingCircle
radii = []

# Set initial positions along the x-axis
for i in range(N):
    positions[i, :] = [i * length, 0]  # The first particle is at the origin

# Directory to save frames
frame_dir = 'frames'
os.makedirs(frame_dir, exist_ok=True)

def update_positions():
    """ Update the positions of the string based on angles """
    for i in range(1, N):
        positions[i, 0] = positions[i - 1, 0] + length * np.cos(angles[i])
        positions[i, 1] = positions[i - 1, 1] + length * np.sin(angles[i])

def plot_frame(frame_idx):
    """ Plot and save the current frame """
    fig, ax = plt.subplots(figsize=(16, 9))
    ax.plot(positions[:, 0], positions[:, 1], '-o')
    
    # Calculate and draw the enclosing circle
    (x_center, y_center), radius = cv2.minEnclosingCircle(positions.astype(np.float32))
    circle = plt.Circle((x_center, y_center), radius, color='blue', fill=False, linestyle='--', linewidth=1.5, alpha=0.5)
    ax.add_artist(circle)
    
    ax.set_xlim(-N * length, N * length)
    ax.set_ylim(-N * length, N * length)
    ax.set_aspect('equal', adjustable='box')
    ax.set_title(f"Frame {frame_idx}, Radius of Min Enclosing Circle: {radius:.2f}")
    plt.savefig(f"{frame_dir}/frame_{frame_idx:04d}.png")
    plt.close()
    
    # Store the radius
    radii.append(radius)

# Plot initial stretched frame
plot_frame(0)

# Simulation
for frame in range(1, num_frames + 1):
    # Adjust angles with weighted randomness
    for i in range(1, N):
        # max_variation = np.pi * (i / (N - 1))                                   # Linear growth of allowed angle variation from +/- 0 to +/- pi
        # angles[i] += np.random.uniform(-max_variation, max_variation)           # Linear growth of allowed angle variation from +/- 0 to +/- pi
        angle_variation = np.pi / 4                                               # Maximum random angle variation per frame (np.pi / 4)
        angles[i] += np.random.uniform(-angle_variation, angle_variation)     # All points can freely vary their angles
    update_positions()
    plot_frame(frame)
    
    # Print the current frame number on the same line
    print(f"Processing frame {frame}/{num_frames}", end='\r')

# Ensure the final printout isn't on the same line as the progress
print("\nSimulation complete.")




# Creating a video from images
print("\nCreating a video from images...")

frame_files = [f"{frame_dir}/frame_{i:04d}.png" for i in range(num_frames + 1)]
images = [cv2.imread(frame) for frame in frame_files if frame is not None]
output = av.open('entropic_string_evolution.mp4', mode='w') # Open an output container

# Add a video stream, specifying codec and framerate
stream = output.add_stream('h264', rate=10)  # Assuming a frame rate of 5 fps
stream.width = images[0].shape[1]
stream.height = images[0].shape[0]
stream.pix_fmt = 'yuv420p'  # Most common pixel format for H.264

# Write frames to video stream
for img in images:
    frame = av.VideoFrame.from_ndarray(img, format='bgr24')
    for packet in stream.encode(frame):
        output.mux(packet)

# Flush stream
for packet in stream.encode():
    output.mux(packet)
output.close() # Close the container
print("Video processing complete.")




# Plotting the radius evolution
print("\nPlotting the minEnclosingCircle evolution...")
plt.figure(figsize=(16, 9))
plt.plot(radii, '-o', label='Measured Radii')  # Plot original radii data

# Function for exponential decay fit
def exp_decay(x, a, b, c):
    return a * np.exp(-b * x) + c
    
# Function for inverse decay fit
def inverse_decay(x, a, b, c):
    return a / (x + b) + c  # 'b' shifts x to avoid division by zero

x_data = np.arange(len(radii))
y_data = np.array(radii)

# Fit the data to both models
try:
    popt_exp, pcov_exp = curve_fit(exp_decay, x_data, y_data, p0=[1, 0.01, 1])      # Try to fit the exp_decay with the initial guess [1, 0.01, 1]
    fitted_radii_exp = exp_decay(x_data, *popt_exp)
except RuntimeError as e:
    print("Exponential fit did not converge:", e)

try:
    popt_inv, pcov_inv = curve_fit(inverse_decay, x_data, y_data, p0=[1, 1, 1])     # Try to fit the inverse_decay with the initial guess [1, 1, 1]
    fitted_radii_inv = inverse_decay(x_data, *popt_inv)
except RuntimeError as e:
    print("Inverse fit did not converge:", e)

# Plotting
plt.figure(figsize=(16, 9))
plt.plot(radii, '-o', label='Measured Radii')
if 'fitted_radii_exp' in locals():
    plt.plot(x_data, fitted_radii_exp, 'r--', label=f'Exponential Decay Fit: a={popt_exp[0]:.2f}, b={popt_exp[1]:.2f}, c={popt_exp[2]:.2f}')
if 'fitted_radii_inv' in locals():
    plt.plot(x_data, fitted_radii_inv, 'g--', label=f'Inverse Decay Fit: a={popt_inv[0]:.2f}, b={popt_inv[1]:.2f}, c={popt_inv[2]:.2f}')
plt.xlabel('Frame')
plt.ylabel('Radius of Min Enclosing Circle')
plt.title('Evolution of Min Enclosing Circle Radius')
plt.legend()
plt.savefig("radius_evolution.png")
plt.close()


print("\nDone.")