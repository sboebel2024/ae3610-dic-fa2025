import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def robust_fit_exx_y(filename, threshold=0.05):
    # Load CSV
    df = pd.read_csv(filename)
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # Extract strain and y-coordinate [mm]
    y = df['y_c']
    exx = df['exx']

    # Center y at specimen mid-height
    y_centered = y - y.mean()
    data = pd.DataFrame({"y": y_centered, "exx": exx}).dropna()

    # ---------- First pass (all data) ----------
    kappa0, b0 = np.polyfit(data["y"], data["exx"], 1)
    fit0 = kappa0 * data["y"] + b0
    residuals = data["exx"] - fit0

    # Normalize residuals using MAD
    mad = np.median(np.abs(residuals - np.median(residuals)))
    norm_resid = np.abs(residuals) / (mad if mad > 0 else 1e-12)

    # Mask: keep only points with normalized residual < threshold*max
    cutoff = threshold * np.max(norm_resid)
    mask = norm_resid < cutoff
    cleaned = data[mask]

    # ---------- Second pass (cleaned data) ----------
    kappa, b = np.polyfit(cleaned["y"], cleaned["exx"], 1)

    # ---------- Print results ----------
    print("===== Two-Pass Robust Linear Fit =====")
    print(f" First pass: κ={kappa0:.6e}, b={b0:.6e}")
    print(f" Second pass (final): κ={kappa:.6e}, b={b:.6e}")
    print(f" Data kept: {len(cleaned)} / {len(data)} points")
    print("======================================")

    # ---------- Plot ----------
    plt.figure(figsize=(8,6))
    plt.scatter(data["y"], data["exx"], s=6, c="lightgray", label="Raw data")
    plt.scatter(cleaned["y"], cleaned["exx"], s=8, c="blue", label="Filtered data")
    plt.plot(data["y"], kappa0*data["y"]+b0, "g--", lw=1, label="First fit")
    plt.plot(cleaned["y"], kappa*cleaned["y"]+b, "r-", lw=2, label="Final fit")
    plt.xlabel("y (mm, centered)")
    plt.ylabel("εx (strain)")
    plt.title("Two-Pass Robust Linear Fit of εx vs. y")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

    return kappa, b

if __name__ == "__main__":
    filename = "4pt-00000002_0.csv"  # Change to your file
    kappa, b = robust_fit_exx_y(filename)
