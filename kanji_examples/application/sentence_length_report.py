"""Print the longest (> 30 characters), shortest and median sample length.

    python -m kanji_examples.application.sentence_length_report
"""
from statistics import median

import yaml

from kanji_examples.infrastructure.paths import get_example_sentence_file_path


def main() -> None:
    kanji_length_list = list()
    with open(get_example_sentence_file_path(), "r") as file:
        kanjiInfo = yaml.safe_load(file)
        for k, v in kanjiInfo.items():
            if "samples" in v:
                for _, sample in v["samples"].items():
                    if sample is not None:
                        kanji_length_list.append(len(sample["kanji"]))
                        if len(sample["kanji"]) > 30:
                            print(sample["kanji"])

    print("max:", max(kanji_length_list))
    print("min:", min(kanji_length_list))
    print("median:", median(kanji_length_list))


if __name__ == "__main__":
    main()
