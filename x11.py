from PyQt6.QtCore import Qt


def enable_click_through(window):
    """
    Safe Qt-only click-through implementation.

    Pass the QWidget itself, not window.winId().
    """
    window.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents,
        True,
    )

    window.setWindowFlag(
        Qt.WindowType.WindowTransparentForInput,
        True,
    )


def disable_click_through(window):
    """
    Restore normal mouse input.
    """
    window.setAttribute(
        Qt.WidgetAttribute.WA_TransparentForMouseEvents,
        False,
    )

    window.setWindowFlag(
        Qt.WindowType.WindowTransparentForInput,
        False,
    )
