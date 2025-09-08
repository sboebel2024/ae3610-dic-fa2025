import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def fit_exx_y(filename):
    # Load CSV
    df = pd.read_csv(filename)
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # Extract strain and y-coordinate [mm]
    y = df['y_c']
    exx = df['exx']

    # Center y at specimen mid-height
    y_centered = y - y.mean()

    # Perform linear regression (fit exx vs y)
    kappa, b = np.polyfit(y_centered, exx, 1)

    print(f"Best linear fit for εx(y):")
    print(f"  Slope (κ)     = {kappa:.6e}")
    print(f"  Intercept (b) = {b:.6e}")

    # Plot data + fitted line
    plt.figure(figsize=(8,6))
    plt.scatter(y_centered, exx, s=10, c='blue', label='Data')
    plt.plot(y_centered, kappa*y_centered + b, 'r-', label=f'Fit: κ={kappa:.2e}, b={b:.2e}')
    plt.xlabel("y (mm, centered)")
    plt.ylabel("εx (strain)")
    plt.title("Linear Fit of εx vs. y")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # Change this filename to whichever VIC-2D CSV you want
    filename = "4pt-00000002_0.csv"
    fit_exx_y(filename)
