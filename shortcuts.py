from dbus_next import BusType
from dbus_next.aio import MessageBus

from PyQt6.QtCore import QTimer


class KDEGlobalShortcut:
    SERVICE = "org.kde.kglobalaccel"
    PATH = "/kglobalaccel"
    INTERFACE = "org.kde.KGlobalAccel"

    COMPONENT = "spotify-lyrics-overlay"
    ACTION = "toggle-edit-mode"

    COMPONENT_FRIENDLY = "Spotify Lyrics Overlay"
    ACTION_FRIENDLY = "Toggle Edit Mode"

    CTRL_E = 0x04000045

    def __init__(self, overlay):
        self.overlay = overlay
        self.bus = None
        self.component_path = None

        self.action_id = [
            self.COMPONENT,
            self.ACTION,
            self.COMPONENT_FRIENDLY,
            self.ACTION_FRIENDLY,
        ]

    async def setup(self):
        try:
            self.bus = await MessageBus(
                bus_type=BusType.SESSION
            ).connect()

            introspection = await self.bus.introspect(
                self.SERVICE,
                self.PATH,
            )

            proxy = self.bus.get_proxy_object(
                self.SERVICE,
                self.PATH,
                introspection,
            )

            accel = proxy.get_interface(
                self.INTERFACE
            )

            await accel.call_do_register(
                self.action_id
            )

            component_path = (
                await accel.call_get_component(
                    self.COMPONENT
                )
            )

            self.component_path = str(
                component_path
            )

            component_intro = await self.bus.introspect(
                self.SERVICE,
                self.component_path,
            )

            component_proxy = self.bus.get_proxy_object(
                self.SERVICE,
                self.component_path,
                component_intro,
            )

            component = component_proxy.get_interface(
                "org.kde.kglobalaccel.Component"
            )

            component.on_global_shortcut_pressed(
                self.shortcut_pressed
            )

            await accel.call_set_shortcut(
                self.action_id,
                [self.CTRL_E],
                2,
            )

        except Exception as error:
            print(
                f"KDE shortcut unavailable: {error}"
            )

    def shortcut_pressed(
        self,
        component_unique,
        shortcut_unique,
        timestamp,
    ):
        if (
            component_unique == self.COMPONENT
            and shortcut_unique == self.ACTION
        ):
            QTimer.singleShot(
                0,
                self.overlay.toggle_edit_mode,
            )
