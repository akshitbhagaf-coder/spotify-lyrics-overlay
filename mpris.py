import asyncio
import time

from dbus_next import BusType, Message
from dbus_next.aio import MessageBus


async def monitor_spotify(overlay):
    bus = await MessageBus(
        bus_type=BusType.SESSION
    ).connect()

    while True:
        try:
            reply = await bus.call(
                Message(
                    destination="org.freedesktop.DBus",
                    path="/org/freedesktop/DBus",
                    interface="org.freedesktop.DBus",
                    member="ListNames",
                )
            )

            names = reply.body[0]

            players = [
                name
                for name in names
                if name.startswith(
                    "org.mpris.MediaPlayer2."
                )
            ]

            if not players:
                overlay.is_playing = False
                await asyncio.sleep(1)
                continue

            spotify = (
                "org.mpris.MediaPlayer2.spotify"
            )

            player_name = (
                spotify
                if spotify in players
                else players[0]
            )

            metadata_reply = await bus.call(
                Message(
                    destination=player_name,
                    path="/org/mpris/MediaPlayer2",
                    interface=(
                        "org.freedesktop.DBus.Properties"
                    ),
                    member="GetAll",
                    signature="s",
                    body=[
                        "org.mpris.MediaPlayer2.Player"
                    ],
                )
            )

            properties = metadata_reply.body[0]

            metadata_value = properties.get(
                "Metadata"
            )

            metadata = (
                metadata_value.value
                if metadata_value
                else {}
            )

            title_value = metadata.get(
                "xesam:title"
            )
            artist_value = metadata.get(
                "xesam:artist"
            )
            duration_value = metadata.get(
                "mpris:length"
            )
            track_id_value = metadata.get(
                "mpris:trackid"
            )

            title = (
                title_value.value
                if title_value
                else ""
            )

            artists = (
                artist_value.value
                if artist_value
                else []
            )

            duration_us = (
                duration_value.value
                if duration_value
                else 0
            )

            track_id = (
                str(track_id_value.value)
                if track_id_value
                else f"{title}:{artists}"
            )

            artist = artists[0] if artists else ""
            duration = duration_us / 1_000_000

            status_value = properties.get(
                "PlaybackStatus"
            )
            position_value = properties.get(
                "Position"
            )

            status = (
                status_value.value
                if status_value
                else "Stopped"
            )

            position = (
                position_value.value / 1_000_000
                if position_value
                else 0
            )

            if track_id != overlay.current_track_id:
                overlay.set_track(
                    track_id=track_id,
                    title=title,
                    artist=artist,
                    duration=duration,
                )

            overlay.is_playing = (
                status == "Playing"
            )
            overlay.last_position_sec = position
            overlay.last_sync_time = time.time()

        except Exception as error:
            print(f"MPRIS error: {error}")

        await asyncio.sleep(0.5)
