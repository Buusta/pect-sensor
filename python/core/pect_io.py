import io
import json
import zipfile

import pandas as pd

from core.pect import DataProcessor

FORMAT = "pect"
VERSION = 1
ATTRS = ["ceil", "floor", "noise_stdev", "ceil_normalized"]


def save_pect(path: str, processors: list[DataProcessor]) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "manifest.json",
            json.dumps(
                {"format": FORMAT, "version": VERSION, "count": len(processors)}
            ),
        )
        for i, p in enumerate(processors):
            meta = {a: float(getattr(p, a)) for a in ATTRS}
            meta["name"] = getattr(p, "name", "")
            z.writestr(f"{i}/meta.json", json.dumps(meta, indent=2))
            z.writestr(f"{i}/data.csv", p.df.to_csv(index=False))


def load_pect(path: str) -> list[DataProcessor]:
    out = []
    with zipfile.ZipFile(path) as z:
        m = json.loads(z.read("manifest.json"))
        if m.get("format") != FORMAT:
            raise ValueError("not a .pect file")
        if m["version"] > VERSION:
            raise ValueError("file is from a newer version")
        for i in range(m["count"]):
            meta = json.loads(z.read(f"{i}/meta.json"))
            p = DataProcessor.__new__(DataProcessor)  # skip __init__: no reprocessing
            p.df = pd.read_csv(io.BytesIO(z.read(f"{i}/data.csv")))
            p.name = meta.pop("name")
            for a, v in meta.items():
                setattr(p, a, v)
            out.append(p)
    return out
