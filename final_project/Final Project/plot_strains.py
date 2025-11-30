import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Root directory for project
ROOT = r"C:\ae3610\dic\final_project\Final Project"

# Folders to include (each becomes one line on the plot)
BAR_SETS = {
    "45°": os.path.join(ROOT, "45", "raw_data"),
    "60°": os.path.join(ROOT, "60", "raw_data"),
    "90°": os.path.join(ROOT, "90", "raw_data"),
    "no_cut": os.path.join(ROOT, "no_cut final", "raw_data"),
}

def avg_strain_from_csv(filename, x_limit=0.25):
    """Return average exx for region x < x_limit."""
    df = pd.read_csv(filename)

    df.columns = (
        df.columns
        .str.replace('"', '')    # remove quotes
        .str.strip()              # remove spaces
    )

    print("Columns:", df.columns.tolist())

    # If strain columns are missing → skip this file
    required = {"exy", "x_c"}
    if not required.issubset(df.columns):
        print(f"Skipping (no strain fields): {filename}")
        return None
    
    

    
    df.columns = [c.strip().replace('"', '') for c in df.columns]

    # Filter region
    # df_roi = df[df["x_c"] < x_limit]
    df_roi = df[(df["x_c"] >= 0) & (df["x_c"] <= 0.5) & (df["y_c"] <= -0.5) & (df["y_c"] >= -0.8)]


    return df_roi["exy"].abs().mean()    # <- change to eyy/exy if preferred

def process_series(folder):
    csvs = [f for f in os.listdir(folder) if f.endswith(".csv")]
    csvs.sort()  # ensures correct frame order

    # Skip first file, limit to 5
    csvs = csvs[1:6]

    averages = []
    for f in csvs:
        filepath = os.path.join(folder, f)
        avg = avg_strain_from_csv(filepath)
        if avg is not None:       # skip bad/no-strain CSVs
            averages.append(avg)

    return np.array(averages)

def main():
    plt.figure(figsize=(10, 6))

    # Black/white mapping for markers and dotted styles
    markers = ["o", "s", "D", "^"]
    line_styles = [
        "--",          # dashed
        "-.",          # dash-dot
        ":",           # dotted
        (0, (3, 5, 1, 5))  # custom dot pattern
    ]

    for idx, (label, path) in enumerate(BAR_SETS.items()):
        print(f"Processing series: {label}")

        if not os.path.exists(path):
            print(f"Warning: Missing directory {path}")
            continue

        series = process_series(path)
        cycles = np.arange(len(series))   # Cycles: 0,1,2,3,4

        # Pick marker + line style for this series
        marker = markers[idx % len(markers)]
        linestyle = line_styles[idx % len(line_styles)]

        # ---- Plot data points (black markers only) ----
        plt.scatter(
            cycles, series,
            marker=marker,
            color="black",
            label=f"{label} data"
        )

        # ---- Fit line ----
        if len(series) > 1:
            m, b = np.polyfit(cycles, series, 1)
            best_fit = m * cycles + b

            # ---- Plot dotted best-fit line (black) ----
            plt.plot(
                cycles, best_fit,
                linestyle=linestyle,
                color="black",
                linewidth=1.5,
                label=f"{label} fit: y = {m:.3e}·x + {b:.3e}"
            )

    plt.xlabel("Cycle")
    plt.ylabel("Average εxx Magnitude")
    plt.title("Average Strain vs Cycle for All Bars")

    # Force integer ticks
    plt.xticks(np.arange(len(cycles)))

    # No grid (clean look)
    # plt.grid(True)

    plt.legend()
    plt.tight_layout()

    plt.savefig("all_bar_avg_strains_bw.png", dpi=300)
    print("Saved plot: all_bar_avg_strains_bw.png")



if __name__ == "__main__":
    main()
