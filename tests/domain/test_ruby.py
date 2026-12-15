import pytest

from kanji_examples.domain.ruby import extract_target_kanji_reading, has_exact_word, is_valid_ruby


@pytest.mark.parametrize("word, reading, ruby, expected", [
    ("食べる", "たべる", "<ruby>食<rt>た</rt></ruby>べる。", True),
    ("食べる", "たべる", "<ruby>食<rt>た</rt></ruby>べました。", False),
    ("本", "ほん", "<ruby>日本<rt>にほん</rt></ruby>。", False),
    ("気に入る", "きにいる", "<ruby>気<rt>き</rt></ruby>に<ruby>入<rt>はい</rt></ruby>る。", False),
])
def test_has_exact_word(word, reading, ruby, expected):
    assert has_exact_word(word, reading, ruby) is expected


@pytest.mark.parametrize("kanji, hiragana, expected", [
    ("食べる", "たべる", ("食", "た")),
    ("お茶", "おちゃ", ("茶", "ちゃ")),
    ("たべる", "たべる", (None, None)),
])
def test_extract_target_kanji_reading(kanji, hiragana, expected):
    assert extract_target_kanji_reading(kanji, hiragana) == expected


@pytest.mark.parametrize("ruby, expected", [
    ("<ruby>食<rt>た</rt></ruby>べる。", True),
    ("<ruby>食<rt>た</ruby>べる。", False),
    ("たべる。", False),
])
def test_is_valid_ruby(ruby, expected):
    assert is_valid_ruby(ruby) is expected
