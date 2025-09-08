import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

def trimmed_fit(x, y, trim=0.2):
    """Return slope & intercept after trimming top/bottom fraction of data."""
    data = pd.DataFrame({"x": x, "y": y}).dropna()
    data = data.sort_values("x")
    n = len(data)
    lower = int(n * trim)
    upper = int(n * (1 - trim))
    trimmed = data.iloc[lower:upper]
    slope, intercept = np.polyfit(trimmed["x"], trimmed["y"], 1)
    return slope, intercept, trimmed

def analyze_vic_csv(filename):
    # ===== Specimen Geometry (mm) =====
    b = 26.09      # width [mm]
    h = 25.93      # thickness [mm]
    L = 304.8      # outer span [mm]
    a = 101.6      # load arm [mm]
    F = 667.2      # applied load [N]

    # ===== Section Properties =====
    I = (b * h**3) / 12.0
    y_max = h / 2.0
    M = F * a / 2.0

    # ===== Load Data =====
    df = pd.read_csv(filename)
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    y = df["y_c"] - df["y_c"].mean()
    exx = df["exx"]
    eyy = df["eyy"]
    sigma = (M * y) / I  # stress [MPa]

    # Separate regions
    mask_tension = y > 0
    mask_compression = y < 0

    # Fit with 30% trimmed regression
    ET, bT, tdat = trimmed_fit(exx[mask_tension], sigma[mask_tension], trim=0.3)
    EC, bC, cdat = trimmed_fit(exx[mask_compression], sigma[mask_compression], trim=0.3)

    # # Force moduli to be positive
    # ET = abs(ET)
    # EC = abs(EC)

    # Poisson’s ratio (trimmed)
    valid = (exx.abs() > 1e-6)
    nu_values = -eyy[valid] / exx[valid]
    nu_avg = nu_values.quantile(0.3, interpolation="nearest") \
           + nu_values.quantile(0.7, interpolation="nearest")
    nu_avg /= 2.0

    # ===== Print Results =====
    print("===== Four-Point Bending Analysis (Trimmed 30%) =====")
    print(f"Second moment I = {I:.3e} mm^4")
    print(f"Moment M = {M:.1f} N·mm")
    print(f"Max stress = {M*y_max/I:.2f} MPa")
    print()
    print(f"Tensile modulus ET = {ET:.2f} MPa")
    print(f"Compressive modulus EC = {EC:.2f} MPa")
    print(f"Average Poisson's ratio ν = {nu_avg:.3f}")
    print("=====================================================")

    # ===== Save results to CSV =====
    results = pd.DataFrame([{
        "I_mm4": I,
        "Moment_Nmm": M,
        "MaxStress_MPa": M*y_max/I,
        "ET_MPa": ET,
        "EC_MPa": EC,
        "PoissonRatio": nu_avg
    }])
    results.to_csv("4pt_moduli.csv", index=False)
    print("Results saved to 4pt_moduli.csv")

    # ===== Plot =====
    plt.figure(figsize=(8,6))
    plt.scatter(exx[mask_tension], sigma[mask_tension], s=8, c="lightblue", label="Tension (raw)")
    plt.scatter(exx[mask_compression], sigma[mask_compression], s=8, c="pink", label="Compression (raw)")

    # Fitted regions
    x_fit = np.linspace(exx.min(), exx.max(), 200)
    plt.plot(x_fit, ET*x_fit + bT, "b-", label=f"Tensile fit ET={ET:.2f} MPa")
    plt.plot(x_fit, EC*x_fit + bC, "r-", label=f"Comp. fit EC={EC:.2f} MPa")

    plt.xlabel("Strain εx")
    plt.ylabel("Stress σx [MPa]")
    plt.title("Trimmed Stress–Strain (30%) in Four-Point Bending")
    plt.legend()
    plt.grid(True)
    plt.ylim(-20, 20)  
    plt.tight_layout()

    # Make sure output folder exists
    outdir = "strain_lineplots"
    os.makedirs(outdir, exist_ok=True)

    # Save figure as PNG
    outfile = os.path.join(outdir, "stress_strain_trimmed.png")
    plt.savefig(outfile, dpi=300)
    plt.close()
    print(f"Stress–strain plot saved to {outfile}")

if __name__ == "__main__":
    filename = "4pt-00000002_0.csv"  # Change to your file
    analyze_vic_csv(filename)
