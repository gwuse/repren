"""Zero-dependency binary detection and CJK/BOM encoding helpers for repren."""

from __future__ import annotations

import codecs
import locale
import os

_BOM_SIGNATURES: tuple[tuple[bytes, str], ...] = (
    (codecs.BOM_UTF8, "utf-8-sig"),
    (codecs.BOM_UTF32_LE, "utf-32-le"),
    (codecs.BOM_UTF32_BE, "utf-32-be"),
    (codecs.BOM_UTF16_LE, "utf-16-le"),
    (codecs.BOM_UTF16_BE, "utf-16-be"),
)

_KNOWN_BINARY_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".webp",
        ".bmp",
        ".ico",
        ".tiff",
        ".mp3",
        ".wav",
        ".flac",
        ".aac",
        ".ogg",
        ".m4a",
        ".opus",
        ".mp4",
        ".mkv",
        ".avi",
        ".mov",
        ".webm",
        ".flv",
        ".zip",
        ".7z",
        ".rar",
        ".gz",
        ".bz2",
        ".xz",
        ".tar",
        ".pdf",
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".pyc",
        ".pyo",
        ".woff",
        ".woff2",
        ".ttf",
        ".otf",
        ".sqlite",
        ".db",
    }
)


def is_binary_bytes(data: bytes) -> bool:
    """Return True if *data* looks like binary (non-text) content.

    UTF-16/UTF-32 BOM-marked text is recognized as text, not binary.
    """
    if not data:
        return False
    for bom, _enc in _BOM_SIGNATURES:
        if data.startswith(bom):
            return False
    sample = data[:8192]
    if b"\x00" in sample:
        return True
    # Count suspicious ASCII control bytes (excluding tab, LF, CR, FF, ESC)
    ctrl = 0
    for b in sample:
        if b < 32 and b not in (9, 10, 12, 13, 27):
            ctrl += 1
    return (ctrl / len(sample)) > 0.10


def is_likely_binary_file(path: str, sample_size: int = 8192) -> bool:
    """Return True if *path* appears to be a binary file by extension or header bytes."""
    ext = os.path.splitext(path)[1].lower()
    if ext in _KNOWN_BINARY_EXTENSIONS:
        return True
    try:
        with open(path, "rb") as f:
            sample = f.read(sample_size)
    except OSError:
        return False
    return is_binary_bytes(sample)


def _score_decoded_cjk(text: str, enc: str) -> float:
    """Heuristic naturalness score to disambiguate GB18030 vs Shift-JIS vs EUC-KR vs Big5."""
    if not text:
        return 0.0
    han = 0
    hiragana_full_kata = 0
    half_kata = 0
    hangul = 0
    compat_han = 0
    ascii_print = 0
    cjk_punct = 0
    weird = 0
    for ch in text:
        o = ord(ch)
        if 0x4E00 <= o <= 0x9FFF:
            han += 1
        elif 0xF900 <= o <= 0xFAFF:
            compat_han += 1
        elif 0x3040 <= o <= 0x30FF:
            hiragana_full_kata += 1
        elif 0xFF66 <= o <= 0xFF9F:
            half_kata += 1
        elif 0xAC00 <= o <= 0xD7AF:
            hangul += 1
        elif 0x3000 <= o <= 0x303F or 0xFF00 <= o <= 0xFF65:
            cjk_punct += 1
        elif ch in "\r\n\t" or 0x20 <= o <= 0x7E:
            ascii_print += 1
        elif o < 0x20 or (0xE000 <= o <= 0xF8FF) or o == 0xFFFD:
            weird += 1
        else:
            weird += 0.5

    score = (
        ascii_print * 0.2
        + cjk_punct * 1.5
        + han * 2.0
        + hiragana_full_kata * 2.8
        + half_kata * 0.4
        + hangul * 2.0
        - compat_han * 3.0
        - weird * 5.0
    )
    if enc == "shift_jis":
        if hiragana_full_kata > 0:
            score += hiragana_full_kata * 1.2
        elif half_kata > 0 and han == 0:
            # Pure halfwidth katakana with zero hiragana/kanji is usually GBK mojibake.
            score -= half_kata * 1.0
    elif enc == "euc_kr":
        if hangul > 0 and han > 0:
            # Heavy Hangul+Hanja mix with compatibility ideographs is classic GBK mojibake.
            score -= han * 2.5 + compat_han * 4.0
        elif hangul > 0 and " " in text:
            score += 0.5
    elif enc in ("gb18030", "big5"):
        if han > 0 and hiragana_full_kata == 0 and hangul == 0:
            score += cjk_punct * 0.8

    # Gentle OS locale tie-breaker for tiny ambiguous snippets (e.g. 2-3 CJK chars).
    pref = (locale.getpreferredencoding(False) or "").lower()
    if enc == "gb18030" and pref in ("cp936", "gbk", "gb2312", "gb18030"):
        score += 0.4
    elif enc == "shift_jis" and pref in ("cp932", "shift_jis", "sjis"):
        score += 0.4
    elif enc == "euc_kr" and pref in ("cp949", "euc_kr", "ks_c_5601-1987"):
        score += 0.4
    elif enc == "big5" and pref in ("cp950", "big5"):
        score += 0.4
    return score


def detect_encoding(data: bytes) -> tuple[str, bool]:
    """Detect text encoding and BOM presence for *data*.

    Returns:
        ``(encoding_name, has_bom)``.
    """
    for bom, enc in _BOM_SIGNATURES:
        if data.startswith(bom):
            return enc, True

    # Try strict UTF-8 first (covers ASCII too)
    try:
        data.decode("utf-8")
        return "utf-8", False
    except UnicodeDecodeError:
        pass

    # Candidate legacy CJK / Western encodings
    sample = data[:16384]
    candidates = ("gb18030", "shift_jis", "big5", "euc_kr")
    best_enc: str | None = None
    best_score = float("-inf")
    for enc in candidates:
        try:
            decoded = sample.decode(enc)
        except UnicodeDecodeError:
            continue
        score = _score_decoded_cjk(decoded, enc)
        if score > best_score:
            best_score = score
            best_enc = enc

    if best_enc is not None:
        try:
            data.decode(best_enc)
            return best_enc, False
        except UnicodeDecodeError:
            pass

    return "cp1252", False


def decode_bytes(data: bytes, encoding: str = "auto") -> tuple[str, str, bool]:
    """Decode *data* using *encoding* (or ``auto`` detection).

    Returns:
        ``(decoded_text, resolved_encoding, had_bom)``.
    """
    if encoding == "auto":
        resolved, had_bom = detect_encoding(data)
    else:
        resolved = encoding
        had_bom = (
            (resolved.lower().replace("_", "-") == "utf-8-sig" and data.startswith(codecs.BOM_UTF8))
            or data.startswith(codecs.BOM_UTF16_LE)
            or data.startswith(codecs.BOM_UTF16_BE)
        )
    if resolved in ("utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be"):
        for bom, enc_name in _BOM_SIGNATURES:
            if enc_name == resolved and data.startswith(bom):
                data = data[len(bom) :]
                break
    text = data.decode(resolved)
    return text, resolved, had_bom


def encode_text(text: str, encoding: str, bom: bool | None = None) -> bytes:
    """Encode *text* to *encoding*, optionally forcing/stripping BOM."""
    norm = encoding.lower().replace("_", "-")
    if bom is True:
        if norm in ("utf-8", "utf8"):
            return text.encode("utf-8-sig")
        if norm == "utf-16-le":
            return codecs.BOM_UTF16_LE + text.encode("utf-16-le")
        if norm == "utf-16-be":
            return codecs.BOM_UTF16_BE + text.encode("utf-16-be")
        if norm == "utf-32-le":
            return codecs.BOM_UTF32_LE + text.encode("utf-32-le")
        if norm == "utf-32-be":
            return codecs.BOM_UTF32_BE + text.encode("utf-32-be")
    elif bom is False and norm == "utf-8-sig":
        return text.encode("utf-8")
    return text.encode(encoding)
