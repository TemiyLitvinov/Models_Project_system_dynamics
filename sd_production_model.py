import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk


class SDProductionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Системная динамика: Модель Производства и Сбыта")
        self.root.geometry("950x720")
        self.root.resizable(True, True)

        self.params_frame = ttk.LabelFrame(root, text="Параметры модели")
        self.params_frame.pack(fill="x", padx=10, pady=5)

        self.entries = {}
        params = [
            ("Начальные запасы", 100.0),
            ("Целевой уровень запасов", 150.0),
            ("Скорость продаж (спрос, ед./день)", 20.0),
            ("Коэфф. корректировки производства", 0.3),
            ("Время моделирования (дней)", 60.0),
            ("Шаг интегрирования (дней)", 0.5)
        ]

        for i, (name, default) in enumerate(params):
            ttk.Label(self.params_frame, text=name).grid(row=i, column=0, sticky="w", padx=5, pady=3)
            var = tk.DoubleVar(value=default)
            entry = ttk.Entry(self.params_frame, textvariable=var, width=15)
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.entries[name] = var

        btn_frame = ttk.Frame(self.params_frame)
        btn_frame.grid(row=len(params), column=0, columnspan=2, pady=5)

        self.run_btn = ttk.Button(btn_frame, text="▶ Запустить симуляцию", command=self.run_simulation)
        self.run_btn.pack(side="left", padx=5)

        self.save_btn = ttk.Button(btn_frame, text="💾 Сохранить график", command=self.save_plot)
        self.save_btn.pack(side="left", padx=5)

        self.plot_frame = ttk.Frame(root)
        self.plot_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.fig, self.ax = plt.subplots(figsize=(8, 4.5))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.toolbar = NavigationToolbar2Tk(self.canvas, self.plot_frame)
        self.toolbar.update()

        self.ax.set_title("Динамика запасов и производства")
        self.ax.set_xlabel("Время (дни)")
        self.ax.set_ylabel("Объем (ед.)")
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()

    def run_simulation(self):
        try:
            inv0 = self.entries["Начальные запасы"].get()
            target_inv = self.entries["Целевой уровень запасов"].get()
            sales_rate = self.entries["Скорость продаж (спрос, ед./день)"].get()
            adj_coef = self.entries["Коэфф. корректировки производства"].get()
            total_time = self.entries["Время моделирования (дней)"].get()
            dt = self.entries["Шаг интегрирования (дней)"].get()

            if dt <= 0 or total_time <= 0:
                raise ValueError("Время и шаг должны быть строго больше нуля.")

            steps = int(total_time / dt) + 1
            time = np.linspace(0, total_time, steps)
            inventory = np.zeros(steps)
            production = np.zeros(steps)
            sales = np.full(steps, sales_rate)
            inventory[0] = inv0

            for i in range(1, steps):
                gap = target_inv - inventory[i - 1]
                prod_rate = sales_rate + adj_coef * gap
                prod_rate = max(0.0, prod_rate)
                inventory[i] = inventory[i - 1] + (prod_rate - sales_rate) * dt
                production[i] = prod_rate

            self.ax.clear()
            self.ax.plot(time, inventory, label="Запасы (Inventory)", linewidth=2.5)
            self.ax.plot(time, production, label="Скорость производства", linestyle="--", linewidth=2)
            self.ax.plot(time, sales, label="Скорость продаж (Спрос)", linestyle=":", linewidth=2)
            self.ax.axhline(y=target_inv, color="gray", linestyle="-.", alpha=0.7, label="Целевой уровень")

            self.ax.set_title("Динамика запасов и производства (Системная динамика)")
            self.ax.set_xlabel("Время (дни)")
            self.ax.set_ylabel("Объем / Скорость (ед.)")
            self.ax.legend(loc="upper right")
            self.ax.grid(True, alpha=0.3)

            self.ax.relim()
            self.ax.autoscale_view()

            self.canvas.draw()

        except Exception as e:
            messagebox.showerror("Ошибка параметров", f"Проверьте введенные данные:\n{str(e)}")

    def save_plot(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("All Files", "*.*")],
            title="Сохранить график"
        )
        if filepath:
            self.fig.savefig(filepath, dpi=150, bbox_inches="tight")
            messagebox.showinfo("Сохранено", f"График сохранен в:\n{filepath}")


if __name__ == "__main__":
    root = tk.Tk()
    app = SDProductionApp(root)
    root.mainloop()