import sys

from PySide6.QtCore import QSharedMemory

from assetGaming_app.ui.cl.parse_commands import process_args as ui_process_args
from assetGaming_app.ui.main_window import main_window_ref, app
from assetGaming_app.utils.listen_for_commands import listen_for_commands
from assetGaming_app.utils.logging.log_files import log_session
from assetGaming_app.utils.logging.log_if_bool import log
from assetGaming_app.utils.logging.log_exception import exec_hook


class MemoryCondition:
    """Prevent multiple instances of the app from running, by creating or checking the same shared memory on start."""
    def __init__(self, key="a708a328-1e8b-4e8b-9001-49507fcbf20c"):
        self.memory = QSharedMemory(key)
        if not self.memory.attach():
            if not self.memory.create(1):
                raise RuntimeError("error creating shared memory: %s" %
                                   self.memory.errorString())
        self.condition = False

    def __enter__(self):
        self.memory.lock()
        if self.memory.data()[0] == 0:
            self.condition = True
            self.memory.data()[0] = 1
        self.memory.unlock()
        return self.condition

    def __exit__(self, exc_type, exc_value, traceback):
        if self.condition:
            self.memory.lock()
            self.memory.data()[0] = 0
            self.memory.unlock()


if __name__ == "__main__":
    sys.excepthook = exec_hook

    with MemoryCondition() as condition:
        if condition:
            try:
                log_session(True)

                ui_process_args()
                listen_for_commands(ui_process_args)

                main_window_ref.listen_commands_timer.timeout.connect(lambda: listen_for_commands(ui_process_args))
                main_window_ref.show()

                sys.exit(app.exec())

            finally:
                log_session(False)
        else:
            log(True, "Asset Gaming is already running!\nExiting.")
            sys.exit()
