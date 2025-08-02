import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import random
import re
import json

# Paths
DATASET_DIR = r"C:\Users\ADMIN\Downloads\Pokemon_Dataset\pokemon-dataset-1000"
SAVE_FILE = r"C:\Users\ADMIN\Downloads\Pokemon_Dataset\saved_features.json"

# Normalize name function
def normalize_name(name):
    name = name.lower().replace("-", "").replace(".", "").replace(" ", "")
    name = re.sub(r"[^\w]", "", name)
    return name

# Dataset build
pokemon_dict = {}
for split in ['train', 'val']:
    split_path = os.path.join(DATASET_DIR, split)
    if not os.path.isdir(split_path):
        continue
    for folder in os.listdir(split_path):
        folder_path = os.path.join(split_path, folder)
        if os.path.isdir(folder_path):
            images = [os.path.join(folder_path, f) for f in os.listdir(folder_path)
                      if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            if images:
                key = normalize_name(folder)
                if key not in pokemon_dict:
                    pokemon_dict[key] = []
                pokemon_dict[key].extend(images)

# Load saved data
if os.path.exists(SAVE_FILE):
    with open(SAVE_FILE, "r") as f:
        saved_data = json.load(f)
else:
    saved_data = {}

# Global for current Pokémon
current_pokemon_name = None

# GUI setup
root = tk.Tk()
root.title("Pokémon Viewer")
root.geometry("900x700")
root.configure(bg="#fff8dc")

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True)

# MAIN TAB 
main_frame = tk.Frame(notebook, bg="#fff8dc")
notebook.add(main_frame, text="🔍 Search Pokémon")

# Search bar
top_frame = tk.Frame(main_frame, bg="#fff8dc")
top_frame.pack(pady=10)

entry = tk.Entry(top_frame, font=("Arial", 16), width=30)
entry.pack(side="left", padx=10)

tk.Button(top_frame, text="Search", command=lambda: show_pokemon(entry.get()),
          font=("Arial", 12), width=12, bg="green", fg="white").pack(side="left", padx=5)

tk.Button(top_frame, text="Random Pokémon", command=lambda: show_pokemon(random.choice(list(pokemon_dict.keys()))),
          font=("Arial", 12), width=15, bg="dodgerblue", fg="white").pack(side="left", padx=5)

# Layout containers
center_frame = tk.Frame(main_frame, bg="#fff8dc")
center_frame.pack(fill="both", expand=True, padx=20, pady=10)

# Stats input
left_frame = tk.Frame(center_frame, bg="#fff8dc")
left_frame.grid(row=0, column=0, sticky="n")

tk.Label(left_frame, text="HP:", bg="#fff8dc", font=("Arial", 14)).pack(anchor="w", pady=2)
hp_entry = tk.Entry(left_frame, font=("Arial", 12), width=15)
hp_entry.pack(pady=2)

tk.Label(left_frame, text="ATK:", bg="#fff8dc", font=("Arial", 14)).pack(anchor="w", pady=2)
atk_entry = tk.Entry(left_frame, font=("Arial", 12), width=15)
atk_entry.pack(pady=2)

tk.Label(left_frame, text="DEF:", bg="#fff8dc", font=("Arial", 14)).pack(anchor="w", pady=2)
def_entry = tk.Entry(left_frame, font=("Arial", 12), width=15)
def_entry.pack(pady=2)

tk.Label(left_frame, text="Notes:", bg="#fff8dc", font=("Arial", 14)).pack(anchor="w", pady=2)
notes_entry = tk.Entry(left_frame, font=("Arial", 12), width=15)
notes_entry.pack(pady=2)

tk.Button(left_frame, text="💾 Save Features", command=lambda: save_features(),
          font=("Arial", 12, "bold"), width=16, bg="orange", fg="white").pack(pady=10)

# Image
center_panel = tk.Frame(center_frame, bg="#fff8dc")
center_panel.grid(row=0, column=1, padx=20)

image_label = tk.Label(center_panel, bg="#fff8dc")
image_label.pack()

name_label = tk.Label(center_panel, text="", font=("Arial", 22, "bold"), bg="#fff8dc")
name_label.pack(pady=10)

image_count_label = tk.Label(center_panel, text="", font=("Arial", 12), bg="#fff8dc")
image_count_label.pack()

# Navigation
right_frame = tk.Frame(center_frame, bg="#fff8dc")
right_frame.grid(row=0, column=2, sticky="n")

tk.Button(right_frame, text="📋 Go to Saved Features", command=lambda: notebook.select(features_frame),
          font=("Arial", 12, "bold"), width=20, bg="purple", fg="white").pack(pady=120)

# SAVED FEATURES TAB
features_frame = tk.Frame(notebook, bg="#fff8dc")
notebook.add(features_frame, text="📁 Saved Features")

def refresh_saved():
    for widget in features_frame.winfo_children():
        widget.destroy()

    headers = ["Name", "HP", "ATK", "DEF", "Notes", "Action"]
    for col, header in enumerate(headers):
        label = tk.Label(features_frame, text=header, font=("Arial", 12, "bold"),
                         bg="#fff8dc", fg="#4B0082", borderwidth=1, relief="solid", padx=5, pady=5)
        label.grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

    for row_idx, (name, features) in enumerate(saved_data.items(), start=1):
        values = [
            name.capitalize(),
            features.get("HP", ""),
            features.get("ATK", ""),
            features.get("DEF", ""),
            features.get("Notes", "")
        ]
        for col_idx, value in enumerate(values):
            cell = tk.Label(features_frame, text=value, font=("Arial", 11),
                            bg="#f9f9e2", borderwidth=1, relief="solid", padx=5, pady=3)
            cell.grid(row=row_idx, column=col_idx, sticky="nsew", padx=1, pady=1)

        # Delete Button
        delete_btn = tk.Button(features_frame, text="❌ Delete",
                               command=lambda n=name: delete_feature(n),
                               font=("Arial", 10), bg="red", fg="white")
        delete_btn.grid(row=row_idx, column=len(headers) - 1, padx=5, pady=2)

def delete_feature(name):
    if name in saved_data:
        del saved_data[name]
        with open(SAVE_FILE, "w") as f:
            json.dump(saved_data, f, indent=4)
        refresh_saved()
        messagebox.showinfo("Deleted", f"Deleted saved features for {name.capitalize()}.")

# FUNCTIONS
def show_pokemon(raw_name):
    global current_pokemon_name
    name_key = normalize_name(raw_name)
    if name_key in pokemon_dict:
        images = pokemon_dict[name_key]
        image_path = random.choice(images)
        try:
            img = Image.open(image_path)
            img.thumbnail((350, 350))
            photo = ImageTk.PhotoImage(img)
            image_label.config(image=photo)
            image_label.image = photo
            current_pokemon_name = raw_name  # Set current Pokémon
            name_label.config(text=raw_name.capitalize())
            image_count_label.config(text=f"{len(images)} image(s) found")
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image.\n{e}")
    else:
        current_pokemon_name = None
        image_label.config(image='')
        image_label.image = None
        name_label.config(text="")
        image_count_label.config(text="")
        messagebox.showerror("Not Found", f"No images found for '{raw_name}'")

def save_features():
    global current_pokemon_name
    if not current_pokemon_name:
        messagebox.showerror("Error", "Please search and display a Pokémon first.")
        return
    name_key = normalize_name(current_pokemon_name)
    saved_data[name_key] = {
        "HP": hp_entry.get(),
        "ATK": atk_entry.get(),
        "DEF": def_entry.get(),
        "Notes": notes_entry.get()
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(saved_data, f, indent=4)
    messagebox.showinfo("Saved", f"Features saved for {current_pokemon_name.capitalize()}!")
    refresh_saved()

refresh_saved()

root.mainloop()
