import tkinter as tk

from core.pect import DataProcessor


class MeasurementListbox:
    def __init__(self, frame, measurements: list[DataProcessor]) -> None:
        self.measurements = measurements
        self.measurements_list = []
        self.measurement_choices = tk.StringVar(value=self.measurements_list)
        self.measurement_listbox = tk.Listbox(
            frame,
            listvariable=self.measurement_choices,
        )
        self.measurement_listbox.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def alternating_colorize(self):
        for i in range(len(self.measurements) - 1):
            if i % 2 == 0:
                self.measurement_listbox.itemconfigure(i + 1, background="#f0f0ff")
            else:
                self.measurement_listbox.itemconfigure(i + 1, background="#ffffff")

    def update_measurement_list(self):
        self.measurements_list.clear()

        for mst in self.measurements:
            self.measurements_list.append(mst.name)

        self.measurement_choices.set(self.measurements_list)
        self.alternating_colorize()

    def delete_measurement(self, idx: int):
        self.measurement_listbox.delete(idx)
        self.alternating_colorize()

    def size(self):
        return self.measurement_listbox.index("end")

    def  curselection(self):
        return self.measurement_listbox.curselection()[0]
