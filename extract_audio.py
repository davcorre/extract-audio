import sys
import os
import subprocess
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QLineEdit, QComboBox, QFileDialog, QListWidget,
    QListWidgetItem, QProgressBar, QMessageBox
)
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QIcon

class AudioExtractorThread(QThread):
    progress = pyqtSignal(str)
    finished = pyqtSignal(bool, str)

    def __init__(self, video_files, output_folder, audio_format):
        super().__init__()
        self.video_files = video_files
        self.output_folder = output_folder
        self.audio_format = audio_format

    def run(self):
        try:
            for video_file in self.video_files:
                self.progress.emit(f"Procesando: {Path(video_file).name}")

                # Crear nombre del archivo de salida
                base_name = Path(video_file).stem
                output_file = os.path.join(self.output_folder, f"{base_name}.{self.audio_format}")

                # Comando ffmpeg
                cmd = [
                    'ffmpeg',
                    '-i', video_file,
                    '-q:a', '0',
                    '-map', 'a',
                    output_file
                ]

                # Ejecutar ffmpeg
                result = subprocess.run(cmd, capture_output=True, text=True)

                if result.returncode != 0:
                    raise Exception(f"Error en {Path(video_file).name}: {result.stderr}")

                self.progress.emit(f"✓ Completado: {base_name}.{self.audio_format}")

            self.finished.emit(True, "¡Extracción completada exitosamente!")
        except Exception as e:
            self.finished.emit(False, f"Error: {str(e)}")

class AudioExtractorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.video_files = []
        self.output_folder = str(Path.home() / "Downloads")
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Extractor de Audio de Videos")
        self.setGeometry(100, 100, 700, 600)

        # Widget principal
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout()

        # Sección de archivos
        layout.addWidget(QLabel("1. Selecciona archivos de video:"))

        files_layout = QHBoxLayout()
        self.btn_add_files = QPushButton("Agregar Videos")
        self.btn_add_files.clicked.connect(self.add_video_files)
        self.btn_remove_file = QPushButton("Remover Seleccionado")
        self.btn_remove_file.clicked.connect(self.remove_selected_file)
        files_layout.addWidget(self.btn_add_files)
        files_layout.addWidget(self.btn_remove_file)
        layout.addLayout(files_layout)

        self.file_list = QListWidget()
        layout.addWidget(self.file_list)

        # Sección de carpeta de salida
        layout.addWidget(QLabel("2. Carpeta de salida:"))
        output_layout = QHBoxLayout()
        self.output_path = QLineEdit()
        self.output_path.setText(self.output_folder)
        self.btn_browse = QPushButton("Examinar")
        self.btn_browse.clicked.connect(self.select_output_folder)
        output_layout.addWidget(self.output_path)
        output_layout.addWidget(self.btn_browse)
        layout.addLayout(output_layout)

        # Sección de formato
        layout.addWidget(QLabel("3. Formato de audio:"))
        format_layout = QHBoxLayout()
        self.format_combo = QComboBox()
        self.format_combo.addItems(['mp3', 'wav', 'aac', 'flac', 'ogg'])
        format_layout.addWidget(self.format_combo)
        format_layout.addStretch()
        layout.addLayout(format_layout)

        # Barra de progreso
        layout.addWidget(QLabel("Progreso:"))
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)

        # Log de estado
        self.status_log = QListWidget()
        layout.addWidget(self.status_log)

        # Botón de inicio
        self.btn_extract = QPushButton("Extraer Audio")
        self.btn_extract.clicked.connect(self.extract_audio)
        self.btn_extract.setStyleSheet("QPushButton { padding: 10px; font-size: 14px; }")
        layout.addWidget(self.btn_extract)

        central_widget.setLayout(layout)

    def add_video_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Selecciona archivos de video",
            "",
            "Video Files (*.mp4 *.avi *.mov *.mkv *.flv *.wmv);;All Files (*)"
        )

        if files:
            self.video_files.extend(files)
            self.update_file_list()

    def remove_selected_file(self):
        current_row = self.file_list.currentRow()
        if current_row >= 0:
            self.video_files.pop(current_row)
            self.update_file_list()

    def update_file_list(self):
        self.file_list.clear()
        for file in self.video_files:
            item = QListWidgetItem(Path(file).name)
            self.file_list.addItem(item)

    def select_output_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecciona carpeta de salida",
            self.output_folder
        )

        if folder:
            self.output_folder = folder
            self.output_path.setText(folder)

    def extract_audio(self):
        if not self.video_files:
            QMessageBox.warning(self, "Advertencia", "Por favor selecciona al menos un video")
            return

        if not os.path.exists(self.output_folder):
            QMessageBox.warning(self, "Advertencia", "La carpeta de salida no existe")
            return

        # Verificar que ffmpeg está instalado
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
        except FileNotFoundError:
            QMessageBox.critical(
                self,
                "Error",
                "FFmpeg no está instalado.\n\nDescárgalo desde: https://ffmpeg.org/download.html"
            )
            return

        # Iniciar extracción
        self.btn_extract.setEnabled(False)
        self.status_log.clear()
        audio_format = self.format_combo.currentText()

        self.worker = AudioExtractorThread(self.video_files, self.output_folder, audio_format)
        self.worker.progress.connect(self.update_status)
        self.worker.finished.connect(self.on_extraction_finished)
        self.worker.start()

    def update_status(self, message):
        self.status_log.addItem(message)
        self.status_log.scrollToBottom()

    def on_extraction_finished(self, success, message):
        self.btn_extract.setEnabled(True)

        if success:
            QMessageBox.information(self, "Éxito", message)
        else:
            QMessageBox.critical(self, "Error", message)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AudioExtractorApp()
    window.show()
    sys.exit(app.exec())
