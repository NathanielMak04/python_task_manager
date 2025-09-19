import json
import os
from datetime import datetime
from PyQt6.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                            QWidget, QPushButton, QLineEdit, QTextEdit, QListWidget, 
                            QListWidgetItem, QLabel, QComboBox, QDateEdit, QMessageBox,
                            QDialog, QFormLayout, QDialogButtonBox, QSplitter)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont

class TaskManager:
    def __init__(self, filename="tasks.json"):
        self.filename = filename
        self.tasks = self.load_tasks()

    def load_tasks(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_tasks(self):
        with open(self.filename, 'w') as f:
            json.dump(self.tasks, f, indent=2)

    def add_task(self, title, description, due_date=None):
        task = {
            "id": len(self.tasks) + 1,
            "title": title,
            "description": description,
            "status": "in progress",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "due_date": due_date
        }
        self.tasks.append(task)
        self.save_tasks()
        return task

    def list_tasks(self, status_filter=None):
        if status_filter:
            filtered_tasks = [t for t in self.tasks if t["status"].lower() == status_filter.lower()]
        else:
            filtered_tasks = self.tasks
        return filtered_tasks

    def update_task(self, task_id, **kwargs):
        for task in self.tasks:
            if task["id"] == task_id:
                for key, value in kwargs.items():
                    if key in task and value is not None:
                        task[key] = value
                self.save_tasks()
                return task
        return None

    def delete_task(self, task_id):
        for i, task in enumerate(self.tasks):
            if task['id'] == task_id:
                deleted_task = self.tasks.pop(i)
                self.save_tasks()
                return deleted_task
        return None

    def get_task(self, task_id):
        for task in self.tasks:
            if task["id"] == task_id:
                return task
        return None

    def get_next_id(self):
        if not self.tasks:
            return 1
        return max(task["id"] for task in self.tasks) + 1


class TaskDialog(QDialog):
    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task
        self.setWindowTitle("Add Task" if task is None else "Edit Task")
        self.setModal(True)
        self.resize(400, 300)
        
        layout = QFormLayout()
        
        self.title_edit = QLineEdit()
        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(100)
        self.status_combo = QComboBox()
        self.status_combo.addItems(["in progress", "completed", "pending", "cancelled"])
        self.due_date_edit = QDateEdit()
        self.due_date_edit.setDate(QDate.currentDate())
        self.due_date_edit.setCalendarPopup(True)
        
        layout.addRow("Title:", self.title_edit)
        layout.addRow("Description:", self.description_edit)
        layout.addRow("Status:", self.status_combo)
        layout.addRow("Due Date:", self.due_date_edit)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        
        layout.addRow(buttons)
        self.setLayout(layout)
        
        if task:
            self.title_edit.setText(task.get("title", ""))
            self.description_edit.setPlainText(task.get("description", ""))
            self.status_combo.setCurrentText(task.get("status", "in progress"))
            if task.get("due_date"):
                try:
                    due_date = datetime.strptime(task["due_date"], "%Y-%m-%d").date()
                    self.due_date_edit.setDate(due_date)
                except:
                    pass
    
    def get_task_data(self):
        return {
            "title": self.title_edit.text().strip(),
            "description": self.description_edit.toPlainText().strip(),
            "status": self.status_combo.currentText(),
            "due_date": self.due_date_edit.date().toString("yyyy-MM-dd")
        }


class TaskManagerGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.task_manager = TaskManager()
        self.init_ui()
        self.refresh_task_list()
    
    def init_ui(self):
        self.setWindowTitle("Task Manager")
        self.setGeometry(100, 100, 800, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Header
        header_layout = QHBoxLayout()
        title_label = QLabel("Task Manager")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        
        # Filter controls
        filter_layout = QHBoxLayout()
        filter_label = QLabel("Filter by status:")
        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "in progress", "completed", "pending", "cancelled"])
        self.status_filter.currentTextChanged.connect(self.refresh_task_list)
        
        filter_layout.addWidget(filter_label)
        filter_layout.addWidget(self.status_filter)
        filter_layout.addStretch()
        
        # Task list
        self.task_list = QListWidget()
        self.task_list.itemClicked.connect(self.on_task_selected)
        
        # Buttons
        button_layout = QHBoxLayout()
        self.add_button = QPushButton("Add Task")
        self.edit_button = QPushButton("Edit Task")
        self.delete_button = QPushButton("Delete Task")
        self.refresh_button = QPushButton("Refresh")
        
        self.add_button.clicked.connect(self.add_task)
        self.edit_button.clicked.connect(self.edit_task)
        self.delete_button.clicked.connect(self.delete_task)
        self.refresh_button.clicked.connect(self.refresh_task_list)
        
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()
        
        # Task details
        details_label = QLabel("Task Details:")
        details_font = QFont()
        details_font.setBold(True)
        details_label.setFont(details_font)
        
        self.task_details = QTextEdit()
        self.task_details.setReadOnly(True)
        self.task_details.setMaximumHeight(150)
        
        # Add to main layout
        main_layout.addLayout(header_layout)
        main_layout.addLayout(filter_layout)
        main_layout.addWidget(self.task_list)
        main_layout.addLayout(button_layout)
        main_layout.addWidget(details_label)
        main_layout.addWidget(self.task_details)
    
    def refresh_task_list(self):
        self.task_list.clear()
        status_filter = self.status_filter.currentText()
        
        if status_filter == "All":
            tasks = self.task_manager.list_tasks()
        else:
            tasks = self.task_manager.list_tasks(status_filter)
        
        for task in tasks:
            item_text = f"ID: {task['id']} - {task['title']} ({task['status']})"
            if task.get('due_date'):
                item_text += f" - Due: {task['due_date']}"
            
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, task['id'])
            self.task_list.addItem(item)
    
    def on_task_selected(self, item):
        task_id = item.data(Qt.ItemDataRole.UserRole)
        task = self.task_manager.get_task(task_id)
        
        if task:
            details = f"ID: {task['id']}\n"
            details += f"Title: {task['title']}\n"
            details += f"Description: {task['description']}\n"
            details += f"Status: {task['status']}\n"
            details += f"Created: {task['created_at']}\n"
            if task.get('due_date'):
                details += f"Due Date: {task['due_date']}\n"
            
            self.task_details.setPlainText(details)
    
    def add_task(self):
        dialog = TaskDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            task_data = dialog.get_task_data()
            if task_data['title']:
                task_data['id'] = self.task_manager.get_next_id()
                task_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.task_manager.tasks.append(task_data)
                self.task_manager.save_tasks()
                self.refresh_task_list()
                QMessageBox.information(self, "Success", "Task added successfully!")
            else:
                QMessageBox.warning(self, "Warning", "Please enter a task title.")
    
    def edit_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task to edit.")
            return
        
        task_id = current_item.data(Qt.ItemDataRole.UserRole)
        task = self.task_manager.get_task(task_id)
        
        if task:
            dialog = TaskDialog(self, task)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                task_data = dialog.get_task_data()
                if task_data['title']:
                    self.task_manager.update_task(task_id, **task_data)
                    self.refresh_task_list()
                    QMessageBox.information(self, "Success", "Task updated successfully!")
                else:
                    QMessageBox.warning(self, "Warning", "Please enter a task title.")
    
    def delete_task(self):
        current_item = self.task_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a task to delete.")
            return
        
        task_id = current_item.data(Qt.ItemDataRole.UserRole)
        task = self.task_manager.get_task(task_id)
        
        if task:
            reply = QMessageBox.question(self, "Confirm Delete", 
                                       f"Are you sure you want to delete task '{task['title']}'?",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if reply == QMessageBox.StandardButton.Yes:
                self.task_manager.delete_task(task_id)
                self.refresh_task_list()
                self.task_details.clear()
                QMessageBox.information(self, "Success", "Task deleted successfully!")


def main():
    app = QApplication([])
    window = TaskManagerGUI()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()

        