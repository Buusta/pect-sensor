import tkinter as tk
from tkinter import filedialog, ttk

import numpy as np
import pandas as pd

# Implement the default Matplotlib key bindings.
from matplotlib.backend_bases import key_press_handler
from matplotlib.backends._backend_tk import NavigationToolbar2Tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from serial.tools.list_ports_common import ListPortInfo

from core import pec_sensor as pec
from core import pect, pect_io

dispatch = lambda fn: root.after(0, fn)
sensor = pec.PECSensor(dispatch=dispatch)

root = tk.Tk()
root.wm_title("PECT-control")

# Framing
frame_left = tk.Frame(root, bd=3, relief=tk.RIDGE)
frame_left.pack(side=tk.LEFT,
                fill=tk.BOTH,
                expand=True)
frame_right = tk.Frame(root, bd=3, relief=tk.RIDGE)
frame_right.pack(side=tk.RIGHT,
                fill=tk.BOTH,
                expand=True)

# Top menu
menubar = tk.Menu(root)
root["menu"] = menubar

measurements: list[pect.DataProcessor] = []


def exit():
    sensor.protocol.disconnect()
    root.destroy()


file_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(menu=file_menu, label="Bestand")
ports_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(menu=ports_menu, label="Ports")

file_menu.add_command(label="Bestand opslaan", command=lambda: save_file())
file_menu.add_command(label="Bestand openen", command=lambda: open_file())
file_menu.add_separator()
file_menu.add_command(label="Afsluiten", command=lambda: exit())
file_menu.add_command(label="test",
    command=lambda:print(measurements))

# Connection
connection_label = tk.Label(frame_left, text="Niet verbonden", font=("Arial", 10))
connection_label.pack(side=tk.TOP)

state_label = tk.Label(
    frame_left,
    text="Wachten op connectie...",
    foreground="#B50000",
    font=("Arial", 18, "bold"),
)
state_label.pack(side=tk.TOP, pady=5)


def save_file():
    if len(measurements) == 0:
        return

    f = filedialog.asksaveasfilename(initialfile = 'Untitled.pect',
    defaultextension=".pect",filetypes=[("PECT measurement","*.pect")])

    pect_io.save_pect(f, measurements)

def open_file():
    global measurements
    f = filedialog.askopenfilename(
        defaultextension=".pect",
        filetypes=[("PECT measurement","*.pect")
        ])

    measurements = pect_io.load_pect(f)
    print(measurements)

connected_port: ListPortInfo | None = None

def disconnect():
    global connected_port
    connected_port = None
    sensor.protocol.disconnect()
    update_ports_menu(sensor.protocol.get_available_ports())
    state_label.config(text="Wachten op connectie...")
    connection_label.config(text="Niet verbonden")
    calibrate_button.config(state="disabled")
    start_button.config(state="disabled")


def connect_to_port(port):
    global connected_port
    connected_port = port
    sensor.protocol.connect(port.vid)
    update_ports_menu(sensor.protocol.get_available_ports())
    state_label.config(text="Wachten op kalibratie...")
    connection_label.config(text=f"Verbonden met {port}")
    calibrate_button.config(state="active")


def update_ports_menu(ports):
    global connected_port
    ports_menu.delete(0, "end")

    if ports == []:
        ports_menu.add_command(label="Geen apparaat gedetecteerd", state="disabled")
        if not connected_port is None:
            connected_port = None
            disconnect()

    else:
        for p in ports:
            ports_menu.add_command(label=f"{p}", command=lambda p=p: connect_to_port(p))
        if not connected_port in ports and not connected_port is None:
            connected_port = None
            disconnect()

    if connected_port is not None:
        ports_menu.add_separator()
        ports_menu.add_command(label="Verbinding verbreken", command=disconnect)
    #else:
        #ports_menu.add_command(label="Verbinding verbroken", state="disabled")


available_ports = None


def scan_ports():
    global available_ports
    current_ports = sensor.protocol.get_available_ports()
    root.after(1000, scan_ports)

    if current_ports == available_ports:
        return

    update_ports_menu(current_ports)
    available_ports = current_ports


scan_ports()


# Labels voor de gemiddelde waarde
thickness_label = tk.Label(frame_left, text="Dikte in mm: ", font=("Arial", 14, "bold"))
thickness_label.pack(side=tk.TOP, pady=10)

# Matplotlib figure
fig = Figure(figsize=(7, 4))
ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(fig, master=frame_left)

data = []

running = False
after_id = None

measurement_df = pd.DataFrame()
calibration_df = pd.DataFrame()

mst = 0
def set_mst_cache(df):
    global measurement_df, mst
    measurement_df = df
    update_graph()
    state_label.config(text="Meting klaar...", foreground="Green")
    processor = pect.DataProcessor(df)
    processor.name = f"mst_{mst}"
    measurements.append(processor)
    update_measurement_list()
    mst += 1


def set_cal_cache(df):
    global calibration_df
    calibration_df = df
    start_button.config(state="active")
    state_label.config(text="Wachten op meting...", foreground="Goldenrod")
    processor = pect.DataProcessor(df)
    processor.name = "calibration"
    if len(measurements) > 0:
        measurements[0] = processor
    else:
        measurements.append(processor)
    update_measurement_list()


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

    # if keuze == "Residuals en Fit":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Residuals",
    #            color="red")
    # ax.plot(data_fit, label="Fit", color="blue")

    # elif keuze == "Residuals":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Residuals",
    #            color="red")

    # elif keuze == "Fit":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["normalized_data_residuals"],
    #            label="Fit",
    #            color="blue")

    # elif keuze == "Raw Hallsensor Data":
    #    ax.plot(x=measurement_processor.df["time_ms"],
    #            y=measurement_processor.df["mT"],
    #            label="Raw Hallsensor Data",
    #            color="green")

    # ax.legend(loc="upper right")
    ax.set_title("Live metingen")
    ax.set_ylabel("Intensiteit (in mT)")
    ax.set_xlabel("Tijd (in milliseconden)")

    canvas.draw()

    # average = np.mean(data)
    # state_label.config(text=f"{average:.3f}", foreground="#039903")

    # after_id = root.after(100, update_graph)



# Start knop
def start():
    measure_settings = pec.MeasurementSettings(msts.get(), 15, 15)
    sensor.measure(measure_settings, set_mst_cache)
    state_label.config(text="Wachten op meting...", foreground="Goldenrod")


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
    state_label.config(text="Wachten op kalibratie...")


# Knoppen
button_frame = tk.Frame(frame_left)
button_frame.pack()

start_button = tk.Button(button_frame, text="Start", command=start, state="disabled")
start_button.pack(side=tk.LEFT, padx=5, pady=5)

calibrate_button = tk.Button(
    button_frame, text="Kalibreer", command=calibrate, state="disabled"
)
calibrate_button.pack(side=tk.LEFT, padx=5, pady=5)


msts: tk.IntVar = tk.IntVar(value=10)


def set_msts(event=None):
    msts.get()


spinbox = tk.Spinbox(
    button_frame, width=4, to=1000, command=set_msts, textvariable=msts, increment=10
)
spinbox.pack(side=tk.LEFT, padx=5, pady=5)
spinbox.bind("<Return>", set_msts)

# Dropdown menu om meetdata aan te passen
dropdown = ttk.Combobox(
    frame_left,
    values=["Residuals en Fit", "Fit", "Residuals", "Raw Hallsensor Data"],
    state="readonly",
)

dropdown.current(0)
dropdown.pack(pady=10)

# pack_toolbar=False will make it easier to use a layout manager later on.
toolbar = NavigationToolbar2Tk(canvas, frame_left, pack_toolbar=False)
toolbar.update()

canvas.mpl_connect("key_press_event", lambda event: print(f"you pressed {event.key}"))
canvas.mpl_connect("key_press_event", key_press_handler)

toolbar.pack(side=tk.BOTTOM, fill=tk.X)
canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

#Measurement Selection
measurement_label = tk.Label(frame_right, text="Metingen", font=("Arial", 10, "bold"))
measurement_label.pack(side=tk.TOP)

# measurements = ["banaan", "appel", "sinaasappel","fortnite"]
# measurement_choices = tk.StringVar(value=measurements)

measurements_list = []
measurement_choices = tk.StringVar(value=measurements_list)

def update_measurement_list():
    measurements_list.clear()

    for mst in measurements:
        measurements_list.append(mst.name)

    measurement_choices.set(measurements_list)

    # Colorize alternating lines of the listbox
    for i in range(0,len(measurements),2):
        if i == len(measurements)-1:
            break
        measurement_listbox.itemconfigure(i+1, background='#f0f0ff')

def delete_measurement():
    index = measurement_listbox.curselection()
    measurement_listbox.delete(index)
    unpacked_index = index[0]
    measurements.pop(unpacked_index)
    

measurement_listbox = tk.Listbox(frame_right,
#                                 height=50,
#                                 width=100,
                                 listvariable=measurement_choices)

measurement_listbox.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

delete_measurement_button = tk.Button(frame_right,
                               text="Verwijder meting",
                               state="disabled",
                               command=lambda: delete_measurement())
delete_measurement_button.pack(side=tk.BOTTOM, padx=5, pady=5)

#Hier kan je de selection binden aan een command (dus het laten zien van een grafiek)
measurement_listbox.bind("<<ListboxSelect>>", lambda e: delete_measurement_button.configure(state="active"))

root.mainloop()
