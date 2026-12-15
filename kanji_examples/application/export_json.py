"""Export the combined YAML as the app's example_sentences.json (+ example_sentences_version.json).

    python -m kanji_examples.application.export_json
"""
import datetime
import json

import yaml

from kanji_examples.infrastructure.paths import get_example_sentence_file_path


def remove_none_values(d):
    if isinstance(d, dict):
        return {k: remove_none_values(v) for k, v in d.items() if v is not None}
    elif isinstance(d, list):
        return [remove_none_values(item) for item in d if item is not None]
    else:
        return d


def are_samples_and_meaning_empty(d):
    return not d.get('samples') and not d.get('simple_meaning')


def main() -> None:
    with open(get_example_sentence_file_path(), 'r') as file:
        kanjiInfo = yaml.safe_load(file)
    new_kanji_info = {}
    for k, v in kanjiInfo.items():
        # jisho_info is already in another database of the app; it is in the YAML for viewing only
        if 'jisho_info' in v:
            del v['jisho_info']
        v = remove_none_values(v)

        # keep the file small
        if not are_samples_and_meaning_empty(v):
            new_kanji_info[k] = v

    with open('example_sentences.json', 'w') as f:
        f.write(json.dumps(new_kanji_info, ensure_ascii=False))

    with open('example_sentences_version.json', 'w') as f:
        version = {"unix_build_time": int(datetime.datetime.now().timestamp())}
        f.write(json.dumps(version, ensure_ascii=False))


if __name__ == "__main__":
    main()
