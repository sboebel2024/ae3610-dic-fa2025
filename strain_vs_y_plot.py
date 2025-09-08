import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def plot_strain_vs_y(filename):
    # Load CSV
    df = pd.read_csv(filename)
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # Coordinates and strains
    x = df['x_c']
    y = df['y_c']
    exx = df['exx']   # axial strain
    eyy = df['eyy']   # transverse strain

    # Three axial (x) locations to sample
    x_positions = [-25, -9, 6]   # left, center, right
    tol = 0.5  # tolerance window in mm

    # Parameters for averaging
    n_bins = 50   # number of y-bins for smoothing

    # Create output folder
    outdir = "strain_lineplots"
    os.makedirs(outdir, exist_ok=True)

    # --- εxx (axial strain) ---
    plt.figure(figsize=(8,6))
    for x_target in x_positions:
        mask = (x >= x_target - tol) & (x <= x_target + tol)
        y_sel = y[mask]
        exx_sel = exx[mask]

        # Bin along y and average
        bins = np.linspace(y_sel.min(), y_sel.max(), n_bins)
        y_bin = 0.5 * (bins[1:] + bins[:-1])
        exx_bin = [exx_sel[(y_sel >= bins[i]) & (y_sel < bins[i+1])].mean()
                   for i in range(len(bins)-1)]

        plt.plot(y_bin, exx_bin, '-', linewidth=2, label=f"x ≈ {x_target} mm")

    plt.xlabel("y [mm]")
    plt.ylabel("εxx (Axial strain)")
    plt.title("Axial strain εxx vs y at selected x locations")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "exx_vs_y.png"), dpi=300)
    plt.close()

    # --- εyy (transverse strain) ---
    plt.figure(figsize=(8,6))
    for x_target in x_positions:
        mask = (x >= x_target - tol) & (x <= x_target + tol)
        y_sel = y[mask]
        eyy_sel = eyy[mask]

        # Bin along y and average
        bins = np.linspace(y_sel.min(), y_sel.max(), n_bins)
        y_bin = 0.5 * (bins[1:] + bins[:-1])
        eyy_bin = [eyy_sel[(y_sel >= bins[i]) & (y_sel < bins[i+1])].mean()
                   for i in range(len(bins)-1)]

        plt.plot(y_bin, eyy_bin, '-', linewidth=2, label=f"x ≈ {x_target} mm")

    plt.xlabel("y [mm]")
    plt.ylabel("εyy (Transverse strain)")
    plt.title("Transverse strain εyy vs y at selected x locations")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "eyy_vs_y.png"), dpi=300)
    plt.close()

    # --- εyy / εxx ratio along center line (x ≈ -9 mm) ---
    x_center = -9
    mask = (x >= x_center - tol) & (x <= x_center + tol)
    y_sel = y[mask]
    exx_sel = exx[mask]
    eyy_sel = eyy[mask]

    # Avoid division by zero
    ratio = eyy_sel / np.where(exx_sel == 0, np.nan, exx_sel)

    # Bin along y and average
    bins = np.linspace(y_sel.min(), y_sel.max(), n_bins)
    y_bin = 0.5 * (bins[1:] + bins[:-1])
    ratio_bin = [ratio[(y_sel >= bins[i]) & (y_sel < bins[i+1])].mean()
                 for i in range(len(bins)-1)]

    plt.figure(figsize=(8,6))
    plt.plot(y_bin, ratio_bin, '-', linewidth=2, color='green')
    plt.xlabel("y [mm]")
    plt.ylabel("εyy / εxx")
    plt.title(f"Strain ratio εyy/εxx vs y at x ≈ {x_center} mm")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(outdir, "strain_ratio_vs_y.png"), dpi=300)
    plt.close()

    print(f"Saved all line plots in {outdir}")

if __name__ == "__main__":
    filename = "4pt-00000002_0.csv"   # change to your actual CSV
    plot_strain_vs_y(filename)
