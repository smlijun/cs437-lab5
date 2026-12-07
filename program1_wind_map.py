import csv
import math
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.colors as mcolors
import matplotlib.cm as cm


def load_gps(path):
    times, lats, lons = [], [], []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            times.append(float(row["time_s"]))
            lats.append(float(row["latitude"]))
            lons.append(float(row["longitude"]))
    return times, lats, lons


def plot_wind_map(lats, lons, step, title, out_path):
    fig, ax = plt.subplots(figsize=(6, 9))
    ax.plot(lons, lats, color="0.75", linewidth=1, zorder=1, label="GPS track")

    hours = step * 30 / 3600
    arrows = []
    for i in range(0, len(lats) - step, 2 * step):
        du = lons[i + step] - lons[i]
        dv = lats[i + step] - lats[i]
        dx_km = du * 111.32 * math.cos(math.radians(lats[i]))
        dy_km = dv * 110.57
        kmh = math.sqrt(dx_km ** 2 + dy_km ** 2) / hours
        arrows.append((lons[i], lats[i], lons[i + step], lats[i + step], kmh))

    speeds = [a[4] for a in arrows]
    norm = mcolors.Normalize(vmin=min(speeds), vmax=max(speeds))
    cmap = matplotlib.colormaps["viridis"]

    for x0, y0, x1, y1, kmh in arrows:
        arrow = mpatches.FancyArrowPatch(
            (x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=16,
            linewidth=3.5, shrinkA=0, shrinkB=0, color=cmap(norm(kmh)), zorder=3)
        ax.add_patch(arrow)

    ax.plot(lons[0], lats[0], "o", color="tab:green", markersize=9, zorder=4, label="Launch")
    ax.plot(lons[-1], lats[-1], "s", color="tab:red", markersize=9, zorder=4, label="Last fix")

    sm = cm.ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    fig.colorbar(sm, ax=ax, shrink=0.8, label="Ground speed (km/h)")

    ax.set_xlabel("Longitude (deg)")
    ax.set_ylabel("Latitude (deg)")
    ax.set_title(title)
    ax.set_aspect(1 / math.cos(math.radians(sum(lats) / len(lats))))
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="lower right", fontsize=8)
    ax.margins(0.08)

    plt.savefig(out_path, dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    times, lats, lons = load_gps("gps_data.csv")
    plot_wind_map(lats, lons, step=10, title="Wind Direction Map", out_path="wind_map.png")


if __name__ == "__main__":
    main()
