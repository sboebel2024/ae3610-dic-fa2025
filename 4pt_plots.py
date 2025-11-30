import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from mpl_toolkits.axes_grid1 import make_axes_locatable

def plot_strain_maps(filename):
    # Load CSV
    df = pd.read_csv(filename)

    # Clean up column names
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # Real-world coordinates from VIC-2D
    x = df['x_c']
    y = df['y_c']

    mask = (y >= -0.9) & (y <= -0.3)

    # Strain components
    exx = df['exx']
    eyy = df['eyy']
    exy = df['exy']

    # Fix issues at border of beam
    x = x[mask]
    y = y[mask]
    exx = exx[mask]
    eyy = eyy[mask]
    exy = exy[mask]

    # Only the requested fields
    strain_fields = {
        "εxx (Axial strain)": exx,
        "εyy (Transverse strain)": eyy,
        "γxy (Shear strain)": exy
    }

    # Create output folder
    outdir = "strain_plots"
    os.makedirs(outdir, exist_ok=True)

    # Plot each strain component
    for name, values in strain_fields.items():
        fig, ax = plt.subplots(figsize=(8, 6))

        # False-color scatter plot
        sc = ax.scatter(x, y, c=values, cmap="jet", s=10)
        ax.set_xlabel("x [mm]")
        ax.set_ylabel("y [mm]")
        ax.set_title(f"{name}, Four Point Bending Test")
        ax.set_aspect("equal", adjustable="box")

        # Colorbar matched to plot height
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="5%", pad=0.1)
        cbar = fig.colorbar(sc, cax=cax)
        cbar.set_label(f"{name} [mm]")

        fig.tight_layout()

        # Save figure
        outfile = os.path.join(outdir, f"{name.replace(' ', '_')}.png")
        plt.savefig(outfile, dpi=300)
        plt.close(fig)
        print(f"Saved: {outfile}")

if __name__ == "__main__":
    filename = "final_project/Final Project/90/raw_data/90deg-00000005_0.csv"   # change to your CSV file
    plot_strain_maps(filename)
