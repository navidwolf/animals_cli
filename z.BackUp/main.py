import json
import os
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import webbrowser

# --- Constants for styling ---
BG_COLOR = "#f0f0f0"
CARD_BG = "#ffffff"
HOVER_COLOR = "#e0e0ff"
BUTTON_BG = "#4a90e2"
BUTTON_ACTIVE = "#357ABD"
BUTTON_TEXT_COLOR = "#ffffff"
TITLE_COLOR = "#333333"
CAPTION_COLOR = "#555555"
CLOSE_BTN_BG = "#d9534f"

DATA_FILE = os.path.join("data", "captions.json")
ANIMALS_DIR = os.path.join(os.path.dirname(__file__), "animals")
THUMBNAIL_SIZE = (200, 140)
PREVIEW_MAX_SIZE = (800, 600)

def load_data():
    if not os.path.exists(DATA_FILE):
        messagebox.showerror("Error", f"Data file not found: {DATA_FILE}")
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

class ImageThumb:
    def __init__(self, pil_image, path):
        self.pil = pil_image
        self.path = path
        self.tk = ImageTk.PhotoImage(self.pil)

class AnimalsApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Animals — Earth's Angels")
        self.geometry("1000x700")
        self.minsize(800, 500)
        self.configure(bg=BG_COLOR)

        self.data = load_data()
        self.current_animal = None
        self.thumbs = []

        self.setup_ui()

    def setup_ui(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # Sidebar
        sidebar = tk.Frame(self, bg=BUTTON_BG, padx=10, pady=10)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.columnconfigure(0, weight=1)
        tk.Label(sidebar, text="Animals", font=("Arial", 16, "bold"), bg=BUTTON_BG, fg=BUTTON_TEXT_COLOR).grid(row=0, column=0, pady=(0, 8))

        animals = list(self.data.keys())
        for idx, animal in enumerate(animals):
            btn = tk.Button(
                sidebar, text=animal.capitalize(),
                font=("Arial", 12, "bold"),
                bg=BUTTON_BG, fg=BUTTON_TEXT_COLOR, relief="flat",
                activebackground=BUTTON_ACTIVE,
                command=lambda a=animal: self.load_animal(a)
            )
            btn.grid(row=1 + idx, column=0, pady=6, sticky="ew")

        # Main frame
        main_frame = tk.Frame(self, bg=BG_COLOR, padx=10, pady=10)
        main_frame.grid(row=0, column=1, sticky="nsew")
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)

        self.lbl_animal = tk.Label(main_frame, text="Select an animal", font=("Arial", 18, "bold"), bg=BG_COLOR, fg=TITLE_COLOR)
        self.lbl_animal.grid(row=0, column=0, sticky="w")

        self.canvas = tk.Canvas(main_frame, bg=BG_COLOR, highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew")
        self.scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.canvas.yview)
        self.scrollbar.grid(row=1, column=1, sticky="ns")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.inner_frame = tk.Frame(self.canvas, bg=BG_COLOR)
        self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.inner_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # Bind mouse wheel for scrolling
        def _on_mousewheel(event):
            self.canvas.yview_scroll(-1 * int(event.delta / 120), "units")
        self.canvas.bind_all("<MouseWheel>", _on_mousewheel)

    def clear_gallery(self):
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        self.thumbs.clear()

    def load_animal(self, animal):
        self.current_animal = animal
        self.lbl_animal.config(text=animal.capitalize())
        items = self.data.get(animal, [])
        self.render_items(items, animal)

    def render_items(self, items, animal=None):
        self.clear_gallery()
        canvas_width = self.canvas.winfo_width() or 800
        col_width = THUMBNAIL_SIZE[0] + 20
        columns = max(1, canvas_width // col_width)

        row = 0
        col = 0
        for idx, item in enumerate(items):
            file_name = item.get("file")
            path = os.path.join(ANIMALS_DIR, animal, file_name)
            card = tk.Frame(self.inner_frame, bg=CARD_BG, padx=5, pady=5, relief="raised", bd=2)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="n")

            # Hover effect
            def on_enter(e, c=card):
                c.config(bg=HOVER_COLOR)
            def on_leave(e, c=card):
                c.config(bg=CARD_BG)
            card.bind("<Enter>", on_enter)
            card.bind("<Leave>", on_leave)

            # Image
            if file_name.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".bmp")):
                if os.path.exists(path):
                    pil = Image.open(path).convert("RGBA")
                    pil.thumbnail(THUMBNAIL_SIZE, Image.LANCZOS)
                else:
                    pil = Image.new("RGBA", THUMBNAIL_SIZE, (220, 220, 220))
                thumb = ImageThumb(pil, path)
                self.thumbs.append(thumb)
                lbl = tk.Label(card, image=thumb.tk, bg=CARD_BG)
                lbl.image = thumb.tk
                lbl.pack()
                lbl.bind("<Button-1>", lambda e, it=item, an=animal: self.open_preview(it, an))
            # Video placeholder
            else:
                placeholder = Image.new("RGBA", THUMBNAIL_SIZE, (200, 200, 230))
                thumb = ImageThumb(placeholder, path)
                self.thumbs.append(thumb)
                lbl = tk.Label(card, image=thumb.tk, text="VIDEO", compound="center", bg=CARD_BG)
                lbl.image = thumb.tk
                lbl.pack()
                lbl.bind("<Button-1>", lambda e, it=item, an=animal: self.open_preview(it, an))

            tk.Label(card, text=item.get("title", "No title"), font=("Arial", 10, "bold"), bg=CARD_BG, fg=TITLE_COLOR).pack(pady=(4,0))
            tk.Label(card, text=item.get("caption", ""), font=("Arial", 9), bg=CARD_BG, fg=CAPTION_COLOR, wraplength=THUMBNAIL_SIZE[0]).pack()

            col += 1
            if col >= columns:
                col = 0
                row += 1

    def open_preview(self, item, animal):
        file_name = item.get("file")
        path = os.path.join(ANIMALS_DIR, animal, file_name)
        preview = tk.Toplevel(self)
        preview.title(item.get("title", "Preview"))
        preview.geometry("900x650")
        preview.configure(bg=BG_COLOR)

        left = tk.Frame(preview, bg=BG_COLOR, padx=10, pady=10)
        left.pack(side="left", fill="both", expand=True)
        right = tk.Frame(preview, bg=BG_COLOR, padx=10, width=300)
        right.pack(side="right", fill="y")

        # Image
        if file_name.lower().endswith((".jpg", ".jpeg", ".png", ".gif", ".bmp")):
            if os.path.exists(path):
                pil = Image.open(path).convert("RGBA")
                pil.thumbnail((PREVIEW_MAX_SIZE))
                tkimg = ImageTk.PhotoImage(pil)
                lbl_img = tk.Label(left, image=tkimg, bg=BG_COLOR)
                lbl_img.image = tkimg
                lbl_img.pack(expand=True)
        # Video
        else:
            if os.path.exists(path):
                full_path = os.path.abspath(path)
                webbrowser.open(full_path)
            tk.Label(left, text="Video opened in default player.", bg=BG_COLOR, fg=TITLE_COLOR).pack(expand=True)

        tk.Label(right, text=item.get("title", ""), font=("Arial", 14, "bold"), bg=BG_COLOR, fg=TITLE_COLOR).pack(anchor="nw", pady=(0, 8))
        tk.Label(right, text=item.get("caption", ""), font=("Arial", 10), bg=BG_COLOR, fg=CAPTION_COLOR, wraplength=280).pack(anchor="nw")
        tk.Button(right, text="Close", command=preview.destroy, bg=CLOSE_BTN_BG, fg=BUTTON_TEXT_COLOR).pack(side="bottom", pady=8, fill="x")

if __name__ == "__main__":
    app = AnimalsApp()
    app.mainloop()
