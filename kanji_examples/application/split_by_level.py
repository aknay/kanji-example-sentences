"""Split the combined YAML into one file per JLPT level (parts of at most 1000 words).

    python -m kanji_examples.application.split_by_level
"""
from collections import defaultdict

import yaml

from kanji_examples.infrastructure.paths import SPLIT_DIR, get_example_sentence_file_path

PART_SIZE = 1000


def main() -> None:
    with open(get_example_sentence_file_path(), "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    grouped_data = defaultdict(dict)
    for key, value in data.items():
        if isinstance(value, dict):
            jlpt_level = value.get('jisho_info', {}).get('jlpt_level')
            jlpt_key = jlpt_level if jlpt_level else 'null'
            grouped_data[jlpt_key][key] = value
        else:
            print(f"Skipping key {key} {value} because its value is not a dictionary.")

    for jlpt_level, entries in grouped_data.items():
        keys = list(entries.keys())
        total = len(keys)
        if total <= PART_SIZE:
            with open(SPLIT_DIR / f"{jlpt_level}.yaml", "w", encoding="utf-8") as f:
                yaml.dump(entries, f, allow_unicode=True)
        else:
            for i in range(0, total, PART_SIZE):
                chunk = {k: entries[k] for k in keys[i:i + PART_SIZE]}
                with open(SPLIT_DIR / f"{jlpt_level}_part{i // PART_SIZE + 1}.yaml", "w", encoding="utf-8") as f:
                    yaml.dump(chunk, f, allow_unicode=True)

    print("JLPT-level YAML files have been created and split if necessary.")


if __name__ == "__main__":
    main()
