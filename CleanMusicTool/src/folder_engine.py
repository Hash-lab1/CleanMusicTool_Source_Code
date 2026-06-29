from pathlib import Path

from src.file_utils import get_audio_files, unique_path, copy_file, move_file, clean_filename_stem
from src.rename_engine import split_by_custom_separator


def preview_extract_from_subfolders(input_folder, output_folder, include_subfolders=True):
    files = get_audio_files(input_folder, include_subfolders=True)
    preview = []

    for source in files:
        destination = Path(output_folder) / source.name
        preview.append({
            "source": str(source),
            "destination": str(destination),
            "action": "Extract to one folder",
            "status": "Ready",
        })

    return preview


def extract_from_subfolders(input_folder, output_folder, mode="Copy", log_callback=None):
    preview = preview_extract_from_subfolders(input_folder, output_folder)
    processed = 0

    for item in preview:
        source = Path(item["source"])
        destination = unique_path(Path(item["destination"]))

        if mode == "Move":
            move_file(source, destination)
            action = "Moved"
        else:
            copy_file(source, destination)
            action = "Copied"

        processed += 1
        if log_callback:
            log_callback(f"{action}: {source} -> {destination}")

    return processed


def artist_and_title_from_filename(filename, separator=" - "):
    path = Path(filename)
    stem = path.stem

    if separator in stem:
        artist, title = stem.split(separator, 1)
        artist = clean_filename_stem(artist)
        title = clean_filename_stem(title)
    else:
        artist = "Unknown Artist"
        title = clean_filename_stem(stem)

    return artist, f"{title}{path.suffix}"


def preview_organise_into_folders(input_folder, output_folder, organise_by="Artist from filename", separator=" - "):
    files = get_audio_files(input_folder, include_subfolders=False)
    preview = []

    for source in files:
        if organise_by == "File extension":
            folder_name = source.suffix.lower().replace(".", "").upper()
            destination = Path(output_folder) / folder_name / source.name
        else:
            artist, title_filename = artist_and_title_from_filename(source.name, separator)
            destination = Path(output_folder) / artist / title_filename

        preview.append({
            "source": str(source),
            "destination": str(destination),
            "action": "Organise into folders",
            "status": "Ready",
        })

    return preview


def organise_into_folders(input_folder, output_folder, organise_by="Artist from filename", mode="Copy", separator=" - ", log_callback=None):
    preview = preview_organise_into_folders(input_folder, output_folder, organise_by, separator)
    processed = 0

    for item in preview:
        source = Path(item["source"])
        destination = unique_path(Path(item["destination"]))

        if mode == "Move":
            move_file(source, destination)
            action = "Moved"
        else:
            copy_file(source, destination)
            action = "Copied"

        processed += 1
        if log_callback:
            log_callback(f"{action}: {source} -> {destination}")

    return processed
