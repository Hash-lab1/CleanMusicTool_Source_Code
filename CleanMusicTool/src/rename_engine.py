import re
from pathlib import Path

from src.file_utils import (
    get_audio_files,
    clean_filename_stem,
    unique_path,
    copy_file,
    move_file,
)


COMMON_TAG_PATTERNS = [
    r"\[official audio\]",
    r"\[official video\]",
    r"\[lyrics\]",
    r"\[lyric video\]",
    r"\[audio\]",
    r"\(official audio\)",
    r"\(official video\)",
    r"\(lyrics\)",
    r"\(lyric video\)",
    r"\(audio\)",
]


def clean_official_audio_filename(file_name):
    path = Path(file_name)
    stem = path.stem

    # Remove leading track numbers: "01 - ", "1. ", "03_"
    stem = re.sub(r"^\s*\d+\s*[-._]\s*", "", stem)

    # Remove common tags
    for pattern in COMMON_TAG_PATTERNS:
        stem = re.sub(pattern, "", stem, flags=re.IGNORECASE)

    stem = clean_filename_stem(stem)
    return f"{stem}{path.suffix}"


def split_by_custom_separator(file_name, separator, keep_mode, replacement_text=""):
    path = Path(file_name)
    stem = path.stem

    if not separator or separator not in stem:
        return file_name

    if keep_mode == "Keep after first separator":
        new_stem = stem.split(separator, 1)[1]
    elif keep_mode == "Keep before first separator":
        new_stem = stem.split(separator, 1)[0]
    elif keep_mode == "Keep after last separator":
        new_stem = stem.rsplit(separator, 1)[1]
    elif keep_mode == "Keep before last separator":
        new_stem = stem.rsplit(separator, 1)[0]
    elif keep_mode == "Replace separator with space":
        new_stem = stem.replace(separator, " ")
    elif keep_mode == "Replace separator with custom text":
        new_stem = stem.replace(separator, replacement_text)
    else:
        new_stem = stem

    new_stem = clean_filename_stem(new_stem)
    return f"{new_stem}{path.suffix}"


def apply_rename_rule(file_name, options, index=1):
    mode = options.get("rename_mode", "")
    separator = options.get("separator", " - ")
    keep_mode = options.get("split_keep_mode", "Keep after first separator")
    replacement_text = options.get("separator_replacement", "")
    text_to_remove = options.get("text_to_remove", "")
    find_text = options.get("find_text", "")
    replace_text = options.get("replace_text", "")
    prefix_text = options.get("prefix_text", "")
    suffix_text = options.get("suffix_text", "")
    number_start = int(options.get("number_start", 1) or 1)

    path = Path(file_name)
    stem = path.stem
    suffix = path.suffix

    if mode == "Clean official audio filename":
        return clean_official_audio_filename(file_name)

    if mode == "Keep Artist - Title format":
        return clean_official_audio_filename(file_name)

    if mode == "Artist - Song Title → Song Title Only":
        return split_by_custom_separator(file_name, separator, "Keep after first separator")

    if mode == "Split filename by custom separator":
        return split_by_custom_separator(file_name, separator, keep_mode, replacement_text)

    if mode == "Remove specific text":
        new_stem = stem.replace(text_to_remove, "")
        return f"{clean_filename_stem(new_stem)}{suffix}"

    if mode == "Find and replace":
        new_stem = stem.replace(find_text, replace_text)
        return f"{clean_filename_stem(new_stem)}{suffix}"

    if mode == "Add prefix":
        new_stem = f"{prefix_text} {stem}"
        return f"{clean_filename_stem(new_stem)}{suffix}"

    if mode == "Add suffix":
        new_stem = f"{stem} {suffix_text}"
        return f"{clean_filename_stem(new_stem)}{suffix}"

    if mode == "Number tracks":
        track_no = number_start + index - 1
        new_stem = f"{track_no:02d} - {stem}"
        return f"{clean_filename_stem(new_stem)}{suffix}"

    return file_name


def preview_rename(input_folder, output_folder, options, include_subfolders=False):
    files = get_audio_files(input_folder, include_subfolders=include_subfolders)
    preview = []

    for index, source_path in enumerate(files, start=1):
        new_name = apply_rename_rule(source_path.name, options, index=index)

        if output_folder:
            destination = Path(output_folder) / new_name
        else:
            destination = source_path.with_name(new_name)

        status = "Ready"
        if destination.exists():
            status = "Duplicate name, unique name will be created"

        preview.append({
            "source": str(source_path),
            "original": source_path.name,
            "new_name": new_name,
            "destination": str(destination),
            "action": "Rename / Copy",
            "status": status,
        })

    return preview


def apply_rename(input_folder, output_folder, options, include_subfolders=False, copy_mode=True, log_callback=None):
    preview = preview_rename(input_folder, output_folder, options, include_subfolders)
    processed = 0

    for item in preview:
        source = Path(item["source"])

        if output_folder:
            destination = Path(output_folder) / item["new_name"]
        else:
            destination = source.with_name(item["new_name"])

        destination = unique_path(destination)

        if copy_mode or output_folder:
            copy_file(source, destination)
            action = "Copied"
        else:
            move_file(source, destination)
            action = "Renamed/Moved"

        processed += 1
        if log_callback:
            log_callback(f"{action}: {source.name} -> {destination.name}")

    return processed
