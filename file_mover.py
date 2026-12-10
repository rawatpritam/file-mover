import os
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "File Mover"

class FileMoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("780x570")
        self.root.minsize(680, 480)
        self.items = []
        self.destination = tk.StringVar()

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        main = ttk.Frame(root, padding=16)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="FILE MOVER", font=("Segoe UI", 22, "bold")).pack(anchor="w")
        ttk.Label(main, text="Move files and folders into one destination — no duplicate copies.",
                  font=("Segoe UI", 10)).pack(anchor="w", pady=(2, 14))

        bar = ttk.Frame(main)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Button(bar, text="Add Files", command=self.add_files).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="Add Folder", command=self.add_folder).pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="Remove Selected", command=self.remove_selected).pack(side="left")
        ttk.Button(bar, text="Clear List", command=self.clear_list).pack(side="right")

        lf = ttk.LabelFrame(main, text="Selected items", padding=8)
        lf.pack(fill="both", expand=True)
        self.listbox = tk.Listbox(lf, selectmode=tk.EXTENDED, font=("Segoe UI", 9))
        sb = ttk.Scrollbar(lf, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=sb.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        df = ttk.LabelFrame(main, text="Destination folder", padding=10)
        df.pack(fill="x", pady=12)
        ttk.Entry(df, textvariable=self.destination).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ttk.Button(df, text="Browse", command=self.choose_destination).pack(side="right")

        ttk.Label(main,
          text="Safety: existing same-name files/folders are skipped; nothing is overwritten or merged.",
          wraplength=730).pack(anchor="w", pady=(0, 10))
        bottom = ttk.Frame(main)
        bottom.pack(fill="x")
        self.status = tk.StringVar(value="Ready")
        ttk.Label(bottom, textvariable=self.status).pack(side="left", fill="x", expand=True)
        ttk.Button(bottom, text="MOVE NOW", command=self.move_items).pack(side="right")

    def add_paths(self, paths):
        known = {os.path.normcase(os.path.abspath(p)) for p in self.items}
        for p in paths:
            p = os.path.abspath(p)
            if os.path.normcase(p) not in known:
                self.items.append(p)
                self.listbox.insert("end", p)
                known.add(os.path.normcase(p))
        self.status.set(f"{len(self.items)} item(s) selected")

    def add_files(self):
        self.add_paths(filedialog.askopenfilenames(title="Select files"))

    def add_folder(self):
        p = filedialog.askdirectory(title="Select a folder")
        if p:
            self.add_paths([p])

    def choose_destination(self):
        p = filedialog.askdirectory(title="Choose destination folder")
        if p:
            self.destination.set(p)

    def remove_selected(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)
            del self.items[i]
        self.status.set(f"{len(self.items)} item(s) selected")

    def clear_list(self):
        self.items.clear()
        self.listbox.delete(0, "end")
        self.status.set("List cleared")

    def move_items(self):
        if not self.items:
            messagebox.showwarning(APP_TITLE, "Please add at least one file or folder.")
            return
        dest = os.path.abspath(self.destination.get().strip()) if self.destination.get().strip() else ""
        if not dest or not os.path.isdir(dest):
            messagebox.showwarning(APP_TITLE, "Please select a valid destination folder.")
            return

        for src in self.items:
            if os.path.isdir(src):
                try:
                    if os.path.commonpath([os.path.abspath(src), dest]) == os.path.abspath(src):
                        messagebox.showerror(APP_TITLE, "Destination cannot be inside a folder being moved:\n" + src)
                        return
                except ValueError:
                    pass

        if not messagebox.askyesno(APP_TITLE,
            f"Move {len(self.items)} item(s) to:\n{dest}\n\n"
            "Items will be removed from their original locations. Continue?"):
            return

        moved, skipped, errors = [], [], []
        for src in list(self.items):
            if not os.path.exists(src):
                errors.append(f"Not found: {src}")
                continue
            target = os.path.join(dest, os.path.basename(os.path.normpath(src)))
            if os.path.exists(target):
                skipped.append(f"Already exists: {src}")
                continue
            try:
                shutil.move(src, target)
                moved.append(src)
            except Exception as exc:
                errors.append(f"{src}: {exc}")

        moved_set = set(moved)
        self.items = [p for p in self.items if p not in moved_set]
        self.listbox.delete(0, "end")
        for p in self.items:
            self.listbox.insert("end", p)
        self.status.set(f"Moved: {len(moved)} | Skipped: {len(skipped)} | Errors: {len(errors)}")
        lines = [f"Moved successfully: {len(moved)}",
                 f"Skipped (same name exists): {len(skipped)}",
                 f"Errors: {len(errors)}"]
        if skipped:
            lines += ["", "Skipped:"] + skipped[:8]
        if errors:
            lines += ["", "Errors:"] + errors[:8]
        messagebox.showinfo(APP_TITLE, "\n".join(lines))

if __name__ == "__main__":
    root = tk.Tk()
    FileMoverApp(root)
    root.mainloop()
