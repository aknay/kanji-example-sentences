import os
from pathlib import Path

dirPath = os.path.dirname(os.path.realpath(__file__))


def get_example_sentence_file_path() -> Path:
    return Path(f'{dirPath}/generated_all_jlpt_combined.yaml')

def get_n5_part_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N5.yaml')

def get_n4_part_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N4.yaml')

def get_n3_part_one_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N3_part1.yaml')

def get_n3_part_two_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N3_part2.yaml')

def get_n2_part_one_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N2_part1.yaml')

def get_n2_part_two_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N2_part2.yaml')

def get_n1_part_one_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N1_part1.yaml')

def get_n1_part_two_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N1_part2.yaml')

def get_n1_part_three_file_path() -> Path:
    return Path(f'{dirPath}/split_jlpt_files/N1_part3.yaml')
