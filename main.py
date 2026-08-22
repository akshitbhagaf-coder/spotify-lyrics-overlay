import asyncio
import sys

from PyQt6.QtWidgets import QApplication
from qasync import QEventLoop

from .mpris import monitor_spotify
from .overlay import SyncedLyricsOverlay


async def start_tasks(overlay):
    await overlay.kde_shortcut.setup()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    overlay = SyncedLyricsOverlay()
    overlay.show()

    with loop:
        loop.create_task(
            monitor_spotify(overlay)
        )

        loop.create_task(
            start_tasks(overlay)
        )

        loop.run_forever()


if __name__ == "__main__":
    main()
