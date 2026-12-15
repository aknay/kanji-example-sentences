"""At least one sample must contain the exact vocab kanji, read the way the entry says.

Stricter than test_exact_kanji_exists_in_one_of_the_examples, which only looks for the
text: 気に入る with the ruby きにはいる passes there but fails here.
"""
import re

import pytest
import yaml

from assets.get_example_sentences_file_path import get_n4_part_file_path, get_n5_part_file_path, \
    get_n3_part_two_file_path, get_n3_part_one_file_path, get_n2_part_one_file_path, get_n2_part_two_file_path, \
    get_n1_part_one_file_path, get_n1_part_two_file_path, get_n1_part_three_file_path

TEST_FILES = [
    get_n5_part_file_path(),
    get_n4_part_file_path(),
    get_n3_part_one_file_path(),
    get_n3_part_two_file_path(),
    get_n2_part_one_file_path(),
    get_n2_part_two_file_path(),
    get_n1_part_one_file_path(),
    get_n1_part_two_file_path(),
    get_n1_part_three_file_path(),
]

# id -> why no sample can match the entry's reading
KNOWN_EXCEPTIONS = {
    "1222640": "気味: entry reading is きみ, but the suffix meaning (-ish) is read ぎみ",
}

RUBY_OR_CHAR = re.compile(r"<ruby>(.*?)<rt>(.*?)</rt></ruby>|(.)")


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


@pytest.mark.parametrize("word, reading, ruby, expected", [
    ("食べる", "たべる", "<ruby>食<rt>た</rt></ruby>べる。", True),
    ("食べる", "たべる", "<ruby>食<rt>た</rt></ruby>べました。", False),
    ("本", "ほん", "<ruby>日本<rt>にほん</rt></ruby>。", False),
    ("気に入る", "きにいる", "<ruby>気<rt>き</rt></ruby>に<ruby>入<rt>はい</rt></ruby>る。", False),
])
def test_has_exact_word(word, reading, ruby, expected):
    assert has_exact_word(word, reading, ruby) is expected


@pytest.mark.parametrize("file_path", TEST_FILES, ids=lambda p: str(p).rsplit("/", 1)[-1])
def test_exact_kanji_with_its_reading_exists_in_one_of_the_examples(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    failed = []
    for word_id, entry in data.items():
        if word_id in KNOWN_EXCEPTIONS:
            continue
        samples = [s for s in (entry.get("samples") or {}).values() if s]
        if not any(has_exact_word(entry["kanji"], entry["hiragana"], s["ruby"]) for s in samples):
            failed.append((word_id, entry["kanji"], entry["hiragana"]))

    assert not failed, f"No sample has the exact kanji with the entry's reading: {failed}"
