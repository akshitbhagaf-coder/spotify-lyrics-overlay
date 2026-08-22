import re


try:
    from indic_transliteration import sanscript
    from indic_transliteration.sanscript import transliterate

    HINGLISH_AVAILABLE = True
except ImportError:
    HINGLISH_AVAILABLE = False


DEVANAGARI_PATTERN = re.compile(
    r"[\u0900-\u097F]"
)


def to_hinglish(text: str) -> str:
    if not HINGLISH_AVAILABLE:
        return text

    if not DEVANAGARI_PATTERN.search(text):
        return text

    try:
        result = transliterate(
            text,
            sanscript.DEVANAGARI,
            sanscript.ITRANS,
        )

        return (
            result
            .replace("~N", "n")
            .replace("~n", "n")
            .replace(".N", "n")
            .replace(".m", "m")
        )

    except Exception:
        return text
