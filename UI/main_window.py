from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QStatusBar, QFrame)
from PyQt6.QtCore import Qt
from UI.input_panel import InputPanel
from UI.preview_widget import PreviewWidget
from UI.timeline_widget import TimelineWidget
from UI.controls_panel import ControlsPanel
import os

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ReelCraft AI")
        self.resize(1400, 900)
        self.init_ui()

    def init_ui(self):
        # Main container
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Content Area (Left, Center, Right)
        content_layout = QHBoxLayout()

        # 1. Left Panel (Input)
        self.input_panel = InputPanel()
        self.input_panel.setFixedWidth(300)
        content_layout.addWidget(self.input_panel)

        # Separator
        self.add_separator(content_layout)

        # 2. Center Panel (Preview + Timeline)
        center_layout = QVBoxLayout()
        self.preview_widget = PreviewWidget()
        self.timeline_widget = TimelineWidget()
        
        center_layout.addWidget(self.preview_widget, stretch=2)
        center_layout.addWidget(self.timeline_widget, stretch=1)
        content_layout.addLayout(center_layout)

        # Separator
        self.add_separator(content_layout)

        # 3. Right Panel (AI Controls)
        self.controls_panel = ControlsPanel()
        self.controls_panel.setFixedWidth(300)
        content_layout.addWidget(self.controls_panel)

        main_layout.addLayout(content_layout)

        # 4. Bottom Bar (Output)
        bottom_bar = QFrame()
        bottom_bar.setFixedHeight(80)
        bottom_bar.setStyleSheet("background-color: #1e1e1e; border-top: 1px solid #333;")
        bottom_layout = QHBoxLayout(bottom_bar)

        # Export Buttons
        bottom_layout.addWidget(QLabel("Export:"))
        tiktok_btn = QPushButton("TikTok (9:16)")
        shorts_btn = QPushButton("YouTube Shorts (9:16)")
        insta_btn = QPushButton("Instagram (4:5)")
        
        bottom_layout.addWidget(tiktok_btn)
        bottom_layout.addWidget(shorts_btn)
        bottom_layout.addWidget(insta_btn)

        bottom_layout.addStretch()

        # Batch & Schedule
        batch_btn = QPushButton("Batch Process")
        schedule_btn = QPushButton("Schedule Post")
        bottom_layout.addWidget(batch_btn)
        bottom_layout.addWidget(schedule_btn)

        main_layout.addWidget(bottom_bar)

        # Status Bar
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")

        # Connect signals
        self.input_panel.videos_updated.connect(self.handle_videos_update)
        self.input_panel.music_selected.connect(self.handle_music_select)
        
        # Connect Magic Edit Button
        self.preview_widget.magic_wand_btn.clicked.connect(self.start_processing)
        self.preview_widget.play_btn.clicked.connect(self.play_result)
        
        # Initial State
        self.check_ready_state()
        self.preview_widget.play_btn.setEnabled(False)

    def play_result(self):
        if hasattr(self, 'output_video_path') and os.path.exists(self.output_video_path):
            from PyQt6.QtGui import QDesktopServices
            from PyQt6.QtCore import QUrl
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.output_video_path))
        else:
            self.statusBar().showMessage("No output video to play.")

    def add_separator(self, layout):
        line = QFrame()
        line.setFrameShape(QFrame.Shape.VLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("color: #444;")
        layout.addWidget(line)

    def handle_videos_update(self, file_paths):
        self.statusBar().showMessage(f"Loaded {len(file_paths)} videos")
        self.current_videos = file_paths
        
        # Update UI state
        if self.current_videos:
            self.preview_widget.before_view.setText(f"Ready: {os.path.basename(file_paths[0])} (+{len(file_paths)-1} others)")
            # In a real app, we'd load the first frame here
        
        self.check_ready_state()

    def handle_music_select(self, file_path):
        self.statusBar().showMessage(f"Selected music: {file_path}")
        self.current_music = file_path
        self.check_ready_state()

    def check_ready_state(self):
        # Enable Magic Wand if we have both video and music
        is_ready = bool(hasattr(self, 'current_videos') and self.current_videos and \
                   hasattr(self, 'current_music') and self.current_music)
                   
        self.preview_widget.magic_wand_btn.setEnabled(is_ready)
        if is_ready:
            self.preview_widget.magic_wand_btn.setStyleSheet("background-color: #7b1fa2; color: white; font-weight: bold;")
            self.preview_widget.magic_wand_btn.setToolTip("Click to generate AI Reel")
        else:
            self.preview_widget.magic_wand_btn.setStyleSheet("background-color: #444; color: #888;")
            self.preview_widget.magic_wand_btn.setToolTip("Select Video and Music first")

    def start_processing(self):
        print("Start Processing Clicked")
        if hasattr(self, 'current_videos') and hasattr(self, 'current_music') and self.current_videos:
            self.statusBar().showMessage("Analyzing Content & Generating Storyline...")
            
            try:
                # 1. Generate Edit Plan
                print("Generating Edit Plan...")
                from Core.editing_logic import EditingLogic
                editor = EditingLogic()
                clips = editor.generate_reel_plan(self.current_videos, target_duration=15, style="fast_cut")
                
                if not clips:
                    print("No clips generated.")
                    self.statusBar().showMessage("Failed to generate clips. Check video formats.")
                    return

                print(f"Generated {len(clips)} clips. Starting Render...")
                self.statusBar().showMessage(f"Generated plan with {len(clips)} cuts. Stitching...")

                # 2. Render
                from Core.video_processor import VideoProcessor
                processor = VideoProcessor()
                output_path = os.path.join(os.getcwd(), "preview_reel.mp4")
                
                print(f"Rendering to {output_path}...")
                
                # Run export in a separate thread to prevent UI freeze/crash
                from PyQt6.QtCore import QThread, pyqtSignal
                
                class RenderThread(QThread):
                    finished = pyqtSignal(bool)
                    def __init__(self, processor, clips, output_path):
                        super().__init__()
                        self.processor = processor
                        self.clips = clips
                        self.output_path = output_path
                    def run(self):
                        result = self.processor.stitch_clips(self.clips, self.output_path)
                        self.finished.emit(result)

                self.render_thread = RenderThread(processor, clips, output_path)
                self.render_thread.finished.connect(self.on_render_finished)
                self.render_thread.start()
                
            except Exception as e:
                self.statusBar().showMessage(f"Error: {str(e)}")
                print(e)
        else:
             self.statusBar().showMessage("Please select videos and music first!")

    def on_render_finished(self, success):
        output_path = os.path.join(os.getcwd(), "preview_reel.mp4")
        print(f"Render Success: {success}")
        
        if success:
             self.statusBar().showMessage(f"Reel Created! Saved to {output_path}")
             # In a real app, we'd play it in the preview widget
             self.preview_widget.after_view.setText(f"Done!\n{os.path.basename(output_path)}")
             self.preview_widget.play_btn.setEnabled(True)
             # Store output path for playback
             self.output_video_path = output_path
        else:
             self.statusBar().showMessage("Rendering failed.")
