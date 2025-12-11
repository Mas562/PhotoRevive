"""
Main window for PhotoRevive application
"""

import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QFileDialog, QMessageBox, QStackedWidget,
    QMenuBar, QMenu, QStatusBar, QLabel, QPushButton
)
from PySide6.QtCore import Qt, QThread, Signal, Slot
from PySide6.QtGui import QAction, QKeySequence, QPixmap, QImage

from .components import DropZone, ImageViewer, ComparisonSlider, ToolPanel
from .styles import get_stylesheet
from core.restorer import PhotoRestorer
from utils.image_utils import load_image, save_image
from utils.file_handler import FileHandler


class ProcessingThread(QThread):
    """Background thread for image processing."""

    progress = Signal(int, str)
    finished = Signal(object)
    error = Signal(str)

    def __init__(self, restorer, image, settings):
        super().__init__()
        self.restorer = restorer
        self.image = image
        self.settings = settings

    def run(self):
        """Run processing in background."""
        try:
            result = self.restorer.restore(
                self.image,
                self.settings,
                progress_callback=self.progress.emit
            )
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PhotoRevive - AI Photo Restoration")
        self.setMinimumSize(1200, 800)

        # State
        self.original_image = None
        self.restored_image = None
        self.current_file_path = None
        self.history = []
        self.history_index = -1

        # Initialize restorer
        self.restorer = PhotoRestorer()
        self.processing_thread = None

        # Setup UI
        self.setup_ui()
        self.setup_menu()
        self.setup_statusbar()
        self.setStyleSheet(get_stylesheet())

    def setup_ui(self):
        """Setup the main UI layout."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Splitter for resizable panels
        splitter = QSplitter(Qt.Horizontal)

        # Left panel - Image display
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(20, 20, 20, 20)

        # Stacked widget for different views
        self.view_stack = QStackedWidget()

        # Drop zone (initial state)
        self.drop_zone = DropZone()
        self.drop_zone.file_dropped.connect(self.load_image)
        self.drop_zone.clicked.connect(self.open_file_dialog)
        self.view_stack.addWidget(self.drop_zone)

        # Image viewer
        self.image_viewer = ImageViewer()
        self.view_stack.addWidget(self.image_viewer)

        # Comparison slider
        self.comparison_slider = ComparisonSlider()
        self.view_stack.addWidget(self.comparison_slider)

        left_layout.addWidget(self.view_stack)

        # View controls
        controls_layout = QHBoxLayout()

        self.view_original_btn = QPushButton("📷 Original")
        self.view_original_btn.setObjectName("secondaryButton")
        self.view_original_btn.clicked.connect(self.show_original)
        self.view_original_btn.setEnabled(False)

        self.view_restored_btn = QPushButton("✨ Restored")
        self.view_restored_btn.setObjectName("secondaryButton")
        self.view_restored_btn.clicked.connect(self.show_restored)
        self.view_restored_btn.setEnabled(False)

        self.view_compare_btn = QPushButton("🔄 Compare")
        self.view_compare_btn.setObjectName("secondaryButton")
        self.view_compare_btn.clicked.connect(self.show_comparison)
        self.view_compare_btn.setEnabled(False)

        self.save_btn = QPushButton("💾 Save")
        self.save_btn.clicked.connect(self.save_result)
        self.save_btn.setEnabled(False)

        controls_layout.addWidget(self.view_original_btn)
        controls_layout.addWidget(self.view_restored_btn)
        controls_layout.addWidget(self.view_compare_btn)
        controls_layout.addStretch()
        controls_layout.addWidget(self.save_btn)

        left_layout.addLayout(controls_layout)

        # Right panel - Tools
        self.tool_panel = ToolPanel()
        self.tool_panel.setFixedWidth(350)
        self.tool_panel.setObjectName("sidePanel")
        self.tool_panel.process_btn.clicked.connect(self.start_processing)
        self.tool_panel.process_btn.setEnabled(False)

        splitter.addWidget(left_panel)
        splitter.addWidget(self.tool_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 0)

        main_layout.addWidget(splitter)

    def setup_menu(self):
        """Setup menu bar."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        open_action = QAction("&Open", self)
        open_action.setShortcut(QKeySequence.Open)
        open_action.triggered.connect(self.open_file_dialog)
        file_menu.addAction(open_action)

        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.Save)
        save_action.triggered.connect(self.save_result)
        file_menu.addAction(save_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Edit menu
        edit_menu = menubar.addMenu("&Edit")

        undo_action = QAction("&Undo", self)
        undo_action.setShortcut(QKeySequence.Undo)
        undo_action.triggered.connect(self.undo)
        edit_menu.addAction(undo_action)

        redo_action = QAction("&Redo", self)
        redo_action.setShortcut(QKeySequence.Redo)
        redo_action.triggered.connect(self.redo)
        edit_menu.addAction(redo_action)

        # View menu
        view_menu = menubar.addMenu("&View")

        fit_action = QAction("&Fit to Window", self)
        fit_action.setShortcut("Ctrl+0")
        fit_action.triggered.connect(
            lambda: self.image_viewer.fit_in_view()
        )
        view_menu.addAction(fit_action)

        # Help menu
        help_menu = menubar.addMenu("&Help")

        about_action = QAction("&About", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def setup_statusbar(self):
        """Setup status bar."""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        self.status_label = QLabel("Ready")
        self.statusbar.addWidget(self.status_label)

        self.size_label = QLabel()
        self.statusbar.addPermanentWidget(self.size_label)

    def open_file_dialog(self):
        """Open file dialog to select image."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Image",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.webp);;All Files (*)"
        )
        if file_path:
            self.load_image(file_path)

    def load_image(self, file_path: str):
        """Load image from file path."""
        try:
            self.original_image = load_image(file_path)
            self.current_file_path = file_path
            self.restored_image = None

            # Update UI
            self.image_viewer.set_image(self.original_image)
            self.view_stack.setCurrentWidget(self.image_viewer)

            # Enable controls
            self.tool_panel.process_btn.setEnabled(True)
            self.view_original_btn.setEnabled(True)
            self.view_restored_btn.setEnabled(False)
            self.view_compare_btn.setEnabled(False)
            self.save_btn.setEnabled(False)

            # Update status
            h, w = self.original_image.shape[:2]
            self.status_label.setText(f"Loaded: {os.path.basename(file_path)}")
            self.size_label.setText(f"{w} × {h} px")

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load image:\n{str(e)}")

    def start_processing(self):
        """Start image restoration process."""
        if self.original_image is None:
            return

        settings = self.tool_panel.get_settings()

        self.tool_panel.set_processing(True)
        self.status_label.setText("Processing...")

        # Create and start processing thread
        self.processing_thread = ProcessingThread(
            self.restorer,
            self.original_image.copy(),
            settings
        )
        self.processing_thread.progress.connect(self.on_progress)
        self.processing_thread.finished.connect(self.on_processing_finished)
        self.processing_thread.error.connect(self.on_processing_error)
        self.processing_thread.start()

    @Slot(int, str)
    def on_progress(self, value: int, status: str):
        """Handle progress updates."""
        self.tool_panel.set_progress(value, status)
        self.status_label.setText(status)

    @Slot(object)
    def on_processing_finished(self, result):
        """Handle processing completion."""
        self.restored_image = result

        # Add to history
        self.history = self.history[:self.history_index + 1]
        self.history.append(result.copy())
        self.history_index = len(self.history) - 1

        # Update UI
        self.tool_panel.set_processing(False)
        self.image_viewer.set_image(result)

        self.view_restored_btn.setEnabled(True)
        self.view_compare_btn.setEnabled(True)
        self.save_btn.setEnabled(True)

        self.status_label.setText("Restoration complete!")

    @Slot(str)
    def on_processing_error(self, error: str):
        """Handle processing error."""
        self.tool_panel.set_processing(False)
        self.status_label.setText("Error during processing")
        QMessageBox.critical(self, "Processing Error", error)

    def show_original(self):
        """Show original image."""
        if self.original_image is not None:
            self.image_viewer.set_image(self.original_image)
            self.view_stack.setCurrentWidget(self.image_viewer)

    def show_restored(self):
        """Show restored image."""
        if self.restored_image is not None:
            self.image_viewer.set_image(self.restored_image)
            self.view_stack.setCurrentWidget(self.image_viewer)

    def show_comparison(self):
        """Show before/after comparison."""
        if self.original_image is not None and self.restored_image is not None:
            self.comparison_slider.set_images(
                self.original_image,
                self.restored_image
            )
            self.view_stack.setCurrentWidget(self.comparison_slider)

    def save_result(self):
        """Save restored image."""
        if self.restored_image is None:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Restored Image",
            "",
            "PNG (*.png);;JPEG (*.jpg);;All Files (*)"
        )

        if file_path:
            try:
                save_image(self.restored_image, file_path)
                self.status_label.setText(f"Saved: {os.path.basename(file_path)}")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save image:\n{str(e)}")

    def undo(self):
        """Undo last operation."""
        if self.history_index > 0:
            self.history_index -= 1
            self.restored_image = self.history[self.history_index].copy()
            self.image_viewer.set_image(self.restored_image)

    def redo(self):
        """Redo last undone operation."""
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.restored_image = self.history[self.history_index].copy()
            self.image_viewer.set_image(self.restored_image)

    def show_about(self):
        """Show about dialog."""
        QMessageBox.about(
            self,
            "About PhotoRevive",
            """<h2>PhotoRevive</h2>
            <p>Version 1.0.0</p>
            <p>AI-Powered Old Photo Restoration Tool</p>
            <p>Restore, enhance, and colorize your precious memories.</p>
            <p><a href="https://github.com/Mas562/PhotoRevive">GitHub Repository</a></p>
            """
        )