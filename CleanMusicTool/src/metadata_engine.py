from pathlib import Path
from mutagen import File as MutagenFile
from mutagen.easyid3 import EasyID3
from mutagen.id3 import ID3NoHeaderError

from src.file_utils import get_audio_files, filename_without_extension


FIELD_MAP = {
    "Title": "title",
    "Artist": "artist",
    "Album": "album",
    "Album Artist": "albumartist",
    "Genre": "genre",
    "Year": "date",
    "Track Number": "tracknumber",
    "Composer": "composer",
    "Comment": "comment",
}


def load_audio(path):
    try:
        audio = MutagenFile(path, easy=True)
        return audio
    except Exception:
        return None


def read_field(path, field_name):
    audio = load_audio(path)
    if audio is None:
        return ""

    key = FIELD_MAP.get(field_name)
    if not key:
        return ""

    value = audio.get(key, [""])
    if isinstance(value, list):
        return value[0] if value else ""
    return str(value)


def calculate_new_value(current_value, file_path, field_name, options):
    mode = options.get("metadata_mode", "")
    fixed_value = options.get("fixed_value", "")
    text_to_remove = options.get("meta_text_to_remove", "")
    find_text = options.get("meta_find_text", "")
    replace_text = options.get("meta_replace_text", "")
    separator = options.get("meta_separator", " - ")
    keep_mode = options.get("meta_split_keep_mode", "Keep after first separator")
    copy_from_field = options.get("copy_from_field", "Artist")

    if mode == "Set fixed value":
        return fixed_value

    if mode == "Remove specific text":
        return current_value.replace(text_to_remove, "").strip()

    if mode == "Find and replace":
        return current_value.replace(find_text, replace_text).strip()

    if mode == "Split by custom separator":
        if not separator or separator not in current_value:
            return current_value

        if keep_mode == "Keep after first separator":
            return current_value.split(separator, 1)[1].strip()
        if keep_mode == "Keep before first separator":
            return current_value.split(separator, 1)[0].strip()
        if keep_mode == "Keep after last separator":
            return current_value.rsplit(separator, 1)[1].strip()
        if keep_mode == "Keep before last separator":
            return current_value.rsplit(separator, 1)[0].strip()

        return current_value

    if mode == "Copy filename to metadata":
        return filename_without_extension(file_path)

    if mode == "Copy metadata field to another field":
        return read_field(file_path, copy_from_field)

    if mode == "Clear selected field":
        return ""

    return current_value


def preview_metadata_changes(paths, selected_fields, options, include_subfolders=False):
    files = []
    for path in paths:
        p = Path(path)
        if p.is_dir():
            files.extend(get_audio_files(p, include_subfolders=include_subfolders))
        elif p.is_file():
            files.append(p)

    preview = []

    for file_path in files:
        audio = load_audio(file_path)
        if audio is None:
            preview.append({
                "file": str(file_path),
                "field": "",
                "original": "",
                "new": "",
                "action": "Metadata",
                "status": "Unsupported / cannot read",
            })
            continue

        for field in selected_fields:
            current_value = read_field(file_path, field)
            new_value = calculate_new_value(current_value, file_path, field, options)

            preview.append({
                "file": str(file_path),
                "field": field,
                "original": current_value,
                "new": new_value,
                "action": options.get("metadata_mode", ""),
                "status": "Ready",
            })

    return preview


def apply_metadata_changes(paths, selected_fields, options, include_subfolders=False, log_callback=None):
    files = []
    for path in paths:
        p = Path(path)
        if p.is_dir():
            files.extend(get_audio_files(p, include_subfolders=include_subfolders))
        elif p.is_file():
            files.append(p)

    processed = 0

    for file_path in files:
        audio = load_audio(file_path)
        if audio is None:
            if log_callback:
                log_callback(f"Skipped unsupported metadata file: {file_path}")
            continue

        if options.get("metadata_mode") == "Remove all metadata":
            try:
                audio.delete()
                audio.save()
                processed += 1
                if log_callback:
                    log_callback(f"Removed all metadata: {file_path.name}")
            except Exception as error:
                if log_callback:
                    log_callback(f"Metadata remove failed: {file_path.name} - {error}")
            continue

        for field in selected_fields:
            key = FIELD_MAP.get(field)
            if not key:
                continue

            current_value = read_field(file_path, field)
            new_value = calculate_new_value(current_value, file_path, field, options)

            try:
                if new_value == "":
                    if key in audio:
                        del audio[key]
                else:
                    audio[key] = [new_value]
                audio.save()
                processed += 1

                if log_callback:
                    log_callback(f"{file_path.name} | {field}: '{current_value}' -> '{new_value}'")

            except Exception as error:
                if log_callback:
                    log_callback(f"Metadata update failed: {file_path.name} | {field} - {error}")

    return processed
