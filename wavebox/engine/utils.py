import sys
from pathlib import Path

def get_resource_path(relative_path):
    """
    Kaynak dosyaların yolunu döndür.
    PyInstaller ile paketlenmişse _MEIPASS kullanır,
    aksi halde proje kökünden yol oluşturur.
    """
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller ile paketlenmiş
        base_path = Path(sys._MEIPASS)
    else:
        # Normal Python çalıştırması
        base_path = Path(__file__).parent.parent.parent

    return base_path / relative_path


def get_user_data_dir():
    """
    Kullanıcı verileri için klasör döndür.
    Windows: C:/Users/username/AppData/Local/WaveBox
    """
    user_dir = Path.home() / "AppData" / "Local" / "WaveBox"
    user_dir.mkdir(parents=True, exist_ok=True)
    return user_dir