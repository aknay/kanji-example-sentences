"""Add ruby (furigana) to the samples of the combined YAML that have none.

    python -m kanji_examples.application.fill_missing_ruby
"""
from pathlib import Path

import yaml
from pyrigana import pyrigana

from kanji_examples.domain.sample import RubyTagCheckResult
from kanji_examples.infrastructure.paths import get_example_sentence_file_path
from kanji_examples.infrastructure.sample_checks import check_empty_ruby_tag


def replace_empty_ruby_tag(path: Path, missing_ruby_tags: list[RubyTagCheckResult]) -> None:
    with open(path, "r") as file:
        yml_content = yaml.safe_load(file)
        for m in missing_ruby_tags:
            sample_location_value = yml_content[m.kanji_word_seq_number]["samples"][m.sample_location]
            assert 'ruby' not in sample_location_value
            kanji_sentence = sample_location_value["kanji"]
            sample_location_value["ruby"] = pyrigana.get_furigana_html(kanji_sentence)

        with open(path, "w") as file:
            yaml.safe_dump(yml_content, file, allow_unicode=True)


def main() -> None:
    path = get_example_sentence_file_path()
    results = check_empty_ruby_tag(path=path)
    if len(results) != 0:
        replace_empty_ruby_tag(path=path, missing_ruby_tags=results)
    else:
        print("🥳 there is no empty ruby tag")


if __name__ == "__main__":
    main()
