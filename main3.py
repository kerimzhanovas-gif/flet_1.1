import flet as ft
import json
import os
from datetime import datetime
import threading
import time

class TodoApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "TODO Ultra Pro Max"
        self.page.window_width = 500
        self.page.window_height = 800
        
        self.tasks = self.load_tasks()
        self.notified_tasks = set()
        
        self.build_ui()
        self.update_tasks()
        
        threading.Thread(target=self.check_deadlines, daemon=True).start()

    def build_ui(self):
        self.task_input = ft.TextField(label="Что нужно сделать?", expand=True)
        self.priority = ft.Dropdown(
            label="Приоритет",
            width=140,
            options=[
                ft.dropdown.Option("Высокий"),
                ft.dropdown.Option("Средний"),
                ft.dropdown.Option("Низкий"),
            ],
        )
        self.deadline_input = ft.TextField(
            label="Дедлайн (ЧЧ:ММ)", 
            hint_text="15:30",
            width=120
        )
        
        self.search_field = ft.TextField(
            label="Поиск задач...", 
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.filter_tasks
        )
        self.stats_text = ft.Text(size=14, color=ft.Colors.BLUE_GREY)

        add_btn = ft.FloatingActionButton(icon=ft.Icons.ADD, on_click=self.add_task)
        self.task_list = ft.Column(scroll=ft.ScrollMode.ALWAYS, expand=True)

        self.page.add(
            ft.Text("Мои Задачи", size=28, weight="bold"),
            self.stats_text,
            ft.Row([self.task_input, add_btn]),
            ft.Row([self.priority, self.deadline_input]),
            ft.Divider(),
            self.search_field,
            self.task_list
        )

    def add_task(self, e):
        if not self.task_input.value or not self.priority.value:
            self.task_input.error_text = "Заполните поля"
            self.page.update()
            return

        new_task = {
            "title": self.task_input.value,
            "priority": self.priority.value,
            "completed": False,
            "deadline": self.deadline_input.value if self.deadline_input.value else None
        }

        self.tasks.append(new_task)
        self.save_tasks()
        self.task_input.value = ""
        self.deadline_input.value = ""
        self.task_input.error_text = None
        self.update_tasks()

    def update_tasks(self, filter_text=""):
        self.task_list.controls.clear()
        completed_count = 0
        
        for index, task in enumerate(self.tasks):
            if filter_text.lower() not in task["title"].lower():
                continue
            
            if task["completed"]: completed_count += 1
            
            color = {
                "Высокий": ft.Colors.RED_ACCENT,
                "Средний": ft.Colors.ORANGE_700,
                "Низкий": ft.Colors.GREEN_700
            }.get(task["priority"], ft.Colors.BLACK)

            # Исправленный блок отображения текста
            task_text = ft.Text(
                task["title"],
                size=16,
                weight="bold",
                color=color if not task["completed"] else ft.Colors.GREY_400,
                italic=task["completed"] # Используем курсив вместо зачеркивания для совместимости
            )

            task_row = ft.Container(
                content=ft.Row(
                    [
                        ft.Checkbox(
                            value=task["completed"],
                            on_change=lambda e, i=index: self.toggle_complete(i)
                        ),
                        ft.Column([
                            task_text,
                            ft.Text(f"Срок: {task['deadline'] if task['deadline'] else '—'}", size=12)
                        ], expand=True),
                        ft.IconButton(
                            icon=ft.Icons.DELETE_OUTLINE,
                            icon_color=ft.Colors.RED_400,
                            on_click=lambda e, i=index: self.delete_task(i)
                        )
                    ]
                ),
                padding=5,
                border=ft.border.all(1, ft.Colors.BLACK12),
                border_radius=10
            )
            self.task_list.controls.append(task_row)

        total = len(self.tasks)
        self.stats_text.value = f"Всего: {total} | Выполнено: {completed_count} | В работе: {total - completed_count}"
        self.page.update()

    def toggle_complete(self, index):
        self.tasks[index]["completed"] = not self.tasks[index]["completed"]
        self.save_tasks()
        self.update_tasks()

    def delete_task(self, index):
        self.tasks.pop(index)
        self.save_tasks()
        self.update_tasks()

    def filter_tasks(self, e):
        self.update_tasks(self.search_field.value)

    def save_tasks(self):
        with open("tasks.json", "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=4)

    def load_tasks(self):
        if os.path.exists("tasks.json"):
            with open("tasks.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def check_deadlines(self):
        while True:
            now = datetime.now().strftime("%H:%M")
            for task in self.tasks:
                if (not task["completed"] and 
                    task["deadline"] == now and 
                    task["title"] not in self.notified_tasks):
                    
                    self.show_deadline_alert(task["title"])
                    self.notified_tasks.add(task["title"])
            time.sleep(20)

    def show_deadline_alert(self, title):
        def close_dlg(e):
            alert.open = False
            self.page.update()

        alert = ft.AlertDialog(
            title=ft.Text("ДЕДЛАЙН!"),
            content=ft.Text(f"Пора делать: {title}"),
            actions=[ft.TextButton("Понял", on_click=close_dlg)],
        )
        self.page.overlay.append(alert)
        alert.open = True
        self.page.update()

def main(page: ft.Page):
    TodoApp(page)

if __name__ == "__main__":
    ft.app(target=main)