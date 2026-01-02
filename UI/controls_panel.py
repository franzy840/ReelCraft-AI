from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QComboBox, 
                             QSlider, QGroupBox, QRadioButton, QButtonGroup)
from PyQt6.QtCore import Qt

class ControlsPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 1. Style Presets
        style_group = QGroupBox("Style Presets")
        style_layout = QVBoxLayout()
        self.style_combo = QComboBox()
        self.style_combo.addItems(["Viral TikTok", "Educational", "Music Video", "Podcast Highlights"])
        style_layout.addWidget(self.style_combo)
        style_group.setLayout(style_layout)
        layout.addWidget(style_group)

        # 2. Customization Sliders
        sliders_group = QGroupBox("Customization")
        sliders_layout = QVBoxLayout()

        sliders_layout.addWidget(QLabel("Energy Level (Calm -> Hype)"))
        self.energy_slider = QSlider(Qt.Orientation.Horizontal)
        sliders_layout.addWidget(self.energy_slider)

        sliders_layout.addWidget(QLabel("Cut Pace (Slow -> Rapid)"))
        self.pace_slider = QSlider(Qt.Orientation.Horizontal)
        sliders_layout.addWidget(self.pace_slider)

        sliders_layout.addWidget(QLabel("B-roll Intensity"))
        self.broll_slider = QSlider(Qt.Orientation.Horizontal)
        sliders_layout.addWidget(self.broll_slider)

        sliders_layout.addWidget(QLabel("Caption Style (Subtle -> Bold)"))
        self.caption_slider = QSlider(Qt.Orientation.Horizontal)
        sliders_layout.addWidget(self.caption_slider)

        sliders_group.setLayout(sliders_layout)
        layout.addWidget(sliders_group)

        # 3. Magic Features (Placeholders)
        magic_group = QGroupBox("Magic Features")
        magic_layout = QVBoxLayout()
        magic_layout.addWidget(QLabel("AI Director Mode: OFF"))
        # Toggle switch placeholder
        magic_group.setLayout(magic_layout)
        layout.addWidget(magic_group)

        layout.addStretch()
        self.setLayout(layout)
