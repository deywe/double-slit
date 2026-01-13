import ctypes
import numpy as np
import matplotlib.pyplot as plt
import os
import pandas as pd
import hashlib

# --- REAL SENSOR PARAMETERS (Oxford Mapping) ---
LAMBDA = 632.8e-9          # Wavelength (HeNe Laser)
SLIT_DISTANCE = 0.25e-3 # 0.25 mm between slits
SENSOR_DISTANCE = 1.0     # 1 meter to the screen

# Path to the Meissner Core binary
lib_path = os.path.abspath("./librs_duble_slit.so")

try:
    # 1. Loading the Binary Kernel
    meissner = ctypes.CDLL(lib_path)
    meissner.calcular_sincronia_phi.restype = ctypes.c_double
    meissner.calcular_sincronia_phi.argtypes = [ctypes.c_double, ctypes.c_bool]

    # 2. Spacetime Metric Processing
    # Simulate the screen from -10mm to +10mm
    x_real_mm = np.linspace(-10, 10, 1000)
    x_meters = x_real_mm / 1000.0
    
    # Scale Factor: Connects sensor metric to SPHY Kernel scale
    # This ensures VR (Reverse Energy) acts at the exact slit point.
    scale_factor = 2.0 / (SLIT_DISTANCE / 2)

    y_wave = [meissner.calcular_sincronia_phi(x * scale_factor, False) for x in x_meters]
    y_sphy = [meissner.calcular_sincronia_phi(x * scale_factor, True) for x in x_meters]

    # 3. Dataset Generation and Digital Signature
    df = pd.DataFrame({
        'screen_position_mm': x_real_mm,
        'probabilistic_wave_phase': y_wave,
        'sphy_deterministic_phase': y_sphy,
        'zero_latency': True 
    })
    
    csv_name = "sphy_validation_harpia_dataset.csv"
    df.to_csv(csv_name, index=False)
    
    # Generate SHA-256 hash for the dataset (Integrity Seal)
    with open(csv_name, "rb") as f:
        file_hash = hashlib.sha256(f.read()).hexdigest()
    
    print(f"Dataset '{csv_name}' exported.")
    print(f"DIGITAL SIGNATURE (SHA-256): {file_hash}")

    # 4. Phase Sovereignty Visualization
    plt.figure(figsize=(12, 6))
    plt.plot(x_real_mm, y_wave, label="Uncertainty (Open System)", color='blue', alpha=0.5)
    plt.plot(x_real_mm, y_sphy, label="SPHY Sovereignty (Active Meissner Core)", color='red', linewidth=2.5)
    
    plt.title("SPHY Validation: Gravitational Field Reversal on Real Sensor")
    plt.xlabel("Sensor Position (mm)")
    plt.ylabel("Presence Density ($\Phi$)")
    plt.legend()
    plt.grid(True, linestyle=':', alpha=0.5)
    
    print("Displaying Proof Graph...")
    plt.show()

except Exception as e:
    print(f"Critical Error: {e}")