from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QFrame)
from PyQt6.QtCore import Qt

class PreviewWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 1. Preview Area (Before/After)
        preview_container = QHBoxLayout()
        
        # Before View
        self.before_view = QLabel("Original Video")
        self.before_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.before_view.setStyleSheet("background-color: black; color: white; border: 1px solid #444;")
        self.before_view.setMinimumSize(320, 180)
        
        # After View
        self.after_view = QLabel("AI Edited Video")
        self.after_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.after_view.setStyleSheet("background-color: black; color: white; border: 1px solid #444;")
        self.after_view.setMinimumSize(320, 180)

        preview_container.addWidget(self.before_view)
        preview_container.addWidget(self.after_view)
        layout.addLayout(preview_container)

        # 2. Playback Controls
        controls_layout = QHBoxLayout()
        self.play_btn = QPushButton("▶ Play")
        self.magic_wand_btn = QPushButton("✨ Magic Edit")
        self.magic_wand_btn.setStyleSheet("background-color: #7b1fa2; color: white; font-weight: bold;")
        
        controls_layout.addWidget(self.play_btn)
        controls_layout.addStretch()
        controls_layout.addWidget(self.magic_wand_btn)
        
        layout.addLayout(controls_layout)
        self.setLayout(layout)
