import os
import re
import shutil
from pathlib import Path


SUPPORTED_AUDIO_EXTENSIONS = {".mp3", ".wav", ".flac", ".m4a", ".aac", ".ogg"}


def is_supported_audio_file(path):
    return Path(path).suffix.lower() in SUPPORTED_AUDIO_EXTENSIONS


def get_audio_files(folder, include_subfolders=False):
    folder_path = Path(folder)
    if not folder_path.exists():
        return []

    if include_subfolders:
        files = [p for p in folder_path.rglob("*") if p.is_file() and is_supported_audio_file(p)]
    else:
        files = [p for p in folder_path.iterdir() if p.is_file() and is_supported_audio_file(p)]

    return sorted(files, key=lambda p: str(p).lower())


def remove_invalid_windows_characters(text):
    text = re.sub(r'[\\/:*?"<>|]', "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_filename_stem(stem):
    stem = remove_invalid_windows_characters(stem)
    stem = re.sub(r"\s+", " ", stem)
    stem = stem.replace(" .", ".")
    return stem.strip(" ._-")


def unique_path(path):
    path = Path(path)
    if not path.exists():
        return path

    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem} ({counter}){path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def ensure_folder(folder):
    Path(folder).mkdir(parents=True, exist_ok=True)


def copy_file(source, destination):
    ensure_folder(Path(destination).parent)
    shutil.copy2(source, destination)


def move_file(source, destination):
    ensure_folder(Path(destination).parent)
    shutil.move(str(source), str(destination))


def filename_without_extension(path):
    return Path(path).stem


def extension(path):
    return Path(path).suffix.lower()
