from copy import deepcopy


THEMES = {
    "Spotify Green": {
        "current": "#1ED760",
        "previous": "#A7A7A7",
        "next": "#A7A7A7",
        "background": "transparent",
        "border": "none",
        "radius": 0,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": False,
        "opacity": 255,
    },

    "Spotify Dark": {
        "current": "#FFFFFF",
        "previous": "#777777",
        "next": "#777777",
        "background": "#121212",
        "border": "none",
        "radius": 16,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": True,
        "opacity": 235,
    },

    "Dynamic Purple": {
        "current": "#E8B4FF",
        "previous": "#A78BBA",
        "next": "#8C72A8",
        "background": "#21152B",
        "border": "1px solid rgba(232,180,255,70)",
        "radius": 18,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 6,
        "side_margin": 3,
        "shadow": True,
        "opacity": 240,
    },

    "Blurred Glass": {
        "current": "#FFFFFF",
        "previous": "#C7C7C7",
        "next": "#A5A5A5",
        "background": "rgba(20,20,25,205)",
        "border": "1px solid rgba(255,255,255,35)",
        "radius": 18,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 6,
        "side_margin": 3,
        "shadow": True,
        "opacity": 210,
    },

    "Neon Wave": {
        "current": "#00F5D4",
        "previous": "#F15BB5",
        "next": "#9B5DE5",
        "background": "#090014",
        "border": "1px solid rgba(0,245,212,80)",
        "radius": 18,
        "current_weight": 800,
        "side_weight": 600,
        "current_margin": 6,
        "side_margin": 3,
        "shadow": True,
        "opacity": 245,
    },

    "Rose Pine": {
        "current": "#E0DEF4",
        "previous": "#908CAA",
        "next": "#6E6A86",
        "background": "#191724",
        "border": "none",
        "radius": 16,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": True,
        "opacity": 240,
    },

    "Nord": {
        "current": "#ECEFF4",
        "previous": "#88C0D0",
        "next": "#81A1C1",
        "background": "#2E3440",
        "border": "none",
        "radius": 14,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": True,
        "opacity": 240,
    },

    "Dracula": {
        "current": "#F8F8F2",
        "previous": "#BD93F9",
        "next": "#6272A4",
        "background": "#282A36",
        "border": "1px solid rgba(189,147,249,70)",
        "radius": 14,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": True,
        "opacity": 240,
    },

    "AMOLED": {
        "current": "#FFFFFF",
        "previous": "#555555",
        "next": "#333333",
        "background": "#000000",
        "border": "none",
        "radius": 10,
        "current_weight": 800,
        "side_weight": 500,
        "current_margin": 5,
        "side_margin": 3,
        "shadow": False,
        "opacity": 255,
    },

    "Pastel": {
        "current": "#FFC6FF",
        "previous": "#BDE0FE",
        "next": "#A2D2FF",
        "background": "#22223B",
        "border": "none",
        "radius": 18,
        "current_weight": 700,
        "side_weight": 500,
        "current_margin": 6,
        "side_margin": 3,
        "shadow": True,
        "opacity": 240,
    },
}


def get_theme(name: str) -> dict:
    return deepcopy(
        THEMES.get(name, THEMES["Spotify Dark"])
    )


def theme_names() -> list[str]:
    return list(THEMES.keys())
