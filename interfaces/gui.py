"""
GUI Interface for Gemini Chatbot using PyQt6

This is the pretty face of my chatbot!
"""

import sys
from datetime import datetime
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QTextEdit, QLineEdit, QPushButton, 
                            QLabel, QListWidget, QTabWidget, QMessageBox)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QTextCursor

class ChatWorker(QThread):
    #background worker so the GUI doesn't freeze while waiting for responses
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, chatbot, message):
        super().__init__()
        self.chatbot = chatbot
        self.message = message
        
    def run(self):
        try:
            response = self.chatbot.generate_response(self.message)
            self.response_ready.emit(response)
        except Exception as e:
            self.error_occurred.emit(str(e))

class GUIInterface:
    # the window manager, gets everything up and running
    
    def __init__(self, chatbot):
        self.chatbot = chatbot
        self.app = None
        self.window = None
        
    def run(self):
        #launching the GUI
        self.app = QApplication(sys.argv)
        self.app.setStyle('Fusion')
        self.window = ChatWindow(self.chatbot)
        self.window.show()
        sys.exit(self.app.exec())

class ChatWindow(QMainWindow):
    # this is the main chat window where all the action happens
    
    def __init__(self, chatbot):
        super().__init__()
        self.chatbot = chatbot
        self.worker = None
        self.init_ui()
        
    def init_ui(self):
        # building the window layout
        self.setWindowTitle("Gemini Chatbot Pro")
        self.setGeometry(100, 100, 1000, 700)
        
        # central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(10, 10, 10, 10)
        
        # chat area (on the left side)
        chat_widget = QWidget()
        chat_layout = QVBoxLayout(chat_widget)
        chat_layout.setSpacing(10)
        
        # title
        title = QLabel("Gemini Chatbot Pro")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #0078d4; padding: 10px; background-color: #e3f2fd; border-radius: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chat_layout.addWidget(title)
        
        # chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Arial", 11))
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: white;
                color: #333333;
                border: 1px solid #cccccc;
                border-radius: 10px;
                padding: 15px;
                font-size: 14px;
                line-height: 1.5;
            }
        """)
        chat_layout.addWidget(self.chat_display, 1)
        
        # input area:
        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)
        
        self.message_input = QLineEdit()
        self.message_input.setPlaceholderText("Type your message here...")
        self.message_input.setFont(QFont("Arial", 11))
        self.message_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                color: #333333;
                border: 2px solid #0078d4;
                border-radius: 20px;
                padding: 12px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #005a9e;
                background-color: #f0f8ff;
            }
        """)
        self.message_input.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.message_input, 1)
        
        send_btn = QPushButton("Send")
        send_btn.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        send_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border: none;
                border-radius: 20px;
                padding: 12px 25px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #005a9e;
            }
            QPushButton:pressed {
                background-color: #004578;
            }
            QPushButton:disabled {
                background-color: #cccccc;
            }
        """)
        send_btn.clicked.connect(self.send_message)
        self.send_btn = send_btn
        input_layout.addWidget(send_btn)
        
        chat_layout.addLayout(input_layout)
        
        main_layout.addWidget(chat_widget, 3)
        
        # sidebar (on the right side) for memory display
        sidebar = QTabWidget()
        sidebar.setMaximumWidth(300)
        sidebar.setStyleSheet("""
            QTabWidget::pane {
                background-color: white;
                border: 1px solid #cccccc;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #e0e0e0;
                padding: 8px 15px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #0078d4;
                color: white;
            }
        """)
        
        # the bot's memory tab
        memory_tab = QWidget()
        memory_layout = QVBoxLayout(memory_tab)
        
        memory_label = QLabel("Bot Memory")
        memory_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        memory_layout.addWidget(memory_label)
        
        self.memory_list = QListWidget()
        self.memory_list.setStyleSheet("""
            QListWidget {
                background-color: white;
                color: #333333;
                border: 1px solid #cccccc;
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
            }
        """)
        memory_layout.addWidget(self.memory_list)
        
        clear_btn = QPushButton("Clear Memory")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #d32f2f;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #b71c1c;
            }
        """)
        clear_btn.clicked.connect(self.clear_memory)
        memory_layout.addWidget(clear_btn)
        
        sidebar.addTab(memory_tab, "Memory")
        
        main_layout.addWidget(sidebar, 1)
        
        # status bar at the bottom
        self.statusBar().showMessage("Ready")
        
        # let the bot say hello!
        self.display_message("Hello! How can I help you today?", is_user=False)
        
    def send_message(self):
        #grabing the message and sending it off to the chatbot
        message = self.message_input.text().strip()
        if not message:
            return
        
        self.display_message(message, is_user=True)
        self.message_input.clear()
        
        # disabling the input while the bot is thinking
        self.message_input.setEnabled(False)
        self.send_btn.setEnabled(False)
        self.statusBar().showMessage("Thinking...")
        
        # starting the background thread so GUI stays responsive
        self.worker = ChatWorker(self.chatbot, message)
        self.worker.response_ready.connect(self.handle_response)
        self.worker.error_occurred.connect(self.handle_error)
        self.worker.finished.connect(self.on_worker_finished)
        self.worker.start()
        
    def handle_response(self, response):
        #showing the bot's response
        self.display_message(response, is_user=False)
        self.statusBar().showMessage("Ready")
        self.update_memory_display()
        
    def handle_error(self, error):
        #showing any errors
        self.display_message(f"Error: {error}", is_user=False)
        self.statusBar().showMessage("Error occurred")
        
    def on_worker_finished(self):
        #re-enabling input once the bot is done
        self.message_input.setEnabled(True)
        self.send_btn.setEnabled(True)
        self.message_input.setFocus()
        
    def display_message(self, message, is_user=True):
        #adding a message to the chat window with nice colors
        timestamp = datetime.now().strftime("%H:%M")
        
        if is_user:
            # blue bubble for the user messages
            self.chat_display.append(f'<div style="margin: 10px 0; padding: 10px; background-color: #e3f2fd; border-left: 4px solid #0078d4; border-radius: 5px;">'
                                    f'<b><span style="color: #0078d4;">[{timestamp}] You:</span></b><br>'
                                    f'<span style="color: #333333;">{message}</span></div>')
        else:
            # green bubble for bot messages
            self.chat_display.append(f'<div style="margin: 10px 0; padding: 10px; background-color: #f1f8e9; border-left: 4px solid #4caf50; border-radius: 5px;">'
                                    f'<b><span style="color: #4caf50;">[{timestamp}] Gemini:</span></b><br>'
                                    f'<span style="color: #333333;">{message}</span></div>')
        
        # auto scroll to the bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
        
    def update_memory_display(self):
        #showing what the bot remembers in the sidebar
        self.memory_list.clear()
        
        if hasattr(self.chatbot, 'memory_manager') and self.chatbot.memory_manager:
            memory_data = self.chatbot.memory_manager.memory_data
            
            if self.chatbot.username in memory_data:
                user_data = memory_data[self.chatbot.username]
                
                if user_data.get("interests"):
                    self.memory_list.addItem("Interests:")
                    for interest in user_data["interests"][-5:]:
                        self.memory_list.addItem(f"  • {interest}")
                
                if user_data.get("topics"):
                    self.memory_list.addItem("\nTopics:")
                    for topic in user_data["topics"][-5:]:
                        self.memory_list.addItem(f"  • {topic}")
                
                if user_data.get("conversations"):
                    self.memory_list.addItem(f"\nTotal conversations: {len(user_data['conversations'])}")
            else:
                self.memory_list.addItem("No memories stored yet")
        
    def clear_memory(self):
        #asking for confirmation before wiping the bot's memory
        reply = QMessageBox.question(
            self,
            "Clear Memory",
            "Are you sure you want to clear all memories?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.chatbot.clear_memory()
            self.update_memory_display()
            self.statusBar().showMessage("Memory cleared")
            self.display_message("Memory cleared successfully!", is_user=False)