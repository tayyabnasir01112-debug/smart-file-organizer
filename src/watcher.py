"""
File Watcher - Monitors a directory for new/modified files using watchdog.
"""

from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class _Handler(FileSystemEventHandler):
    def __init__(self, engine, logger):
        self.engine = engine
        self.logger = logger

    def on_created(self, event):
        if not event.is_directory:
            path = Path(event.src_path)
            result = self.engine.process(path)
            if result:
                self.logger.log(result)

    def on_moved(self, event):
        if not event.is_directory:
            path = Path(event.dest_path)
            result = self.engine.process(path)
            if result:
                self.logger.log(result)


class FileWatcher:
    def __init__(self, watch_dir: Path, engine, logger):
        self.watch_dir = watch_dir
        self.observer = Observer()
        handler = _Handler(engine, logger)
        self.observer.schedule(handler, str(watch_dir), recursive=False)

    def start(self):
        self.observer.start()

    def stop(self):
        self.observer.stop()
        self.observer.join()
