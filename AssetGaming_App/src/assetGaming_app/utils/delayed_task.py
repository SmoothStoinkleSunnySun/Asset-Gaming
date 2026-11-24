from datetime import timedelta
from PySide6 import QtCore


def call_me_after(self, func, *args, duration: timedelta = timedelta(seconds=1.0)) -> None:
    """Call 'func' after 'duration' has passed."""
    self.timer = QtCore.QTimer()
    # Convert to milliseconds
    self.timer.setInterval(duration // timedelta(milliseconds=1))
    self.timer.timeout.connect(lambda: func(*args))
    self.timer.timeout.connect(lambda: self.timer.stop())
    self.timer.start()
