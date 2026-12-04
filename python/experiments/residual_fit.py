import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import curve_fit

from core import pect

fit_start, fit_end = (15.3, 24.0)

def exp_fit(t, tau1, k1, tau2, k2):
    exp1 = k1 * np.exp(-t / tau1)
    exp2 = k2 * np.exp(-t / tau2)
    return exp1 + exp2

for i in range(10):
    df = pect.read_mst(f"deviation_tests/sample_1/t5mm_{i + 1}.csv")
    processor = pect.DataProcessor(df)

    mask = (processor.df["time_ms"] >= fit_start) & (processor.df["time_ms"] <= fit_end)

    t = processor.df["time_ms"][mask] - fit_start
    y = processor.df["residuals"][mask]

    p0 = [0.3, 0.1, 3.0, 0.05]
    lower_bounds = [1e-3, 1e-3, 1e-3, 1e-3]
    upper_bounds = [3.0, 1000.0, 10.0, 500.0]

    popt, pcov = curve_fit(exp_fit, t, y, p0=p0, bounds=[lower_bounds, upper_bounds] ,maxfev=10000)

    print(f"tau 1: {popt[0]}, tau 2: {popt[2]}")

    res = np.sum(np.abs(y - exp_fit(t, *popt)))
    print(res)

    if i == 0:
        t_fine = np.linspace(t.min(), t.max(), 500)

        plt.figure()
        plt.plot(t + fit_start, y, ".", label="data")
        plt.plot(t_fine + fit_start, exp_fit(t_fine, *popt), "-", label="fit")
        plt.plot(t_fine + fit_start, popt[1] * np.exp(-t_fine / popt[0]), "--", label=f"fast (tau={popt[0]:.2f} ms)")
        plt.plot(t_fine + fit_start, popt[3] * np.exp(-t_fine / popt[2]), "--", label=f"slow (tau={popt[2]:.2f} ms)")
        plt.xlabel("time (ms)")
        plt.ylabel("residuals")
        plt.title(f"d{i + 2}mm")
        plt.legend()
        plt.show()
#
#     tau, k = popt
#     taus.append(tau)

    # if i+1 <= 1:
    #     ye = exp_fit(t, tau, k)
    #     plt.plot(t, y, label=f"tau: {tau:.2f}, k: {k:.2f}")
    #     plt.plot(t, ye, label=f"d5mm_{i+1}")
#
#
#
# for i in range(len(taus)):
#     tau = taus[i]
#     print(f"measurement {i+1}:", round(tau, 3))
#
# print("\n")
# print("mean:", np.mean(taus))
# print("standard deviation:", np.std(taus))

# plt.grid(True)
# plt.legend()
# plt.show()
