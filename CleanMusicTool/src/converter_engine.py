import shutil
import subprocess
from pathlib import Path

from src.file_utils import get_audio_files, unique_path, ensure_folder


def check_ffmpeg():
    ffmpeg_path = shutil.which("ffmpeg")
    if ffmpeg_path:
        return True, ffmpeg_path
    return False, "FFmpeg not found in system PATH."


def preview_conversion(input_folder, output_folder, output_format, include_subfolders=False):
    files = get_audio_files(input_folder, include_subfolders=include_subfolders)
    preview = []

    for source in files:
        destination = Path(output_folder) / f"{source.stem}.{output_format}"
        preview.append({
            "source": str(source),
            "destination": str(destination),
            "action": "Convert",
            "status": "Ready",
        })

    return preview


def convert_audio_file(source, destination, output_format="mp3", quality="192k", log_callback=None):
    ensure_folder(Path(destination).parent)
    destination = unique_path(destination)

    command = ["ffmpeg", "-y", "-i", str(source)]

    if output_format.lower() in ["mp3", "aac", "ogg", "m4a"] and quality != "lossless":
        command.extend(["-b:a", quality])

    command.append(str(destination))

    if log_callback:
        log_callback(f"Running FFmpeg: {' '.join(command)}")

    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )

    for line in process.stdout:
        line = line.strip()
        if line and log_callback:
            log_callback(line)

    process.wait()

    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg conversion failed for {source}")

    return destination


def batch_convert(input_folder, output_folder, output_format="mp3", quality="192k", include_subfolders=False, log_callback=None):
    available, message = check_ffmpeg()
    if not available:
        raise RuntimeError(message)

    preview = preview_conversion(input_folder, output_folder, output_format, include_subfolders)
    processed = 0

    for item in preview:
        source = Path(item["source"])
        destination = Path(item["destination"])
        convert_audio_file(source, destination, output_format, quality, log_callback)
        processed += 1

    return processed
