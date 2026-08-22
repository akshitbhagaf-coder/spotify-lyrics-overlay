from dataclasses import dataclass


@dataclass
class OverlayConfig:
    theme_name: str = "Spotify Dark"
    backend: str = "auto"
    script_mode: str = "original"

    current_font_size: int = 30
    side_font_size: int = 20

    previous_line_count: int = 1
    next_line_count: int = 1

    width: int = 1000
    height: int = 180
    top_offset: int = 40

    font_family: str = (
        '"Circular Std", "Spotify Circular", Rubik, Sans-Serif'
    )
