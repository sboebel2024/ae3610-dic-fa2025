import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def openhole_analysis(csv_strain, csv_moduli):
    # ===== Load modulus from 4pt_moduli.csv =====
    props = pd.read_csv(csv_moduli).iloc[0]
    E = props["ET_MPa"]   # use tensile modulus
    nu = props["PoissonRatio"]

    print(f"Using E = {E:.2f} MPa, ν = {nu:.3f}")

    # ===== Load Open Hole CSV =====
    df = pd.read_csv(csv_strain)
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # ===== Hole geometry =====
    x0, y0 = -5.96, 2.11   # hole center [mm]
    r_hole = 3.51          # from your measurement
    r_mask = r_hole * 1.1  # add 10% buffer

    # ===== Shift coords to hole-centered system =====
    x_shift = df["x_c"] - x0
    y_shift = df["y_c"] - y0
    exx = df["exx"]
    eyy = df["eyy"]
    exy = df["exy"]

    # ===== Mask out the hole =====
    r = np.sqrt(x_shift**2 + y_shift**2)
    mask = r >= r_mask
    x = x_shift[mask]
    y = y_shift[mask]
    exx = exx[mask]
    eyy = eyy[mask]
    exy = exy[mask]

    # ===== Stress (plane stress) =====
    sigma_x = (E/(1-nu**2))*(exx + nu*eyy)
    sigma_y = (E/(1-nu**2))*(eyy + nu*exx)
    sigma_xy = (E/(2*(1+nu)))*exy

    # ===== Polar transform =====
    theta = np.arctan2(y, x)
    sigma_rr = sigma_x*np.cos(theta)**2 + sigma_y*np.sin(theta)**2 + 2*sigma_xy*np.sin(theta)*np.cos(theta)
    sigma_tt = sigma_x*np.sin(theta)**2 + sigma_y*np.cos(theta)**2 - 2*sigma_xy*np.sin(theta)*np.cos(theta)

    # ===== Output folder =====
    outdir = "openhole_results"
    os.makedirs(outdir, exist_ok=True)

    # ===== Helper for plotting/saving =====
    def plot_field(values, title, fname, cmap="jet"):
        plt.figure(figsize=(8,6))
        sc = plt.scatter(x, y, c=values, cmap=cmap, s=10)
        plt.colorbar(sc, label=title)
        plt.xlabel("x (mm)")
        plt.ylabel("y (mm)")
        plt.gca().set_aspect("equal", adjustable="box")
        plt.title(title)
        plt.tight_layout()
        plt.savefig(os.path.join(outdir, fname), dpi=300)
        plt.show()
        print(f"Saved: {fname}")

    # 1. Strain fields
    plot_field(exx, "Axial strain εx", "strain_exx.png")
    plot_field(eyy, "Transverse strain εy", "strain_eyy.png")

    # 2. Stress fields
    plot_field(sigma_x, "Axial stress σx [MPa]", "stress_sigma_x.png")
    plot_field(sigma_y, "Transverse stress σy [MPa]", "stress_sigma_y.png")

    # 3. Polar stress fields
    plot_field(sigma_rr, "Radial stress σrr [MPa]", "stress_sigma_rr.png")
    plot_field(sigma_tt, "Tangential stress σθθ [MPa]", "stress_sigma_tt.png")

        # 4. Tangential stress along vertical line (x≈x0, mask out hole center ±r_hole)
    # mask_line = (np.abs(x) < 0.5) & (np.abs(y) > r_hole)   # vertical line, exclude inside hole
    # ys = y[mask_line].to_numpy()
    # stt_line = sigma_tt[mask_line].to_numpy()

    # # Bin by y for smoothing
    # bin_size = 0.5  # mm
    # bins = np.arange(ys.min(), ys.max() + bin_size, bin_size)
    # bin_idx = np.digitize(ys, bins)
    # bin_means = [stt_line[bin_idx == i].mean() for i in range(1, len(bins))]

    # plt.figure(figsize=(8,6))
    # plt.plot(bins[:-1], bin_means, color="blue", linewidth=2)
    # plt.xlabel("y (mm)")
    # plt.ylabel("Tangential stress σθθ [MPa]")
    # plt.title("Tangential stress along vertical line through hole center")
    # plt.grid(True)
    # plt.tight_layout()
    # fname = "sigma_tt_line.png"
    # plt.savefig(os.path.join(outdir, fname), dpi=300)
    # plt.show()
    # print(f"Saved: {fname}")


    # # 5. Normalized tangential stress vs angle (near hole edge, binned)
    # r = np.sqrt(x**2 + y**2)
    # rmin = r.min()
    # mask_edge = (r < rmin + 2.0)  # near hole edge
    # sigma_inf = np.median(sigma_tt[r > (rmin + 10)])  # far-field stress

    # angles = (theta[mask_edge]*180/np.pi).to_numpy()
    # norm_stt = (sigma_tt[mask_edge]/sigma_inf).to_numpy()

    # Bin by angle for smoothing
    # bin_size = 5  # degrees
    # bins = np.arange(-180, 181, bin_size)
    # bin_idx = np.digitize(angles, bins)
    # bin_means = [norm_stt[bin_idx == i].mean() for i in range(1, len(bins))]

    # plt.figure(figsize=(8,6))
    # plt.plot(bins[:-1], bin_means, color="red", linewidth=2)
    # plt.xlabel("Angle θ (degrees)")
    # plt.ylabel("σθθ / σ∞ (normalized)")
    # plt.title("Normalized tangential stress around hole edge")
    # plt.grid(True)
    # plt.tight_layout()
    # fname = "sigma_tt_normalized_angle.png"
    # plt.savefig(os.path.join(outdir, fname), dpi=300)
    # plt.show()
    # print(f"Saved: {fname}")




if __name__ == "__main__":
    csv_strain = "final_project/Final Project/45/raw_data/45deg-00000002_0.csv"
    csv_moduli = "4pt_moduli.csv"
    openhole_analysis(csv_strain, csv_moduli)
