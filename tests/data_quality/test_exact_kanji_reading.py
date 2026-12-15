"""At least one sample must contain the exact vocab kanji, read the way the entry says.

Stricter than test_exact_kanji_exists_in_one_of_the_examples, which only looks for the
text: 気に入る with the ruby きにはいる passes there but fails here.
"""
import pytest
import yaml

from kanji_examples.domain.ruby import has_exact_word
from kanji_examples.infrastructure.paths import get_jlpt_level_file_paths

TEST_FILES = get_jlpt_level_file_paths()

# id -> why no sample can match the entry's reading
KNOWN_EXCEPTIONS = {
    "1222640": "気味: entry reading is きみ, but the suffix meaning (-ish) is read ぎみ",
}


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
