from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton, 
                             QLineEdit, QListWidget, QGroupBox, QHBoxLayout, QFileDialog)
from PyQt6.QtCore import Qt, pyqtSignal
import os

class InputPanel(QWidget):
    videos_updated = pyqtSignal(list)  # Signal when video list changes (list of paths)
    music_selected = pyqtSignal(str)   # Signal when music is selected

    def __init__(self):
        super().__init__()
        self.video_paths = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # 1. Drag and Drop Zone / Select Video
        self.drop_zone = QLabel("Drag & Drop Videos Here\n(or Click to Add)")
        self.drop_zone.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_zone.setStyleSheet("""
            QLabel {
                border: 2px dashed #666;
                border-radius: 10px;
                padding: 20px;
                background-color: #2a2a2a;
                color: #aaa;
            }
        """)
        self.drop_zone.setAcceptDrops(True)
        # Enable click to select
        self.drop_zone.mousePressEvent = self.open_file_dialog
        layout.addWidget(self.drop_zone)

        # 1b. Video List
        self.video_list_widget = QListWidget()
        self.video_list_widget.setFixedHeight(100)
        self.video_list_widget.setStyleSheet("background-color: #1e1e1e; border: 1px solid #444;")
        layout.addWidget(self.video_list_widget)

        # 1c. Load Demo Button
        self.demo_btn = QPushButton("📂 Load Demo Assets")
        self.demo_btn.setStyleSheet("background-color: #444; color: white; padding: 5px;")
        self.demo_btn.clicked.connect(self.load_demo_assets)
        layout.addWidget(self.demo_btn)

        # 2. URL Import
        url_group = QGroupBox("Import URL")
        url_layout = QVBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("YouTube/Twitch URL...")
        import_btn = QPushButton("Import")
        url_layout.addWidget(self.url_input)
        url_layout.addWidget(import_btn)
        url_group.setLayout(url_layout)
        layout.addWidget(url_group)

        # 3. Select Music
        music_group = QGroupBox("Select Music")
        music_layout = QVBoxLayout()
        self.music_btn = QPushButton("🎵 Choose Music Track")
        self.music_btn.clicked.connect(self.open_music_dialog)
        self.music_label = QLabel("No music selected")
        music_layout.addWidget(self.music_btn)
        music_layout.addWidget(self.music_label)
        music_group.setLayout(music_layout)
        layout.addWidget(music_group)

        # 4. Recent Projects
        recent_group = QGroupBox("Recent Projects")
        recent_layout = QVBoxLayout()
        self.recent_list = QListWidget()
        self.recent_list.addItems(["Project A", "Project B", "Podcast Ep 1"])
        recent_layout.addWidget(self.recent_list)
        recent_group.setLayout(recent_layout)
        layout.addWidget(recent_group)

        layout.addStretch()
        self.setLayout(layout)

    def open_file_dialog(self, event):
        file_paths, _ = QFileDialog.getOpenFileNames(self, "Select Videos", "", "Video Files (*.mp4 *.mov *.avi)")
        if file_paths:
            self.add_videos(file_paths)

    def add_videos(self, paths):
        for path in paths:
            if path not in self.video_paths:
                self.video_paths.append(path)
                self.video_list_widget.addItem(os.path.basename(path))
        
        self.videos_updated.emit(self.video_paths)
        self.drop_zone.setText(f"{len(self.video_paths)} videos selected")

    def open_music_dialog(self):
        # Default to Assets/music if it exists
        start_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Assets', 'music'))
        if not os.path.exists(start_dir):
            start_dir = ""
            
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Music", start_dir, "Audio Files (*.mp3 *.wav *.m4a)")
        if file_path:
            self.music_selected.emit(file_path)
            self.music_label.setText(os.path.basename(file_path))

    def load_demo_assets(self):
        # Load BigBuckBunny and Test_Song_1
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Assets'))
        
        # Videos
        broll_dir = os.path.join(base_dir, 'broll_library')
        videos = []
        if os.path.exists(broll_dir):
            for f in os.listdir(broll_dir):
                if f.endswith('.mp4'):
                    videos.append(os.path.join(broll_dir, f))
        
        if videos:
            self.add_videos(videos)
            
        # Music
        music_dir = os.path.join(base_dir, 'music')
        if os.path.exists(music_dir):
            for f in os.listdir(music_dir):
                if f.endswith('.mp3'):
                    music_path = os.path.join(music_dir, f)
                    self.music_selected.emit(music_path)
                    self.music_label.setText(os.path.basename(music_path))
                    break # Just take the first one

    # Drag and Drop events
    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.accept()
        else:
            event.ignore()

    def dropEvent(self, event):
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if files:
            video_files = [f for f in files if f.lower().endswith(('.mp4', '.mov', '.avi'))]
            if video_files:
                self.add_videos(video_files)
