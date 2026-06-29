import shutil
import subprocess
import sys
from pathlib import Path


def run_command(command, log_callback=None):
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        shell=True,
        bufsize=1,
    )

    for line in process.stdout:
        line = line.replace("\r", "\n")

        for part in line.split("\n"):
            part = part.strip()

            if part and log_callback:
                log_callback(part)

    process.wait()
    return process.returncode


def check_spotdl():
    path = shutil.which("spotdl")

    if path:
        return True, f"spotDL is installed: {path}"

    return False, "spotDL is not installed."


def install_or_update_spotdl(log_callback=None):
    command = f'"{sys.executable}" -m pip install --upgrade spotdl'
    return run_command(command, log_callback)


def check_ffmpeg_for_spotdl():
    path = shutil.which("ffmpeg")

    if path:
        return True, f"FFmpeg is available: {path}"

    return False, "FFmpeg not found. Install system FFmpeg and add it to Windows PATH."


def download_with_spotdl(
    spotify_url,
    output_folder,
    output_format="mp3",
    quality="auto",
    log_callback=None
):
    Path(output_folder).mkdir(parents=True, exist_ok=True)

    command = (
        f'spotdl "{spotify_url}" '
        f'--output "{output_folder}" '
        f'--format {output_format}'
    )

    if quality and quality != "auto":
        command += f" --bitrate {quality}"

    if log_callback:
        log_callback(f"Running: {command}")

    result = run_command(command, log_callback)

    if result != 0:
        raise RuntimeError("spotDL download failed. Check URL, internet, spotDL, and FFmpeg.")

    return result
