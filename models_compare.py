import math
import numpy as np
import matplotlib.pyplot as plt
from program2_predict import load_gps

RUNOUT = 10800


def dist_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def poly_model(deg):
    def predict(t, lat, lon, t_query):
        return (np.polyval(np.polyfit(t, lat, deg), t_query),
                np.polyval(np.polyfit(t, lon, deg), t_query))
    return predict


def dead_reckoning(t, lat, lon, t_query, window=1800):
    m = t >= t[-1] - window
    v_lat = np.polyfit(t[m], lat[m], 1)[0]
    v_lon = np.polyfit(t[m], lon[m], 1)[0]
    dt = t_query - t[-1]
    return lat[-1] + v_lat * dt, lon[-1] + v_lon * dt


def kalman(t, lat, lon, t_query, q=1e-11, r=1e-6):
    result = []
    for z in (lat, lon):
        x = np.array([z[0], 0.0])
        P = np.eye(2)
        H = np.array([[1.0, 0.0]])
        for k in range(1, len(t)):
            dt = t[k] - t[k - 1]
            F = np.array([[1, dt], [0, 1]])
            Q = q * np.array([[dt ** 3 / 3, dt ** 2 / 2], [dt ** 2 / 2, dt]])
            x = F @ x
            P = F @ P @ F.T + Q
            K = P @ H.T / (H @ P @ H.T + r)
            x = x + (K * (z[k] - H @ x)).ravel()
            P = (np.eye(2) - K @ H) @ P
        result.append(x[0] + x[1] * (t_query - t[-1]))
    return tuple(result)


MODELS = {
    "M1 linear fit": poly_model(1),
    "M2 quadratic fit (Program 2)": poly_model(2),
    "M3 cubic fit": poly_model(3),
    "M4 dead reckoning": dead_reckoning,
    "M5 Kalman filter": kalman,
}


def main():
    t, lat, lon = load_gps("gps_data.csv")
    gap = RUNOUT - t[-1]
    results = []

    for name, model in MODELS.items():
        m = t <= t[-1] - gap
        p = model(t[m], lat[m], lon[m], t[-1])
        err_a = dist_km(p[0], p[1], lat[-1], lon[-1])

        errs = []
        for cut in [3000, 3600, 4200, 4800]:
            m = t <= cut
            j = np.argmin(abs(t - (cut + 1800)))
            p = model(t[m], lat[m], lon[m], t[j])
            errs.append(dist_km(p[0], p[1], lat[j], lon[j]))
        err_b = np.mean(errs)

        final = model(t, lat, lon, RUNOUT)
        results.append((name, final))
        print(f"{name:30s} (a) {err_a:5.1f} km  (b) {err_b:5.1f} km  "
              f"t=10800: ({final[0]:.4f}, {final[1]:.4f})")

    fig, ax = plt.subplots(figsize=(6, 8))
    ax.plot(lon, lat, color="0.4", lw=2, label="GPS track (0-7170 s)")
    for (name, final), mk in zip(results, ["o", "*", "^", "s", "D"]):
        ax.plot([lon[-1], final[1]], [lat[-1], final[0]], ":", color="0.6")
        ax.plot(final[1], final[0], mk, markersize=11 if mk == "*" else 8, label=name)
    ax.set_xlabel("Longitude (deg)")
    ax.set_ylabel("Latitude (deg)")
    ax.set_title("Predicted fall-down location at t = 10800 s")
    ax.set_aspect(1 / math.cos(math.radians(41)))
    ax.grid(True, ls="--", alpha=0.5)
    ax.margins(x=0.25, y=0.05)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.08))
    plt.savefig("models_compare.png", dpi=200, bbox_inches="tight")


if __name__ == "__main__":
    main()
