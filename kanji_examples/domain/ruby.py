"""Rules about ruby (furigana) markup such as '<ruby>食<rt>た</rt></ruby>べる'."""
import re

EMPTY_RUBY_RT_TAG = "<ruby><rt></rt></ruby>"

RUBY_OR_CHAR = re.compile(r"<ruby>(.*?)<rt>(.*?)</rt></ruby>|(.)")


def is_valid_ruby(ruby_text):
    # Regular expression to match individual ruby-rt pairs
    ruby_tag_pattern = r'<ruby>.*?<rt>.*?</rt>.*?</ruby>'

    # Check if all ruby tags have a corresponding rt tag in the correct order
    matches = re.findall(ruby_tag_pattern, ruby_text)

    # Check if every <ruby> has a corresponding <rt> inside
    if matches:
        # Ensure there is no unmatched <ruby> or <rt> left
        ruby_open = ruby_text.count('<ruby>')
        ruby_close = ruby_text.count('</ruby>')
        rt_open = ruby_text.count('<rt>')
        rt_close = ruby_text.count('</rt>')

        # Both ruby and rt counts should match in terms of open/close tags
        if ruby_open == ruby_close and rt_open == rt_close and ruby_open == rt_open:
            return True
    return False


def to_hiragana(text):
    return "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text).replace(" ", "")


def split_ruby(ruby):
    """'<ruby>食<rt>た</rt></ruby>べる' -> [('食', 'た'), ('べ', 'べ'), ('る', 'る')]"""
    return [(m[1], m[2]) if m[1] is not None else (m[3], m[3]) for m in RUBY_OR_CHAR.finditer(ruby)]


def has_exact_word(word, reading, ruby):
    """True if some run of whole ruby segments spells `word` and is read `reading`."""
    segments = split_ruby(ruby)
    for start in range(len(segments)):
        text = kana = ""
        for base, rt in segments[start:]:
            text += base
            kana += rt
            if len(text) >= len(word):
                break
        if text == word and to_hiragana(kana) == to_hiragana(reading):
            return True
    return False


def is_kanji(char):
    return '一' <= char <= '龯'


def trim_prefix(kanji, hira):
    i = 0
    while i < min(len(kanji), len(hira)) and kanji[i] == hira[i]:
        i += 1
    return kanji[i:], hira[i:]


def trim_suffix(kanji, hira):
    i = 0
    while i < min(len(kanji), len(hira)) and kanji[-(i + 1)] == hira[-(i + 1)]:
        i += 1
    return kanji[:len(kanji) - i] if i else kanji, hira[:len(hira) - i] if i else hira


def extract_target_kanji_reading(kanji_text, hira_text):
    """'食べる', 'たべる' -> ('食', 'た'): the kanji core of a word and its reading."""
    kanji_trimmed, hira_trimmed = trim_prefix(kanji_text, hira_text)
    kanji_core, hira_core = trim_suffix(kanji_trimmed, hira_trimmed)

    # make sure the kanji part is actually kanji
    if not all(is_kanji(c) for c in kanji_core) or not hira_core:
        return None, None

    return kanji_core, hira_core


def has_ruby_for(kanji, reading, ruby_text):
    pattern = f"<ruby>{re.escape(kanji)}<rt>{re.escape(reading)}</rt></ruby>"
    return re.search(pattern, ruby_text) is not None
