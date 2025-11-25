import tkinter as tk
import random
from threading import Thread
import time
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class GameOfLife:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Игра Жизнь - 16×16")
        self.window.resizable(False, False)

        # Параметры игры
        self.grid_size = 16
        self.cell_size = 25
        self.running = False
        self.generation = 0
        self.population = 0

        # Данные для графика
        self.generations_data = []  # Список поколений
        self.populations_data = []  # Список популяций

        # Создание сетки
        self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]

        self.create_widgets()
        self.update_display()

    def create_widgets(self):
        # Фрейм для информации
        info_frame = tk.Frame(self.window)
        info_frame.pack(pady=10)

        # Метки информации
        self.gen_label = tk.Label(info_frame, text="Поколение: 0", font=("Arial", 12))
        self.gen_label.pack(side=tk.LEFT, padx=20)

        self.pop_label = tk.Label(info_frame, text="Популяция: 0", font=("Arial", 12))
        self.pop_label.pack(side=tk.LEFT, padx=20)

        # Основной фрейм для сетки и графика
        main_frame = tk.Frame(self.window)
        main_frame.pack(pady=10)

        # Холст для сетки
        self.canvas = tk.Canvas(main_frame,
                                width=self.grid_size * self.cell_size,
                                height=self.grid_size * self.cell_size,
                                bg="white", borderwidth=2, relief="solid")
        self.canvas.pack(side=tk.LEFT, padx=10)

        # Создание графика
        self.create_chart(main_frame)

        # Обработка кликов по холсту
        self.canvas.bind("<Button-1>", self.toggle_cell)

        # Фрейм для кнопок
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=10)

        # Кнопки управления
        self.start_btn = tk.Button(button_frame, text="Старт", command=self.start_game,
                                   bg="green", fg="white", font=("Arial", 10))
        self.start_btn.pack(side=tk.LEFT, padx=5)

        self.stop_btn = tk.Button(button_frame, text="Стоп", command=self.stop_game,
                                  bg="red", fg="white", font=("Arial", 10))
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        self.clear_btn = tk.Button(button_frame, text="Очистить", command=self.clear_grid,
                                   bg="blue", fg="white", font=("Arial", 10))
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        self.random_btn = tk.Button(button_frame, text="Случайно", command=self.random_grid,
                                    bg="orange", fg="white", font=("Arial", 10))
        self.random_btn.pack(side=tk.LEFT, padx=5)

    def create_chart(self, parent):
        """Создание графика"""
        # Создаем фигуру matplotlib
        self.fig = Figure(figsize=(5, 4), dpi=80)
        self.ax = self.fig.add_subplot(111)

        # Начальные данные для графика
        self.ax.plot([0], [0], 'b-', linewidth=2)
        self.ax.set_xlabel('Поколение')
        self.ax.set_ylabel('Популяция')
        self.ax.set_title('Динамика популяции')
        self.ax.grid(True, alpha=0.3)

        # Устанавливаем пределы осей
        self.ax.set_xlim(0, 50)
        self.ax.set_ylim(0, self.grid_size * self.grid_size)

        # Встраиваем график в Tkinter
        self.chart_canvas = FigureCanvasTkAgg(self.fig, parent)
        self.chart_canvas.get_tk_widget().pack(side=tk.RIGHT, padx=10)

    def update_chart(self):
        """Обновление графика"""
        # Очищаем текущий график
        self.ax.clear()

        # Рисуем новую линию
        if len(self.generations_data) > 0:
            self.ax.plot(self.generations_data, self.populations_data, 'b-', linewidth=2)

            # Автоматическое масштабирование осей
            if len(self.generations_data) > 1:
                x_margin = max(1, len(self.generations_data) * 0.1)
                y_margin = max(1, max(self.populations_data) * 0.1) if self.populations_data else 10

                self.ax.set_xlim(0, max(self.generations_data) + x_margin)
                self.ax.set_ylim(0, max(self.populations_data) + y_margin)
            else:
                self.ax.set_xlim(0, 10)
                self.ax.set_ylim(0, self.grid_size * self.grid_size)

        # Обновляем подписи и сетку
        self.ax.set_xlabel('Поколение')
        self.ax.set_ylabel('Популяция')
        self.ax.set_title('Динамика популяции')
        self.ax.grid(True, alpha=0.3)

        # Обновляем отображение
        self.fig.tight_layout()
        self.chart_canvas.draw()

    def draw_grid(self):
        """Отрисовка сетки"""
        self.canvas.delete("all")

        for row in range(self.grid_size):
            for col in range(self.grid_size):
                x1 = col * self.cell_size
                y1 = row * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size

                if self.grid[row][col] == 1:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="black", outline="gray")
                else:
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="gray")

    def toggle_cell(self, event):
        """Переключение состояния клетки по клику"""
        if not self.running:
            col = event.x // self.cell_size
            row = event.y // self.cell_size

            if 0 <= row < self.grid_size and 0 <= col < self.grid_size:
                self.grid[row][col] = 1 - self.grid[row][col]  # Переключаем 0<->1
                self.update_display()

    def count_neighbors(self, row, col):
        """Подсчет живых соседей"""
        count = 0
        for i in range(-1, 2):
            for j in range(-1, 2):
                if i == 0 and j == 0:
                    continue
                new_row = (row + i) % self.grid_size
                new_col = (col + j) % self.grid_size
                count += self.grid[new_row][new_col]
        return count

# Живая клетка с менее чем двумя живыми соседями умирает.
# Живая клетка с двумя или тремя живыми соседями продожает жить в следующем поколении.
# Живая клетка с более чем тремя соседями умирает от перенаселения.
# Мёртвая клетка с тремя живыми соседями становится живой.

    def next_generation(self):
        """Вычисление следующего поколения"""
        new_grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]

        for row in range(self.grid_size):
            for col in range(self.grid_size):
                neighbors = self.count_neighbors(row, col)

                if self.grid[row][col] == 1:  # Живая клетка
                    if neighbors == 2 or neighbors == 3:
                        new_grid[row][col] = 1
                    else:
                        new_grid[row][col] = 0
                else:  # Мертвая клетка
                    if neighbors == 3:
                        new_grid[row][col] = 1
                    else:
                        new_grid[row][col] = 0

        self.grid = new_grid
        self.generation += 1
        self.update_population()

        # Добавляем данные для графика
        self.generations_data.append(self.generation)
        self.populations_data.append(self.population)

        # Проверка на вымирание - просто останавливаем игру
        if self.population == 0 and self.running:
            self.stop_game()

    def update_population(self):
        """Обновление счетчика популяции"""
        self.population = sum(sum(row) for row in self.grid)

    def update_display(self):
        """Обновление отображения"""
        self.draw_grid()
        self.update_population()
        self.gen_label.config(text=f"Поколение: {self.generation}")
        self.pop_label.config(text=f"Популяция: {self.population}")

        # Меняем цвет текста популяции если популяция низкая
        if self.population == 0:
            self.pop_label.config(fg="red")
        elif self.population < 5:
            self.pop_label.config(fg="orange")
        else:
            self.pop_label.config(fg="black")

        # Обновляем график
        self.update_chart()

    def game_loop(self):
        """Основной игровой цикл"""
        while self.running:
            self.next_generation()
            self.update_display()
            time.sleep(0.3)  # Скорость игры

    def start_game(self):
        """Запуск игры"""
        if not self.running:
            self.running = True
            self.start_btn.config(state="disabled")
            # Запуск в отдельном потоке чтобы не блокировать GUI
            self.game_thread = Thread(target=self.game_loop)
            self.game_thread.daemon = True
            self.game_thread.start()

    def stop_game(self):
        """Остановка игры"""
        self.running = False
        self.start_btn.config(state="normal")

    def clear_grid(self):
        """Очистка поля"""
        if not self.running:
            self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
            self.generation = 0
            # Очищаем данные графика
            self.generations_data.clear()
            self.populations_data.clear()
            self.update_display()

    def random_grid(self):
        """Случайное заполнение поля"""
        if not self.running:
            self.grid = [[random.choice([0, 1]) for _ in range(self.grid_size)]
                         for _ in range(self.grid_size)]
            self.generation = 0
            # Очищаем данные графика
            self.generations_data.clear()
            self.populations_data.clear()
            self.update_display()

    def run(self):
        """Запуск приложения"""
        self.window.mainloop()


# Запуск игры
if __name__ == "__main__":
    game = GameOfLife()
    game.run()
