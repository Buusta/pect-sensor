import tkinter as tk
from tkinter import filedialog, ttk

import numpy as np
import pandas as pd

# Implement the default Matplotlib key bindings.
from matplotlib.backend_bases import key_press_handler
from matplotlib.backends._backend_tk import NavigationToolbar2Tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core import pec_sensor as pec
from core import pect

dispatch = lambda fn: root.after(0, fn)
sensor = pec.PECSensor(dispatch=dispatch)

root = tk.Tk()
root.wm_title("PECT-control")

# Top menu
menubar = tk.Menu(root)
root["menu"] = menubar

def exit():
    sensor.protocol.disconnect()
    root.destroy()

menu_ports = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(menu=menu_ports, label="Ports")

# menubar.add_cascade(menu=menu_test, label="Test")
# menu_test = tk.Menu(menubar, tearoff=0)
# menu_test.add_command(label="2+2", command=lambda: test())
# menu_test.add_command(label=";)")
# menu_test.add_command(label="Exit", command=lambda: exit())

# measure_settings_10 = pec.MeasurementSettings(10, 15, 15)
# measure_settings_100 = pec.MeasurementSettings(100, 15, 15)
# measure_settings_1000 = pec.MeasurementSettings(1000, 15, 15)
# menu_test.add_command(
#     label="Start Measure 1000",
#     command=lambda: sensor.measure(measure_settings_1000, set_mst_cache),
# )
# menu_test.add_command(
#     label="Start Measure 100",
#     command=lambda: sensor.measure(measure_settings_100, set_mst_cache),
# )
# menu_test.add_command(
#     label="Start Measure 10",
#     command=lambda: sensor.measure(measure_settings_10, set_mst_cache),
# )
# menu_test.add_command(label="Ping Sensor", command=lambda: sensor.ping())

# Connection
connection_label = tk.Label(root, text="Not Connected", font=("Arial", 10))
connection_label.pack(side=tk.TOP)

state_label = tk.Label(
    root,
    text="Wachten op connectie...",
    foreground="#B50000",
    font=("Arial", 18, "bold"),
)
state_label.pack(side=tk.TOP, pady=5)

# Disconnect button
def disconnect_button():
    if not sensor.protocol.serial == None:
        if sensor.protocol.serial.is_open == True:
            menu_ports.entryconfigure(
                "Disconnect",
                state='normal'
            )

accessable_ports = []

def not_connected():
    menu_ports.add_command(label='No port found', state="disabled", command=None)
    menu_ports.add_separator()
    menu_ports.add_command(label='Disconnect',
                        command= lambda: [sensor.protocol.disconnect(),
                                            connection_label.config(text=f"Disconnected"),
                                            menu_ports.entryconfigure(
                                                            "Disconnect",
                                                            state='disabled'
                                                            )],
                            state='disabled')

def port_connect():
    global accessable_ports
    current_ports = sensor.protocol.get_available_ports()
    
    root.after(1000, port_connect)
    if accessable_ports == current_ports:
        return

    if current_ports == []:
        not_connected()
    
    menu_ports.delete(0)
    for p in current_ports:
        menu_ports.add_command(label=f'{p}', command= lambda p=p: [sensor.protocol.connect(p.vid),
                                                                    connection_label.config(text=f"Connected via: {p}"),
                                                                    state_label.config(text="Wachten op meting..."),
                                                                    disconnect_button()])
            
    accessable_ports = current_ports
    
port_connect()

# Labels voor de gemiddelde waarde
thickness_label = tk.Label(root, text="Dikte in mm: ", font=("Arial", 14, "bold"))
thickness_label.pack(side=tk.TOP, pady=10)

# Matplotlib figure
fig = Figure(figsize=(7, 4))
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=root)

data = []

running = False
after_id = None

measurement_df = pd.DataFrame()
calibration_df = pd.DataFrame()


def set_mst_cache(df):
    global measurement_df
    measurement_df = df
    update_graph()


def set_cal_cache(df):
    global calibration_df
    calibration_df = df
    print("calibrated")


def update_graph():
    global data, after_id, measurement_df, calibration_df

    measurement_processor = pect.DataProcessor(measurement_df)
    calibration_processor = pect.DataProcessor(calibration_df)
    # if not running:
    #     return

    measurement_processor.get_residuals(calibration_processor)

    keuze = dropdown.get()

    ax.clear()

    ax.plot(
        measurement_processor.df["time_ms"],
        measurement_processor.df["normalized_data_residuals"],
    )

    #if keuze == "Residuals en Fit":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Residuals",
    #            color="red")
        #ax.plot(data_fit, label="Fit", color="blue")

    #elif keuze == "Residuals":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Residuals",
    #            color="red")

    #elif keuze == "Fit":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Fit",
    #            color="blue")

    #elif keuze == "Raw Hallsensor Data":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["mT"],
    #            label="Raw Hallsensor Data",
    #            color="green")

    ax.legend(loc="upper right")
    ax.set_title("Live metingen")
    ax.set_ylabel("Intensiteit (in mT)")
    ax.set_xlabel("Tijd (in milliseconden)")

    canvas.draw()

    measurement_processor.df.to_csv("measurement.csv")
    calibration_processor.df.to_csv("calibration.csv")

    average = np.mean(data)
    # state_label.config(text=f"{average:.3f}", foreground="#039903")

    # after_id = root.after(100, update_graph)


# Start knop
def start():
    measure_settings = pec.MeasurementSettings(msts.get(), 15, 15)
    sensor.measure(measure_settings, set_mst_cache)


# Stop knop
def stop():
    global running, after_id

    running = False

    if after_id is not None:
        root.after_cancel(after_id)
        after_id = None


def calibrate():
    measure_settings = pec.MeasurementSettings(msts.get(), 15, 15)
    sensor.measure(measure_settings, set_cal_cache)


# Knoppen
button_frame = tk.Frame(root)
button_frame.pack()

start_button = tk.Button(button_frame, text="Start", command=start)
start_button.pack(side=tk.LEFT, padx=5, pady=5)

calibrate_button = tk.Button(button_frame, text="Calibrate", command=calibrate)
calibrate_button.pack(side=tk.LEFT, padx=5, pady=5)


msts: tk.IntVar = tk.IntVar(value=100)


def set_msts(event=None):
    msts.get()


spinbox = tk.Spinbox(
    button_frame, width=4, to=1000, command=set_msts, textvariable=msts, increment = 10
)
spinbox.pack(side=tk.LEFT, padx=5, pady=5)
spinbox.bind("<Return>", set_msts)

# Dropdown menu om meetdata aan te passen
dropdown = ttk.Combobox(
    root,
    values=["Residuals en Fit", "Fit", "Residuals", "Raw Hallsensor Data"],
    state="readonly",
)

dropdown.current(0)
dropdown.pack(pady=10)

# pack_toolbar=False will make it easier to use a layout manager later on.
toolbar = NavigationToolbar2Tk(canvas, root, pack_toolbar=False)
toolbar.update()

canvas.mpl_connect("key_press_event", lambda event: print(f"you pressed {event.key}"))
canvas.mpl_connect("key_press_event", key_press_handler)

button_quit = tk.Button(master=root, text="Quit", command=lambda: exit())
button_quit.pack(side=tk.BOTTOM, pady=10)

toolbar.pack(side=tk.BOTTOM, fill=tk.X)
canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

root.mainloop()
