import os
from wavebox.engine import utils
from wavebox.engine.library import WaveLibrary
from wavebox.engine.music import WaveAudio
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QMainWindow, QDesktopWidget, QVBoxLayout,
    QWidget,     QFileDialog,    QPushButton,
    QListWidget, QHBoxLayout,    QSlider,
)

class PyWindow(QMainWindow):
    def __init__(self, width : int, height : int, parent=None):
        super(PyWindow, self).__init__(parent)

        self.state = "stopped"
        self.idx = 0
        self.audio = None
        self.repeat_mode = "off"

        library_path = utils.get_user_data_dir() / "paths.json"
        self.lib = WaveLibrary(str(library_path))

        self.paths = self.lib.read()

        self.progress_timer = QTimer()
        self.progress_timer.timeout.connect(self._update_progress)
        self.progress_timer.start(100)

        self.resize(width, height)
        self._create_window_at_center()
        self.setWindowTitle("WaveBox")
        self._init_layout()

        if self.paths:
            self.audio = WaveAudio(self.paths)
            self._show_music()
            self.music_button.setEnabled(True)

        self._load_stylesheet()

    def _create_window_at_center(self):
        screen = QDesktopWidget().screenGeometry()
        size = self.geometry()
        x = (screen.width() - size.width()) // 2
        y = (screen.height() - size.height()) // 2
        self.move(x, y)

    def _init_layout(self):
        self.central = QWidget()
        self.main_layout = QVBoxLayout()

        self.file_button = QPushButton("Get Music Files")
        self.file_button.setMaximumWidth(150)
        self.file_button.clicked.connect(self._get_file_name)
        self.main_layout.addWidget(self.file_button)

        self.music_list = QListWidget()
        self.music_list.setMaximumHeight(150)
        self.music_list.setMaximumWidth(100)
        self.main_layout.addWidget(self.music_list)
        self.music_list.setFrameShape(QListWidget.NoFrame)
        self.music_list.itemClicked.connect(self._on_song_clicked)

        self.volume_slider = QSlider(Qt.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(80)
        self.volume_slider.setMaximumWidth(200)
        self.volume_slider.valueChanged.connect(self._on_volume_changed)
        self.main_layout.addWidget(self.volume_slider)

        self.progress_slider = QSlider(Qt.Horizontal)
        self.progress_slider.setRange(0, 100)
        self.progress_slider.sliderReleased.connect(self._on_seek)
        self.main_layout.addWidget(self.progress_slider)

        self.music_button = QPushButton("Play")
        self.music_button.clicked.connect(self._toggle_music)
        self.music_button.setEnabled(False)

        self.next_button = QPushButton("Next")
        self.next_button.clicked.connect(self._get_next_index)

        self.prev_button = QPushButton("Previous")
        self.prev_button.clicked.connect(self._get_prev_index)

        self.repeat_button = QPushButton("🔁 Off")
        self.repeat_button.clicked.connect(self._toggle_repeat)

        self.button_layout = QHBoxLayout()
        self.button_layout.addWidget(self.next_button)
        self.button_layout.addWidget(self.music_button)
        self.button_layout.addWidget(self.prev_button)
        self.button_layout.addWidget(self.repeat_button)
        self.main_layout.addLayout(self.button_layout)

        self.central.setLayout(self.main_layout)
        self.setCentralWidget(self.central)

    def _on_seek(self):
        if self.audio is None:
            return

        percentage = self.progress_slider.value()
        length = self.audio.get_length()

        if length > 0:
            target_position = int((percentage / 100.0) * length)
            self.audio.set_position(target_position)

    def _toggle_repeat(self):
        modes = ["off", "one", "all"]
        current_index = modes.index(self.repeat_mode)
        self.repeat_mode = modes[(current_index + 1) % 3]

        icons = {"off": "🔁 Off", "one": "🔂 One", "all": "🔁 All"}
        self.repeat_button.setText(icons[self.repeat_mode])

    def _on_song_clicked(self, item):
        self.idx = self.music_list.row(item)

        if self.audio is None:
            return

        # Şarkı çalıyorsa değiştir
        if self.state == "playing":
            self.audio.stop()
            self.audio.load(self.idx)
            self.audio.play()
        # EKLE: Duraklamışsa veya durmışsa
        elif self.state in ["paused", "stopped"]:
            self.audio.load(self.idx)
            self.audio.play()
            self.state = "playing"
            self.music_button.setText("Pause")

    def _on_volume_changed(self, value):
        if self.audio:
            self.audio.set_volume(value / 100.0)

    def _get_file_name(self):
        self.paths, _ = QFileDialog.getOpenFileNames(
            self, "Choose file", "", "Audio Files (*.wav *.flac *.mp3)"
        )
        if self.paths:
            self.lib.write(self.paths)
            self.audio = WaveAudio(self.paths)
            self.music_button.setEnabled(True)
            self.state = "stopped"
            self._show_music()
            self.music_button.setText("Play")

    def _toggle_music(self):
        if self.audio is None:
            return

        if self.state == "stopped":
            self.audio.load(self.idx)
            self.audio.play()
            self.state = "playing"
            self.music_button.setText("Pause")
        elif self.state == "playing":
            self.audio.pause()
            self.state = "paused"
            self.music_button.setText("Play")
        elif self.state == "paused":
            self.audio.unpause()
            self.state = "playing"
            self.music_button.setText("Pause")

    def _update_progress(self):
        if self.audio is None or self.state != "playing":
            return

        position = self.audio.get_position()
        length = self.audio.get_length()

        if length > 0:
            percentage = int((position / length) * 100)
            self.progress_slider.setValue(percentage)

    def _get_next_index(self):
        if self.audio is None:
            return

        self.idx = (self.idx + 1) % len(self.audio.paths)

        self.audio.stop()
        self.audio.load(self.idx)
        self.audio.play()

        self.state = "playing"
        self.music_button.setText("Pause")

    def _get_prev_index(self):
        if self.audio is None:
            return

        self.idx = (self.idx - 1) % len(self.audio.paths)

        self.audio.stop()
        self.audio.load(self.idx)
        self.audio.play()

        self.state = "playing"
        self.music_button.setText("Pause")

    def _show_music(self):
        self.music_list.clear()
        for path in self.paths:
            filename = os.path.basename(path)
            self.music_list.addItem(filename)

    def _load_stylesheet(self):
        qss_path = utils.get_resource_path("wavebox/assets/style/wavebox_theme.qss")
        print(f"QSS yolu aranıyor: {qss_path}")  # DEBUG
        print(f"Dosya var mı? {qss_path.exists()}")  # DEBUG

        if qss_path.exists():
            with open(qss_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        else:
            print("QSS dosyası bulunamadı!")