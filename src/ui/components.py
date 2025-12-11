"""
Reusable UI components for PhotoRevive
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QSlider, QFrame, QCheckBox, QGroupBox, QComboBox,
    QGraphicsView, QGraphicsScene, QGraphicsPixmapItem,
    QSizePolicy, QSpacerItem, QProgressBar
)
from PySide6.QtCore import Qt, Signal, QPoint, QRectF
from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QImage
import numpy as np


class DropZone(QFrame):
    """Drag and drop zone for images."""

    file_dropped = Signal(str)
    clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("imageFrame")
        self.setAcceptDrops(True)
        self.setMinimumSize(400, 300)
        self.setup_ui()

    def setup_ui(self):
        """Setup the drop zone UI."""
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # Icon
        self.icon_label = QLabel("📷")
        self.icon_label.setStyleSheet("font-size: 64px;")
        self.icon_label.setAlignment(Qt.AlignCenter)

        # Title
        self.title_label = QLabel("Drop your photo here")
        self.title_label.setObjectName("titleLabel")
        self.title_label.setAlignment(Qt.AlignCenter)

        # Subtitle
        self.subtitle_label = QLabel("or click to browse files")
        self.subtitle_label.setObjectName("subtitleLabel")
        self.subtitle_label.setAlignment(Qt.AlignCenter)

        # Supported formats
        self.formats_label = QLabel("Supports: JPG, PNG, BMP, TIFF, WebP")
        self.formats_label.setObjectName("statusLabel")
        self.formats_label.setAlignment(Qt.AlignCenter)

        layout.addWidget(self.icon_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)
        layout.addSpacing(10)
        layout.addWidget(self.formats_label)

    def dragEnterEvent(self, event):
        """Handle drag enter event."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("""
                QFrame#imageFrame {
                    border: 2px dashed #388bfd;
                    background-color: #1c2128;
                }
            """)

    def dragLeaveEvent(self, event):
        """Handle drag leave event."""
        self.setStyleSheet("")

    def dropEvent(self, event):
        """Handle drop event."""
        self.setStyleSheet("")
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            self.file_dropped.emit(file_path)

    def mousePressEvent(self, event):
        """Handle mouse click."""
        if event.button() == Qt.LeftButton:
            self.clicked.emit()


class ImageViewer(QGraphicsView):
    """Advanced image viewer with zoom and pan."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)

        self.pixmap_item = None
        self.zoom_factor = 1.0

        # Settings
        self.setRenderHint(QPainter.Antialiasing)
        self.setRenderHint(QPainter.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setBackgroundBrush(QColor("#0d1117"))

    def set_image(self, image):
        """Set image from QImage, QPixmap, or numpy array."""
        self.scene.clear()

        if isinstance(image, np.ndarray):
            height, width = image.shape[:2]
            if len(image.shape) == 3:
                bytes_per_line = 3 * width
                qimage = QImage(image.data, width, height,
                               bytes_per_line, QImage.Format_RGB888)
            else:
                bytes_per_line = width
                qimage = QImage(image.data, width, height,
                               bytes_per_line, QImage.Format_Grayscale8)
            pixmap = QPixmap.fromImage(qimage)
        elif isinstance(image, QImage):
            pixmap = QPixmap.fromImage(image)
        elif isinstance(image, QPixmap):
            pixmap = image
        else:
            return

        self.pixmap_item = QGraphicsPixmapItem(pixmap)
        self.scene.addItem(self.pixmap_item)
        self.scene.setSceneRect(QRectF(pixmap.rect()))
        self.fit_in_view()

    def fit_in_view(self):
        """Fit image in view."""
        if self.pixmap_item:
            self.fitInView(self.pixmap_item, Qt.KeepAspectRatio)
            self.zoom_factor = 1.0

    def wheelEvent(self, event):
        """Handle zoom with mouse wheel."""
        factor = 1.15
        if event.angleDelta().y() > 0:
            self.scale(factor, factor)
            self.zoom_factor *= factor
        else:
            self.scale(1/factor, 1/factor)
            self.zoom_factor /= factor


class ComparisonSlider(QWidget):
    """Before/After comparison slider widget."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.before_pixmap = None
        self.after_pixmap = None
        self.slider_position = 0.5
        self.dragging = False

        self.setMinimumSize(400, 300)
        self.setMouseTracking(True)

    def set_images(self, before, after):
        """Set before and after images."""
        if isinstance(before, np.ndarray):
            before = self._numpy_to_pixmap(before)
        if isinstance(after, np.ndarray):
            after = self._numpy_to_pixmap(after)

        self.before_pixmap = before
        self.after_pixmap = after
        self.update()

    def _numpy_to_pixmap(self, array):
        """Convert numpy array to QPixmap."""
        height, width = array.shape[:2]
        if len(array.shape) == 3:
            bytes_per_line = 3 * width
            qimage = QImage(array.data, width, height,
                           bytes_per_line, QImage.Format_RGB888)
        else:
            bytes_per_line = width
            qimage = QImage(array.data, width, height,
                           bytes_per_line, QImage.Format_Grayscale8)
        return QPixmap.fromImage(qimage)

    def paintEvent(self, event):
        """Paint the comparison view."""
        if not self.before_pixmap or not self.after_pixmap:
            return

        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)

        rect = self.rect()
        slider_x = int(rect.width() * self.slider_position)

        # Scale pixmaps to fit
        before_scaled = self.before_pixmap.scaled(
            rect.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        after_scaled = self.after_pixmap.scaled(
            rect.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )

        # Center position
        x_offset = (rect.width() - before_scaled.width()) // 2
        y_offset = (rect.height() - before_scaled.height()) // 2

        # Draw after image (full)
        painter.drawPixmap(x_offset, y_offset, after_scaled)

        # Draw before image (clipped)
        painter.setClipRect(0, 0, slider_x, rect.height())
        painter.drawPixmap(x_offset, y_offset, before_scaled)
        painter.setClipping(False)

        # Draw slider line
        pen = QPen(QColor("#388bfd"), 3)
        painter.setPen(pen)
        painter.drawLine(slider_x, 0, slider_x, rect.height())

        # Draw slider handle
        handle_y = rect.height() // 2
        painter.setBrush(QColor("#388bfd"))
        painter.drawEllipse(QPoint(slider_x, handle_y), 15, 15)

        # Draw arrows
        painter.setPen(QPen(QColor("white"), 2))
        painter.drawText(slider_x - 8, handle_y + 5, "◀▶")

        # Draw labels
        painter.setPen(QColor("white"))
        painter.drawText(20, 30, "Before")
        painter.drawText(rect.width() - 60, 30, "After")

    def mousePressEvent(self, event):
        """Start dragging."""
        if event.button() == Qt.LeftButton:
            self.dragging = True
            self.update_slider_position(event.position().x())

    def mouseMoveEvent(self, event):
        """Update slider while dragging."""
        if self.dragging:
            self.update_slider_position(event.position().x())

    def mouseReleaseEvent(self, event):
        """Stop dragging."""
        self.dragging = False

    def update_slider_position(self, x):
        """Update slider position."""
        self.slider_position = max(0, min(1, x / self.width()))
        self.update()


class ToolPanel(QWidget):
    """Side panel with restoration tools."""

    # Signals
    scratch_removal_changed = Signal(bool)
    colorization_changed = Signal(bool)
    enhancement_changed = Signal(bool)
    face_restoration_changed = Signal(bool)
    enhancement_scale_changed = Signal(int)
    colorization_strength_changed = Signal(float)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        """Setup the tool panel UI."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title = QLabel("🛠️ Restoration Tools")
        title.setObjectName("titleLabel")
        layout.addWidget(title)

        # Scratch Removal
        scratch_group = self._create_tool_group(
            "🔧 Scratch Removal",
            "Remove scratches, cracks, and tears"
        )
        self.scratch_checkbox = QCheckBox("Enable scratch removal")
        self.scratch_checkbox.setChecked(True)
        self.scratch_checkbox.toggled.connect(self.scratch_removal_changed.emit)
        scratch_group.layout().addWidget(self.scratch_checkbox)
        layout.addWidget(scratch_group)

        # Colorization
        color_group = self._create_tool_group(
            "🎨 Colorization",
            "Add color to black & white photos"
        )
        self.color_checkbox = QCheckBox("Enable colorization")
        self.color_checkbox.toggled.connect(self.colorization_changed.emit)
        color_group.layout().addWidget(self.color_checkbox)

        # Colorization strength
        strength_layout = QHBoxLayout()
        strength_layout.addWidget(QLabel("Strength:"))
        self.color_slider = QSlider(Qt.Horizontal)
        self.color_slider.setRange(0, 100)
        self.color_slider.setValue(80)
        self.color_slider.valueChanged.connect(
            lambda v: self.colorization_strength_changed.emit(v / 100)
        )
        strength_layout.addWidget(self.color_slider)
        self.color_value_label = QLabel("80%")
        self.color_slider.valueChanged.connect(
            lambda v: self.color_value_label.setText(f"{v}%")
        )
        strength_layout.addWidget(self.color_value_label)
        color_group.layout().addLayout(strength_layout)
        layout.addWidget(color_group)

        # Enhancement
        enhance_group = self._create_tool_group(
            "✨ Enhancement",
            "Upscale and improve quality"
        )
        self.enhance_checkbox = QCheckBox("Enable enhancement")
        self.enhance_checkbox.setChecked(True)
        self.enhance_checkbox.toggled.connect(self.enhancement_changed.emit)
        enhance_group.layout().addWidget(self.enhance_checkbox)

        # Scale selection
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel("Scale:"))
        self.scale_combo = QComboBox()
        self.scale_combo.addItems(["2x", "4x", "8x"])
        self.scale_combo.setCurrentIndex(1)
        self.scale_combo.currentIndexChanged.connect(
            lambda i: self.enhancement_scale_changed.emit([2, 4, 8][i])
        )
        scale_layout.addWidget(self.scale_combo)
        scale_layout.addStretch()
        enhance_group.layout().addLayout(scale_layout)
        layout.addWidget(enhance_group)

        # Face Restoration
        face_group = self._create_tool_group(
            "👤 Face Restoration",
            "Enhance facial details"
        )
        self.face_checkbox = QCheckBox("Enable face restoration")
        self.face_checkbox.setChecked(True)
        self.face_checkbox.toggled.connect(self.face_restoration_changed.emit)
        face_group.layout().addWidget(self.face_checkbox)
        layout.addWidget(face_group)

        # Spacer
        layout.addStretch()

        # Process button
        self.process_btn = QPushButton("🚀 Restore Photo")
        self.process_btn.setMinimumHeight(50)
        layout.addWidget(self.process_btn)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

    def _create_tool_group(self, title: str, description: str) -> QGroupBox:
        """Create a tool group box."""
        group = QGroupBox(title)
        layout = QVBoxLayout(group)

        desc_label = QLabel(description)
        desc_label.setObjectName("subtitleLabel")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        return group

    def get_settings(self) -> dict:
        """Get current tool settings."""
        return {
            'scratch_removal': self.scratch_checkbox.isChecked(),
            'colorization': self.color_checkbox.isChecked(),
            'colorization_strength': self.color_slider.value() / 100,
            'enhancement': self.enhance_checkbox.isChecked(),
            'enhancement_scale': [2, 4, 8][self.scale_combo.currentIndex()],
            'face_restoration': self.face_checkbox.isChecked()
        }

    def set_processing(self, processing: bool):
        """Set processing state."""
        self.process_btn.setEnabled(not processing)
        self.progress_bar.setVisible(processing)
        if processing:
            self.process_btn.setText("⏳ Processing...")
        else:
            self.process_btn.setText("🚀 Restore Photo")

    def set_progress(self, value: int, status: str = ""):
        """Update progress bar."""
        self.progress_bar.setValue(value)
        if status:
            self.progress_bar.setFormat(f"{status} - %p%")