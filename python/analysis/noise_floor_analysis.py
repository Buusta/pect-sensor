from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from core import pect, pect_io

ROOT = Path(__file__).resolve().parent.parent.parent
PATH = ROOT / "msts" / "noise_msts.pect"

measurements: list[pect.DataProcessor] = pect_io.load_pect(PATH)

deviations: list[float] = []
names: list[str] = []

for measurement in measurements:
    if measurement.name != "calibration":
        std = np.std(measurement.df["mT"])
        deviations.append(std)
        names.append(measurement.name)

x = np.arange(len(deviations))


k = deviations[0]

xh = np.linspace(0, len(deviations) - 1, 500)
theoretical = k / np.sqrt(xh + 1)

plt.plot(x, deviations, marker="o", label="Gemeten")
plt.plot(xh, theoretical, linestyle="--", label=r"Theoretisch $1/\sqrt{N}$")
plt.legend()
plt.xticks(x, labels=names)
plt.grid(True)
plt.ylabel("Standaard deviatie $(mT)$")
plt.xlabel("Aantal metingen")
plt.title("Ruisvloer deviatie bij aantal metingen")
plt.savefig("ruisvloer_deviatie.png", dpi=150)
plt.show()
