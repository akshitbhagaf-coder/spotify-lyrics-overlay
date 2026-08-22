import re

import requests


class LyricsProvider:
    TIMESTAMP_PATTERN = re.compile(
        r"\[(?:(\d+):)?(\d{1,3}):(\d{2}(?:\.\d+)?)\]"
    )

    def parse_lrc(self, text: str):
        lyrics = []

        for line in text.splitlines():
            timestamps = list(
                self.TIMESTAMP_PATTERN.finditer(line)
            )

            if not timestamps:
                continue

            lyric_text = self.TIMESTAMP_PATTERN.sub(
                "",
                line,
            ).strip()

            if not lyric_text:
                continue

            for match in timestamps:
                hours = int(match.group(1) or 0)
                minutes = int(match.group(2))
                seconds = float(match.group(3))

                timestamp = (
                    hours * 3600
                    + minutes * 60
                    + seconds
                )

                lyrics.append((timestamp, lyric_text))

        return sorted(lyrics, key=lambda item: item[0])

    def fetch_lrclib(self, artist, title, duration):
        response = requests.get(
            "https://lrclib.net/api/get",
            params={
                "artist_name": artist,
                "track_name": title,
                "duration": (
                    int(duration)
                    if duration > 0
                    else None
                ),
            },
            headers={
                "User-Agent": "SpotifyLyricsOverlay/2.0"
            },
            timeout=8,
        )

        if response.status_code != 200:
            return []

        synced = response.json().get(
            "syncedLyrics",
            "",
        )

        return self.parse_lrc(synced) if synced else []

    def fetch_netease(self, artist, title, duration):
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (X11; Linux x86_64) "
                "AppleWebKit/537.36"
            ),
            "Referer": "https://music.163.com/",
        }

        response = requests.get(
            "https://music.163.com/api/search/get/web",
            params={
                "csrf_token": "",
                "s": f"{artist} {title}",
                "type": 1,
                "offset": 0,
                "total": "true",
                "limit": 1,
            },
            headers=headers,
            timeout=8,
        )

        if response.status_code != 200:
            return []

        songs = response.json().get(
            "result",
            {},
        ).get(
            "songs",
            [],
        )

        if not songs:
            return []

        song_id = songs[0].get("id")

        if not song_id:
            return []

        lyric_response = requests.get(
            "https://music.163.com/api/song/lyric",
            params={
                "os": "pc",
                "id": song_id,
                "lv": -1,
                "kv": -1,
                "tv": -1,
            },
            headers=headers,
            timeout=8,
        )

        if lyric_response.status_code != 200:
            return []

        raw_lrc = lyric_response.json().get(
            "lrc",
            {},
        ).get(
            "lyric",
            "",
        )

        return self.parse_lrc(raw_lrc) if raw_lrc else []

    def fetch_musixmatch(self, artist, title, duration):
        token = (
            "200501593b603a3fdc5c9b4a696389f6589dd988e5a1cf02"
            "dfdce1"
        )

        response = requests.get(
            "https://apic-desktop.musixmatch.com/ws/1.1/"
            "macro.subtitles.get",
            params={
                "format": "json",
                "namespace": "lyrics_synced",
                "q_artist": artist,
                "q_track": title,
                "f_subtitle_length": (
                    int(duration)
                    if duration > 0
                    else 0
                ),
                "usertoken": token,
                "app_id": "web-desktop-app-v1.0",
            },
            headers={
                "User-Agent": (
                    "Spotify/1.1.88.853 Linux x86_64"
                )
            },
            timeout=8,
        )

        if response.status_code != 200:
            return []

        body = response.json().get(
            "message",
            {},
        ).get(
            "body",
            {},
        )

        macro_calls = body.get("macro_calls", {})

        subtitles = (
            macro_calls
            .get("track.subtitles.get", {})
            .get("message", {})
            .get("body", {})
            .get("subtitle_list", [])
        )

        if not subtitles:
            return []

        raw_lrc = (
            subtitles[0]
            .get("subtitle", {})
            .get("subtitle_body", "")
        )

        return self.parse_lrc(raw_lrc) if raw_lrc else []

    def get_lyrics(
        self,
        backend,
        artist,
        title,
        duration,
    ):
        providers = {
            "lrclib": self.fetch_lrclib,
            "musixmatch": self.fetch_musixmatch,
            "netease": self.fetch_netease,
        }

        if backend != "auto":
            fetcher = providers.get(backend)

            if not fetcher:
                return [], None

            try:
                return (
                    fetcher(artist, title, duration),
                    backend,
                )
            except Exception:
                return [], backend

        for provider_name in (
            "lrclib",
            "musixmatch",
            "netease",
        ):
            try:
                lyrics = providers[provider_name](
                    artist,
                    title,
                    duration,
                )
            except Exception:
                lyrics = []

            if lyrics:
                return lyrics, provider_name

        return [], None
