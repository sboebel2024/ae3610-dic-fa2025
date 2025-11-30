import numpy as np
import matplotlib.pyplot as plt

# -------------------------
# Hardcoded "curvature" data
# -------------------------
deg90 = np.array([0.00187065350767107, 0.00117751966491823, 0.0016708361760661, 0.0013622243211892, 0.00155530010583328])
deg60 = np.array([0.00541803949221349, 0.00488683524861465, 0.00685576463670399, 0.00731973972536153, 0.00180645597913755])
deg45 = np.array([0.0118266419052611, 0.0120897695556036, 0.0122757504521369, 0.0119507672749981, 0.00377422449805531])
control = np.array([0.0040043200364082, 0.00532962221568504, 0.00467607565128783, 0.00585427939796956, 0.00475825447733677])

DATASETS = {
    "45°": deg45,
    "60°": deg60,
    "90°": deg90,
    "control": control
}

# Line/marker styles
markers = ["o", "s", "D", "^"]
line_styles = [
    "--",
    "-.",
    ":",
    (0, (3, 5, 1, 5))
]

def find_plastic_region(series):
    """
    Return the cycle index where slope switches from positive → negative.
    If none found, returns None.
    """
    slopes = np.diff(series)  # Δy between cycles
    for i in range(1, len(slopes)):
        if slopes[i-1] > 0 and slopes[i] < 0:
            return i + 0  # plastic begins at cycle i
    return None


manual_pr = {
    "45°": 3,
    "60°": 3,
    "90°": None,
    "control": None
}

def main():
    plt.figure(figsize=(10, 6))

    for idx, (label, series) in enumerate(DATASETS.items()):
        cycles = np.arange(len(series))  # 0–4

        marker = markers[idx]
        linestyle = line_styles[idx]

        pr_index = manual_pr[label]


        # ---- Plot raw data points ----
        plt.scatter(
            cycles, series,
            marker=marker,
            color="black",
            label=f"{label} data"
        )

        # ---- Plot connecting line (no best-fit) ----
        plt.plot(
            cycles, series,
            linestyle=linestyle,
            color="black"
        )

    
        if pr_index is not None:
            plt.annotate(
                "plastic region beginning",
                (cycles[pr_index], series[pr_index]),
                textcoords="offset points",
                xytext=(-10, -25),
                ha='right',
                color="black",
                fontsize=9,
                arrowprops=dict(arrowstyle="->", color="black")
            )

    plt.xlabel("Cycle")
    plt.ylabel("Curvature Magnitude")
    plt.title("Average Curvature vs Cycle for All Bars, Left of Crack")

    plt.xticks(np.arange(5))
    plt.tight_layout()
    plt.legend()

    plt.savefig("all_bar_curvatures_plastic_bw.png", dpi=300)
    print("Saved plot: all_bar_curvatures_plastic_bw.png")

if __name__ == "__main__":
    main()
