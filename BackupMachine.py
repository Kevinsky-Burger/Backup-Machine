import sys
import os
import shutil
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


class ExtractWorker(QObject):
    progress = pyqtSignal(int, int, str)

    finished = pyqtSignal()
    error = pyqtSignal(str)

    def __init__(self, input_folder, target_folder, filetype, total_size):
        super().__init__()
        self.input_folder = input_folder
        self.target_folder = target_folder
        self.filetype = filetype
        self.total_size = total_size

        self.extracted_size = 0
        self._running = True

    def run(self):
        try:
            for folder, subfolders, files in os.walk(self.input_folder):
                for file in files:

                    if not self._running:
                        self.finished.emit()
                        return

                    if file.endswith(self.filetype):
                        src = os.path.join(folder, file)
                        dst = os.path.join(self.target_folder, file)

                        shutil.copy(src, dst)

                        size = os.path.getsize(src)
                        self.extracted_size += size
                        progress = int((self.extracted_size / self.total_size) * 100)

                        self.progress.emit(progress, self.extracted_size, file)

            self.finished.emit()

        except Exception as e:
            self.error.emit(str(e))

    def stop(self):
        self._running = False



class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
        self.input_folder = None
        self.target_folder = None
        
        self.filetype = None
        
        self.total_size = 0
        self.extracted_size = 0
        
        self.units = ["bytes", "KB", "MB", "GB", "TB"]

    def init_ui(self):
        # Window properties
        self.setWindowTitle("Backup Maschine - File Extracter")
        self.setFixedSize(400, 0)

        # Main layout
        self.layout = QGridLayout()

        # __________ widgets __________
        # Input Folder
        self.input_btn = QPushButton("Select Input Folder")
        
        # Progress Bar
        self.progressbar = QProgressBar()
        self.progressbar.setValue(0)
        
        # Filetype Dropdown
        self.filetype_label = QLabel("Filetype to Extract:") # Label
        
        self.filetype_drop = QComboBox()
        self.filetype_drop.addItems(["Select Filetype", ".R3D", ".WAV"])
        self.filetype_drop.currentTextChanged.connect(self.set_filetype)
        
        # Remaining Time Label
        self.time_label = QLabel("Remaining Time: N/A")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        
        # Extracted Size Label
        self.extr_size_label = QLabel("Extracted Size: 0 bytes")
        self.extr_size_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        
        # Target Folder
        self.target_btn = QPushButton("Select Target Folder")
        
        # Extracting file label
        self.extracting_label = QLabel("Extracting File: N/A")
        self.extracting_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        
        # Extract Button
        self.extract_btn = QPushButton("Extract Files")
        self.extract_btn.setStyleSheet("""
            QPushButton {
                background-color: #fac805;
                color: black;
                border-radius: 6px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #ba9403;
            }
            QPushButton:pressed {
                background-color: #534100;
            }
        """)
        
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff5c60;
                color: black;
                border-radius: 6px;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #be4245;
            }
            QPushButton:pressed {
                background-color: #55191b;
            }
        """)

        # Add widgets to layout
        self.layout.addWidget(self.input_btn, 0, 0)
        self.input_btn.setVisible(True)
        self.layout.addWidget(self.progressbar, 0, 0)
        self.progressbar.setVisible(False) # hide initially
        
        self.layout.addWidget(self.filetype_label, 1, 0)
        self.filetype_label.setVisible(True)
        self.layout.addWidget(self.time_label, 1, 0)
        self.time_label.setVisible(False) # hide initially
        
        self.layout.addWidget(self.filetype_drop, 2, 0)
        self.filetype_drop.setVisible(True)
        self.layout.addWidget(self.extr_size_label, 2, 0)
        self.extr_size_label.setVisible(False) # hide initially
        
        self.layout.addWidget(self.target_btn, 3, 0)
        self.target_btn.setVisible(True)
        self.layout.addWidget(self.extracting_label, 3, 0)
        self.extracting_label.setVisible(False) # hide initially
        
        self.layout.addWidget(self.extract_btn, 4, 0)
        self.extract_btn.setVisible(True)
        self.layout.addWidget(self.stop_btn, 4, 0)
        self.stop_btn.setVisible(False) # hide initially

        # Apply layout
        self.setLayout(self.layout)

        # Connect signals
        self.input_btn.clicked.connect(self.select_input_folder)
        self.target_btn.clicked.connect(self.select_target_folder)
        self.extract_btn.clicked.connect(self.action_extract_btn)
        self.stop_btn.clicked.connect(self.stop_extraction)


    # __________ Actions  __________
    def select_input_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Input Folder")
        if folder:
            self.input_folder = folder
            self.input_btn.setText(f"Input: {os.path.basename(folder)}")

    def select_target_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Target Folder")
        if folder:
            self.target_folder = folder
            self.target_btn.setText(f"Target: {os.path.basename(folder)}")

    def set_filetype(self, text: str):
        self.filetype = text

    def action_extract_btn(self):
        if self.input_folder and self.target_folder and self.filetype and self.filetype != "Select Filetype":
            self.get_total_filesize()
            if self.total_size == 0:
                self.message("No files found.")
                return
            
            self.input_btn.setVisible(False)
            self.filetype_label.setVisible(False)
            self.filetype_drop.setVisible(False)
            self.target_btn.setVisible(False)
            self.extract_btn.setVisible(False)
            
            self.progressbar.setVisible(True)
            self.time_label.setVisible(True)
            self.extr_size_label.setVisible(True)
            self.extracting_label.setVisible(True)
            self.stop_btn.setVisible(True)
            
            self.start_extraction_thread()
        else: self.message("Please select input/target folders and filetype.")


    # __________ File Operations __________
    def get_total_filesize(self):
        for folder, subfolders, files in os.walk(self.input_folder):
            for file in files:
                if file.endswith(self.filetype):
                    filepath = os.path.join(folder, file)
                    filesize = os.path.getsize(filepath)
                    self.total_size += filesize
        print(f"Total size of {self.filetype} files: {self.total_size} bytes")
        
    def start_extraction_thread(self):
        self.thread = QThread()

        self.worker = ExtractWorker(
            self.input_folder,
            self.target_folder,
            self.filetype,
            self.total_size
        )

        self.worker.moveToThread(self.thread)

        # Thread lifecycle
        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        # Signals → UI
        self.worker.progress.connect(self.update_progress_threaded)
        self.worker.finished.connect(self.on_finished)
        self.worker.error.connect(self.message)

        self.thread.start()


    # __________ Alert Messages __________
    def message(self, message):
        QMessageBox.critical(self, "Message", message)
        
    def message_reset(self, message):
        QMessageBox.critical(self, "Message", message)
        self.restart_app()

    # __________ Helpers __________
    def restart_app(self):
        QCoreApplication.quit()
        status = QProcess.startDetached(sys.executable, sys.argv)
        
    def on_finished(self):
        QMessageBox.information(self, "Done", "Finished :)")
        self.restart_app()

    def stop_extraction(self):
        if hasattr(self, "worker"):
            self.worker.stop()
        
    def update_progress_threaded(self, progress, extracted_bytes, filename):
        self.progressbar.setValue(progress)

        size = extracted_bytes
        unit = "bytes"

        for u in self.units:
            if size < 1000:
                unit = u
                break
            size /= 1000

        self.extr_size_label.setText(f"Extracted Size: {size:.3f} {unit}")
        self.extracting_label.setText(f"Extracting File: {filename}")



def main():
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
