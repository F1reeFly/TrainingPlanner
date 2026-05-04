"""
Training Planner - Планировщик тренировок
Версия: 1.0.0
Автор: Алексей Смирнов
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
import re


class TrainingPlanner:
    """Главный класс приложения Training Planner"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Training Planner - Планировщик тренировок")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        # Путь к файлу данных
        self.data_dir = "data"
        self.data_file = os.path.join(self.data_dir, "workouts.json")
        
        # Список тренировок
        self.workouts = []
        
        # Типы тренировок (на русском)
        self.workout_types = [
            "Бег", "Ходьба", "Велосипед", "Плавание",
            "Силовая", "Йога", "Стретчинг", "Футбол",
            "Теннис", "Другое"
        ]
        
        # Создание папки для данных
        self.create_data_directory()
        
        # Загрузка данных
        self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление таблицы
        self.refresh_table()
    
    def create_data_directory(self):
        """Создание директории для данных, если её нет"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def create_widgets(self):
        """Создание всех элементов интерфейса"""
        
        # Заголовок
        title_frame = tk.Frame(self.root, bg="#2c3e50", height=70)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="Training Planner - Планировщик тренировок",
            font=("Arial", 18, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=20)
        
        # Основной контейнер
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Левая панель - форма добавления
        left_panel = tk.Frame(main_container, width=350)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_panel.pack_propagate(False)
        
        # Правая панель - таблица и фильтры
        right_panel = tk.Frame(main_container)
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # === Левая панель: добавление тренировки ===
        add_frame = tk.LabelFrame(left_panel, text="Добавить тренировку", 
                                  font=("Arial", 12, "bold"), padx=10, pady=10)
        add_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Поле для даты
        tk.Label(add_frame, text="Дата (ГГГГ-ММ-ДД):", font=("Arial", 10)).grid(
            row=0, column=0, padx=5, pady=8, sticky=tk.W)
        self.date_entry = tk.Entry(add_frame, width=25, font=("Arial", 10))
        self.date_entry.grid(row=0, column=1, padx=5, pady=8)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        tk.Label(add_frame, text="Пример: 2024-12-25", font=("Arial", 8), 
                 fg="gray").grid(row=0, column=2, padx=5, pady=8)
        
        # Поле для типа тренировки
        tk.Label(add_frame, text="Тип тренировки:", font=("Arial", 10)).grid(
            row=1, column=0, padx=5, pady=8, sticky=tk.W)
        self.type_var = tk.StringVar()
        self.type_combo = ttk.Combobox(add_frame, textvariable=self.type_var,
                                        values=self.workout_types, width=22,
                                        font=("Arial", 10), state="readonly")
        self.type_combo.grid(row=1, column=1, padx=5, pady=8)
        self.type_combo.set("Выберите тип")
        
        # Поле для длительности
        tk.Label(add_frame, text="Длительность (мин):", font=("Arial", 10)).grid(
            row=2, column=0, padx=5, pady=8, sticky=tk.W)
        self.duration_entry = tk.Entry(add_frame, width=25, font=("Arial", 10))
        self.duration_entry.grid(row=2, column=1, padx=5, pady=8)
        
        # Кнопка добавления
        self.add_btn = tk.Button(add_frame, text="Добавить тренировку", 
                                 bg="#27ae60", fg="white", font=("Arial", 11, "bold"),
                                 command=self.add_workout, cursor="hand2")
        self.add_btn.grid(row=3, column=0, columnspan=3, pady=15, padx=20, sticky=tk.W+tk.E)
        
        # Статистика
        stats_frame = tk.LabelFrame(left_panel, text="Статистика", 
                                    font=("Arial", 12, "bold"), padx=10, pady=10)
        stats_frame.pack(fill=tk.X)
        
        self.total_count_label = tk.Label(stats_frame, text="Всего тренировок: 0", 
                                          font=("Arial", 11))
        self.total_count_label.pack(anchor=tk.W, pady=5)
        
        self.total_duration_label = tk.Label(stats_frame, text="Общая длительность: 0 мин", 
                                             font=("Arial", 11))
        self.total_duration_label.pack(anchor=tk.W, pady=5)
        
        self.avg_duration_label = tk.Label(stats_frame, text="Средняя длительность: 0 мин", 
                                           font=("Arial", 11))
        self.avg_duration_label.pack(anchor=tk.W, pady=5)
        
        # === Правая панель: фильтры ===
        filter_frame = tk.LabelFrame(right_panel, text="Фильтрация", 
                                     font=("Arial", 12, "bold"), padx=10, pady=10)
        filter_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Фильтр по типу
        tk.Label(filter_frame, text="Фильтр по типу:", font=("Arial", 10)).grid(
            row=0, column=0, padx=5, pady=5, sticky=tk.W)
        
        self.filter_type_var = tk.StringVar(value="Все")
        filter_types = ["Все"] + self.workout_types
        self.filter_type_combo = ttk.Combobox(filter_frame, textvariable=self.filter_type_var,
                                               values=filter_types, width=20,
                                               font=("Arial", 10), state="readonly")
        self.filter_type_combo.grid(row=0, column=1, padx=5, pady=5)
        self.filter_type_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())
        
        # Фильтр по дате
        tk.Label(filter_frame, text="Фильтр по дате:", font=("Arial", 10)).grid(
            row=1, column=0, padx=5, pady=5, sticky=tk.W)
        
        date_filter_frame = tk.Frame(filter_frame)
        date_filter_frame.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        self.filter_date_entry = tk.Entry(date_filter_frame, width=20, 
                                           font=("Arial", 10))
        self.filter_date_entry.grid(row=0, column=0, padx=(0, 5))
        self.filter_date_entry.bind("<KeyRelease>", lambda e: self.refresh_table())
        
        tk.Label(date_filter_frame, text="(ГГГГ-ММ-ДД)", font=("Arial", 8), 
                 fg="gray").grid(row=0, column=1)
        
        # Кнопки управления фильтрацией
        filter_btn_frame = tk.Frame(filter_frame)
        filter_btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        self.apply_filter_btn = tk.Button(filter_btn_frame, text="Применить фильтры",
                                           bg="#3498db", fg="white",
                                           command=self.refresh_table, cursor="hand2")
        self.apply_filter_btn.pack(side=tk.LEFT, padx=5)
        
        self.reset_filter_btn = tk.Button(filter_btn_frame, text="Сбросить фильтры",
                                           bg="#95a5a6", fg="white",
                                           command=self.reset_filters, cursor="hand2")
        self.reset_filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Таблица тренировок
        table_frame = tk.LabelFrame(right_panel, text="Список тренировок", 
                                    font=("Arial", 12, "bold"))
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Создание таблицы
        columns = ("date", "type", "duration")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Настройка заголовков
        self.tree.heading("date", text="Дата")
        self.tree.heading("type", text="Тип тренировки")
        self.tree.heading("duration", text="Длительность (мин)")
        
        # Настройка ширины колонок
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("type", width=200, anchor="w")
        self.tree.column("duration", width=120, anchor="center")
        
        # Добавление скроллбара
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Кнопка удаления тренировки
        delete_frame = tk.Frame(right_panel)
        delete_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.delete_btn = tk.Button(delete_frame, text="Удалить выбранную тренировку",
                                     bg="#e74c3c", fg="white", font=("Arial", 10),
                                     command=self.delete_workout, cursor="hand2")
        self.delete_btn.pack(side=tk.RIGHT)
        
        # Привязка двойного клика для редактирования
        self.tree.bind("<Double-1>", self.edit_workout)
    
    def validate_date(self, date_str):
        """Проверка корректности формата даты"""
        pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(pattern, date_str):
            return False
        
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_duration(self, duration_str):
        """Проверка корректности длительности (положительное число)"""
        try:
            duration = float(duration_str)
            if duration > 0:
                return True, duration
            else:
                return False, None
        except ValueError:
            return False, None
    
    def add_workout(self):
        """Добавление новой тренировки"""
        # Получение значений
        date = self.date_entry.get().strip()
        workout_type = self.type_var.get()
        duration = self.duration_entry.get().strip()
        
        # Валидация даты
        if not date:
            messagebox.showerror("Ошибка", "Пожалуйста, введите дату")
            return
        
        if not self.validate_date(date):
            messagebox.showerror("Ошибка", 
                               "Некорректный формат даты!\nИспользуйте формат: ГГГГ-ММ-ДД\nПример: 2024-12-25")
            return
        
        # Валидация типа тренировки
        if not workout_type or workout_type == "Выберите тип":
            messagebox.showerror("Ошибка", "Пожалуйста, выберите тип тренировки")
            return
        
        # Валидация длительности
        if not duration:
            messagebox.showerror("Ошибка", "Пожалуйста, введите длительность")
            return
        
        is_valid, duration_value = self.validate_duration(duration)
        if not is_valid:
            messagebox.showerror("Ошибка", 
                               "Некорректная длительность!\nДлительность должна быть положительным числом.\nПример: 30, 45.5")
            return
        
        # Добавление тренировки
        workout = {
            "date": date,
            "type": workout_type,
            "duration": duration_value
        }
        
        self.workouts.append(workout)
        self.save_data()
        self.refresh_table()
        
        # Очистка полей
        self.type_combo.set("Выберите тип")
        self.duration_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", "Тренировка успешно добавлена!")
    
    def delete_workout(self):
        """Удаление выбранной тренировки"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите тренировку для удаления")
            return
        
        # Получаем индекс выбранной записи
        item = selected[0]
        index = int(self.tree.item(item, "text"))
        
        # Подтверждение удаления
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить эту тренировку?"):
            del self.workouts[index]
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Тренировка удалена!")
    
    def edit_workout(self, event):
        """Редактирование тренировки по двойному клику"""
        selected = self.tree.selection()
        if not selected:
            return
        
        item = selected[0]
        index = int(self.tree.item(item, "text"))
        workout = self.workouts[index]
        
        # Создание диалогового окна для редактирования
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Редактирование тренировки")
        edit_window.geometry("400x300")
        edit_window.resizable(False, False)
        
        # Центрирование окна
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        tk.Label(edit_window, text="Редактировать тренировку", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        # Поля для редактирования
        frame = tk.Frame(edit_window, padx=20, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=0, pady=5, sticky=tk.W)
        date_entry = tk.Entry(frame, width=25)
        date_entry.grid(row=0, column=1, pady=5)
        date_entry.insert(0, workout["date"])
        
        tk.Label(frame, text="Тип тренировки:").grid(row=1, column=0, pady=5, sticky=tk.W)
        type_combo = ttk.Combobox(frame, values=self.workout_types, width=22, state="readonly")
        type_combo.grid(row=1, column=1, pady=5)
        type_combo.set(workout["type"])
        
        tk.Label(frame, text="Длительность (мин):").grid(row=2, column=0, pady=5, sticky=tk.W)
        duration_entry = tk.Entry(frame, width=25)
        duration_entry.grid(row=2, column=1, pady=5)
        duration_entry.insert(0, str(workout["duration"]))
        
        def save_changes():
            # Валидация
            new_date = date_entry.get().strip()
            new_type = type_combo.get()
            new_duration = duration_entry.get().strip()
            
            if not new_date or not self.validate_date(new_date):
                messagebox.showerror("Ошибка", "Некорректная дата!")
                return
            
            if not new_type or new_type == "Выберите тип":
                messagebox.showerror("Ошибка", "Выберите тип тренировки!")
                return
            
            is_valid, duration_val = self.validate_duration(new_duration)
            if not is_valid:
                messagebox.showerror("Ошибка", "Некорректная длительность!")
                return
            
            # Сохранение изменений
            self.workouts[index] = {
                "date": new_date,
                "type": new_type,
                "duration": duration_val
            }
            
            self.save_data()
            self.refresh_table()
            edit_window.destroy()
            messagebox.showinfo("Успех", "Изменения сохранены!")
        
        tk.Button(edit_window, text="Сохранить", bg="#27ae60", fg="white",
                 font=("Arial", 11), command=save_changes).pack(pady=20)
    
    def refresh_table(self):
        """Обновление таблицы с учётом фильтров"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Получение фильтров
        filter_type = self.filter_type_var.get()
        filter_date = self.filter_date_entry.get().strip()
        
        # Фильтрация тренировок
        filtered_workouts = []
        for workout in self.workouts:
            # Фильтр по типу
            if filter_type != "Все" and workout["type"] != filter_type:
                continue
            
            # Фильтр по дате
            if filter_date and not workout["date"].startswith(filter_date):
                continue
            
            filtered_workouts.append(workout)
        
        # Заполнение таблицы
        for i, workout in enumerate(filtered_workouts):
            self.tree.insert("", tk.END, text=str(self.workouts.index(workout)),
                            values=(workout["date"], workout["type"], f"{workout['duration']}"))
        
        # Обновление статистики
        self.update_stats(filtered_workouts)
    
    def update_stats(self, workouts_list=None):
        """Обновление статистики"""
        if workouts_list is None:
            workouts_list = self.workouts
        
        total = len(workouts_list)
        total_duration = sum(w["duration"] for w in workouts_list)
        avg_duration = total_duration / total if total > 0 else 0
        
        self.total_count_label.config(text=f"Всего тренировок: {total}")
        self.total_duration_label.config(text=f"Общая длительность: {total_duration} мин")
        self.avg_duration_label.config(text=f"Средняя длительность: {avg_duration:.1f} мин")
    
    def reset_filters(self):
        """Сброс всех фильтров"""
        self.filter_type_var.set("Все")
        self.filter_date_entry.delete(0, tk.END)
        self.refresh_table()
    
    def load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, "r", encoding="utf-8") as f:
                    self.workouts = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.workouts = []
        else:
            # Создание примера данных для демонстрации
            self.workouts = [
                {"date": "2024-12-20", "type": "Бег", "duration": 30},
                {"date": "2024-12-21", "type": "Плавание", "duration": 45},
                {"date": "2024-12-22", "type": "Силовая", "duration": 60},
            ]
            self.save_data()
    
    def save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(self.workouts, f, ensure_ascii=False, indent=4)
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить данные: {str(e)}")


def main():
    """Главная функция запуска приложения"""
    root = tk.Tk()
    app = TrainingPlanner(root)
    root.mainloop()


if __name__ == "__main__":
    main()