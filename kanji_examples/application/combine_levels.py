"""Combine the split JLPT-level YAML files into assets/generated_all_jlpt_combined.yaml.

    python -m kanji_examples.application.combine_levels
"""
import yaml

from kanji_examples.infrastructure.paths import SPLIT_DIR, get_example_sentence_file_path


def main() -> None:
    all_combined_data = {}
    for filename in sorted(SPLIT_DIR.glob("*.yaml")):
        with open(filename, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            if isinstance(data, dict):
                all_combined_data.update(data)
            else:
                print(f"Warning: {filename} does not contain a dictionary.")

    with open(get_example_sentence_file_path(), "w", encoding="utf-8") as f:
        yaml.dump(all_combined_data, f, allow_unicode=True)

    print("✅ All JLPT-level YAML files have been combined into generated_all_jlpt_combined.yaml.")


if __name__ == "__main__":
    main()
