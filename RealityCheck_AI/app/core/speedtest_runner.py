import speedtest
import threading
from PySide6.QtCore import QObject, Signal

class SpeedtestRunner(QObject):
    finished = Signal(dict)
    error = Signal(str)

    def __init__(self):
        super().__init__()

    def run_test(self):
        def _run():
            try:
                st = speedtest.Speedtest()
                st.get_best_server()
                ping = st.results.ping
                download = st.download() / 1_000_000  # Convert to Mbps
                upload = st.upload() / 1_000_000  # Convert to Mbps
                
                results = {
                    "ping": f"{ping:.2f} ms",
                    "download": f"{download:.2f} Mbps",
                    "upload": f"{upload:.2f} Mbps"
                }
                self.finished.emit(results)
            except Exception as e:
                self.error.emit(str(e))
        
        threading.Thread(target=_run, daemon=True).start()
