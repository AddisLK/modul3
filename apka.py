import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class RegressionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Analiza Danych CSV - Regresja Liniowa")
        self.root.geometry("900x500")
        
        # Zmienne do przechowywania danych
        self.df = None
        self.a_val = None
        self.b_val = None

        # --- Podział okna (Trzy panele: Lewy, Środkowy, Prawy) ---
        self.left_frame = ttk.Frame(root, padding=10)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y)

        self.mid_frame = ttk.Frame(root, padding=10)
        self.mid_frame.pack(side=tk.LEFT, fill=tk.Y)

        self.right_frame = ttk.Frame(root, padding=10)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # ==================== LEWY PANEL (Wczytywanie i Tabela) ====================
        self.btn_load = ttk.Button(self.left_frame, text="Wczytaj plik CSV", command=self.load_csv)
        self.btn_load.pack(pady=(0, 10), fill=tk.X)

        # Tabela i Scrollbar
        self.tree_frame = ttk.Frame(self.left_frame)
        self.tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree_scroll = ttk.Scrollbar(self.tree_frame)
        self.tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(self.tree_frame, columns=("time", "value"), show="headings", yscrollcommand=self.tree_scroll.set)
        self.tree.heading("time", text="time")
        self.tree.heading("value", text="value")
        self.tree.column("time", width=80, anchor=tk.CENTER)
        self.tree.column("value", width=80, anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree_scroll.config(command=self.tree.yview)

        # ==================== ŚRODKOWY PANEL (Opcje i Wyniki) ====================
        self.log_scale_var = tk.BooleanVar(value=False)
        self.chk_log = ttk.Checkbutton(self.mid_frame, text="Skala logarytmiczna (Y)", variable=self.log_scale_var, command=self.update_plot)
        self.chk_log.pack(pady=(20, 10), anchor="w")

        self.btn_calc = ttk.Button(self.mid_frame, text="Wylicz regresję liniową", command=self.calc_regression)
        self.btn_calc.pack(pady=10, fill=tk.X)

        self.lbl_a = ttk.Label(self.mid_frame, text="a = ---", font=("Arial", 10, "bold"))
        self.lbl_a.pack(pady=5, anchor="w")

        self.lbl_b = ttk.Label(self.mid_frame, text="b = ---", font=("Arial", 10, "bold"))
        self.lbl_b.pack(pady=5, anchor="w")

        # ==================== PRAWY PANEL (Wykres Matplotlib) ====================
        self.fig, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def load_csv(self):
        filepath = filedialog.askopenfilename(filetypes=[("Pliki CSV", "*.csv"), ("Wszystkie pliki", "*.*")])
        if not filepath:
            return
            
        try:
            # Oczekiwany separator to średnik ';'
            self.df = pd.read_csv(filepath, sep=';')
            
            # Weryfikacja nagłówków
            if 'time' not in self.df.columns or 'value' not in self.df.columns:
                messagebox.showerror("Błąd", "Plik CSV musi zawierać kolumny 'time' oraz 'value' oddzielone średnikiem.")
                self.df = None
                return

            # Wyczyść aktualną tabelę
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Wypełnij tabelę nowymi danymi
            for _, row in self.df.iterrows():
                self.tree.insert("", tk.END, values=(f"{row['time']:.3f}", f"{row['value']:.3f}"))

            # Reset wyników regresji
            self.a_val = None
            self.b_val = None
            self.lbl_a.config(text="a = ---")
            self.lbl_b.config(text="b = ---")

            # Odśwież wykres
            self.update_plot()
            
        except Exception as e:
            messagebox.showerror("Błąd", f"Nie udało się poprawnie wczytać pliku:\n{e}")

    def update_plot(self):
        self.ax.clear()
        
        if self.df is not None:
            # Rysowanie punktów z danymi
            self.ax.plot(self.df['time'], self.df['value'], 'ko', markersize=3, label="Dane pomiarowe")

            # Aplikowanie skali logarytmicznej na osi Y
            if self.log_scale_var.get():
                self.ax.set_yscale('log')
            else:
                self.ax.set_yscale('linear')

            # Jeśli obliczono już regresję, wrysuj prostą
            if self.a_val is not None and self.b_val is not None:
                x_vals = self.df['time']
                # Wyliczenie wartości Y dla prostej
                y_vals = self.a_val * x_vals + self.b_val
                self.ax.plot(x_vals, y_vals, 'r-', linewidth=2, label=f"Dopasowanie: y = {self.a_val:.2f}x + {self.b_val:.2f}")

            self.ax.set_xlabel('time')
            self.ax.set_ylabel('value')
            self.ax.legend()
            self.ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.7)

        # Wymuszenie przerysowania płótna
        self.fig.tight_layout()
        self.canvas.draw()

    def calc_regression(self):
        if self.df is None:
            messagebox.showwarning("Brak danych", "Najpierw wczytaj plik CSV za pomocą przycisku.")
            return

        x = self.df['time'].values
        y = self.df['value'].values

        # Funkcja polyfit oblicza współczynniki wielomianu. 
        # Stopień 1 oznacza regresję liniową (f(x) = ax + b)
        coeffs = np.polyfit(x, y, 1)
        self.a_val = coeffs[0]
        self.b_val = coeffs[1]

        # Aktualizacja etykiet GUI
        self.lbl_a.config(text=f"a = {self.a_val:.4f}")
        self.lbl_b.config(text=f"b = {self.b_val:.4f}")

        # Narysowanie nowej linii
        self.update_plot()

if __name__ == "__main__":
    root = tk.Tk()
    app = RegressionApp(root)
    root.mainloop()