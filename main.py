from app.watcher import FileWatcher
from controllers.dummy_controller import DummyController
from models.record import RecordRepository
from views.monitor_view import MonitorView

DATA_FILE = 'data/records.json'

if __name__ == '__main__':
    repo       = RecordRepository(DATA_FILE)
    view       = MonitorView()
    watcher    = FileWatcher(DATA_FILE, callback=None)
    controller = DummyController(repo, view, watcher)
    controller.run()
