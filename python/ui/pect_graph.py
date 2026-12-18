import tkinter as tk

import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core.pect import DataProcessor


class Graph:
    def __init__(
        self, graph_master, dropdown_var: StringVar, figsize=(7, 4), pos=111
    ) -> None:
        self.fig = Figure(figsize=figsize)
        self.ax = self.fig.add_subplot(pos)
        self.canvas: FigureCanvasTkAgg = FigureCanvasTkAgg(
            self.fig, master=graph_master
        )
        self.dropdown_var = dropdown_var

    def clear_graph(self):
        self.ax.clear()
        self.canvas.draw()

    def update_graph(self, measurement: DataProcessor):
        self.ax.clear()

        choice = self.dropdown_var.get()

        match choice:
            case "Residuals":
                if not "normalized_data_residuals" in measurement.df:
                    return
                self.ax.plot(
                    measurement.df["time_ms"],
                    measurement.df["normalized_data_residuals"],
                    label="Residuals",
                    color="red",
                )

            case "Residuals en Fit":
                if not "normalized_data_residuals" in measurement.df:
                    return
                self.ax.plot(
                    measurement.df["time_ms"],
                    measurement.df["normalized_data_residuals"],
                    label="Residuals",
                    color="red",
                )

            case "Fit":
                if not "normalized_data_residuals" in measurement.df:
                    return
                self.ax.plot(
                    measurement.df["time_ms"],
                    measurement.df["normalized_data_residuals"],
                    label="Fit",
                    color="blue",
                )

            case "Raw Hallsensor Data":
                self.ax.plot(
                    measurement.df["time_ms"],
                    measurement.df["mT"],
                    label="Raw Hallsensor Data",
                    color="green",
                )

            case _:
                self.ax.plot(
                    measurement.df["time_ms"],
                    measurement.df["mT"],
                )

        self.ax.set_title("Live metingen")
        self.ax.set_ylabel("Intensiteit (in mT)")
        self.ax.set_xlabel("Tijd (in milliseconden)")

        self.canvas.draw()
