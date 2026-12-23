import matplotlib.pyplot as plt
import numpy as np
from scipy import integrate, interpolate, optimize


def main() -> None:
    hours_raw = np.arange(0, 24, dtype=float)
    temps_raw = np.array([
        18.0, np.nan, 17.2, 16.8, np.nan, 17.5,
        19.0, 20.8, np.nan, 23.5, 25.2, 26.8,
        np.nan, 28.1, 27.4, np.nan, 25.0, 23.2,
        21.8, np.nan, 20.1, 19.3, np.nan, 18.4,
    ])

    mask = ~np.isnan(temps_raw)
    cs = interpolate.CubicSpline(hours_raw[mask], temps_raw[mask])

    hours_fine = np.linspace(0, 23, 240)
    temps_fine = cs(hours_fine)

    res_min = optimize.minimize_scalar(lambda h: float(cs(h)), bounds=(0, 23), method="bounded")
    res_max = optimize.minimize_scalar(lambda h: float(-cs(h)), bounds=(0, 23), method="bounded")

    t_min_h, t_min_val = float(res_min.x), float(cs(res_min.x))
    t_max_h, t_max_val = float(res_max.x), float(-res_max.fun)

    avg_temp = float(integrate.quad(lambda h: float(cs(h)), 0, 23)[0] / 23.0)

    threshold = 22.0
    crossings = []
    for a, b in zip(hours_fine[:-1], hours_fine[1:]):
        fa, fb = float(cs(a)) - threshold, float(cs(b)) - threshold
        if fa == 0 or (fa * fb < 0):
            root = optimize.root_scalar(lambda h: float(cs(h)) - threshold, bracket=[a, b], method="brentq")
            if root.converged:
                crossings.append(float(root.root))

    print(f"Мин. температура: {t_min_val:.2f}°C в {t_min_h:.2f} ч")
    print(f"Макс. температура: {t_max_val:.2f}°C в {t_max_h:.2f} ч")
    print(f"Средняя температура: {avg_temp:.2f}°C")
    print("Пересечения 22°C (часы):", [round(c, 2) for c in crossings])

    plt.figure(figsize=(10, 5))
    plt.plot(hours_fine, temps_fine, label="Интерполяция (CubicSpline)", linewidth=2)
    plt.scatter(hours_raw[mask], temps_raw[mask], color="black", zorder=5, label="Исходные данные")
    plt.scatter([t_min_h], [t_min_val], color="blue", s=80, zorder=6, label="Минимум")
    plt.scatter([t_max_h], [t_max_val], color="red", s=80, zorder=6, label="Максимум")
    plt.axhline(threshold, color="green", linestyle="--", label="Норма (22°C)")
    plt.title("Температура в теплице за сутки")
    plt.xlabel("Время, ч")
    plt.ylabel("Температура, °C")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig("part3_scipy/sensor_report.png", dpi=150)
    print("График сохранён в part3_scipy/sensor_report.png")


if __name__ == "__main__":
    main()