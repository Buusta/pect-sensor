import tkinter as tk


def enable_renaming(listbox: tk.Listbox, on_rename: Callable[[int, str], None]):

    def start_rename(event):
        idx = listbox.curselection()[0]

        if not listbox.size() >= idx + 1:
            return

        bbox = listbox.bbox(idx)
        if bbox is None:
            return

        x, y, width, height = bbox
        old_name = listbox.get(idx)

        entry = tk.Entry(listbox)
        entry.place(x=x, y=y, width=listbox.winfo_width()-7, height=height)
        entry.insert(0, old_name)
        entry.select_range(0, tk.END)
        entry.focus_set()

        def save(event=None):
            new_name = entry.get().strip()

            if new_name:
                listbox.configure()
                listbox.delete(idx)
                listbox.insert(idx, new_name)

                if new_name != old_name:
                    on_rename(idx, new_name)

            entry.destroy()

        def cancel(event=None):
            entry.destroy()

        entry.bind("<Return>", save)
        entry.bind("<Escape>", cancel)
        entry.bind("<FocusOut>", save)

    listbox.bind("<Double-Button-1>", start_rename)
