"""Does every sample of a word carry ruby for the word's kanji core with the right reading?"""
import yaml

from kanji_examples.domain.ruby import extract_target_kanji_reading, has_ruby_for


def check_missing_ruby_based_on_kanji(file_path: str):
    """Print the words with a sample that lacks the ruby; True if any was found."""
    found_missing_top = False
    with open(file_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
        for entry_id, entry in data.items():
            kanji_text = entry.get("kanji", "")
            hira_text = entry.get("hiragana", "")
            samples = entry.get("samples", {})

            if not kanji_text or not hira_text:
                continue

            kanji_part, reading_part = extract_target_kanji_reading(kanji_text, hira_text)

            if not kanji_part or not reading_part:
                continue

            missing = [idx for idx, sample in samples.items()
                       if not has_ruby_for(kanji_part, reading_part, sample.get("ruby", ""))]
            if missing:
                found_missing_top = True
                print(f"\n🔍 Checking ID {entry_id}")
                print(f"    Kanji: {kanji_text}")
                print(f"    Hiragana: {hira_text}")
                print(f"    ➤ Looking for <ruby>{kanji_part}<rt>{reading_part}</rt></ruby>")
                for idx in missing:
                    print(f"  ❌ Sample {idx}: Missing ruby: <ruby>{kanji_part}<rt>{reading_part}</rt></ruby>")

        return found_missing_top
