"""Where the example sentence data lives (assets/ at the repository root)."""
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parents[2] / 'assets'
SPLIT_DIR = ASSETS_DIR / 'split_jlpt_files'


def get_example_sentence_file_path() -> Path:
    return ASSETS_DIR / 'generated_all_jlpt_combined.yaml'


def get_n5_part_file_path() -> Path:
    return SPLIT_DIR / 'N5.yaml'


def get_n4_part_file_path() -> Path:
    return SPLIT_DIR / 'N4.yaml'


def get_n3_part_one_file_path() -> Path:
    return SPLIT_DIR / 'N3_part1.yaml'


def get_n3_part_two_file_path() -> Path:
    return SPLIT_DIR / 'N3_part2.yaml'


def get_n2_part_one_file_path() -> Path:
    return SPLIT_DIR / 'N2_part1.yaml'


def get_n2_part_two_file_path() -> Path:
    return SPLIT_DIR / 'N2_part2.yaml'


def get_n1_part_one_file_path() -> Path:
    return SPLIT_DIR / 'N1_part1.yaml'


def get_n1_part_two_file_path() -> Path:
    return SPLIT_DIR / 'N1_part2.yaml'


def get_n1_part_three_file_path() -> Path:
    return SPLIT_DIR / 'N1_part3.yaml'


def get_jlpt_level_file_paths() -> list[Path]:
    """The split files of every JLPT level, N5 first."""
    return [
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
