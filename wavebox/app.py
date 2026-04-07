import sys
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication
from wavebox.ui.window import PyWindow
from wavebox.engine import utils

def run():
    app = QApplication(sys.argv)
    window = PyWindow(640, 480)
    window.show()
    icon_path = utils.get_resource_path("wavebox/assets/icon/logo.jpg")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
    sys.exit(app.exec_())