from src.rename_engine import preview_rename, apply_rename
from src.folder_engine import (
    preview_extract_from_subfolders,
    extract_from_subfolders,
    preview_organise_into_folders,
    organise_into_folders,
)
from src.metadata_engine import preview_metadata_changes, apply_metadata_changes
from src.converter_engine import preview_conversion, batch_convert
from src.spotdl_engine import (
    check_spotdl,
    install_or_update_spotdl,
    check_ffmpeg_for_spotdl,
    download_with_spotdl,
)


class AppController:
    def __init__(self, log_callback=None):
        self.log_callback = log_callback

    def log(self, message):
        if self.log_callback:
            self.log_callback(message)

    def rename_preview(self, input_folder, output_folder, options, include_subfolders=False):
        return preview_rename(input_folder, output_folder, options, include_subfolders)

    def rename_apply(self, input_folder, output_folder, options, include_subfolders=False, copy_mode=True):
        return apply_rename(input_folder, output_folder, options, include_subfolders, copy_mode, self.log)

    def folder_preview(self, input_folder, output_folder, mode, organise_by, separator):
        if mode == "Extract songs from subfolders into one folder":
            return preview_extract_from_subfolders(input_folder, output_folder)
        return preview_organise_into_folders(input_folder, output_folder, organise_by, separator)

    def folder_apply(self, input_folder, output_folder, mode, copy_move, organise_by, separator):
        if mode == "Extract songs from subfolders into one folder":
            return extract_from_subfolders(input_folder, output_folder, copy_move, self.log)
        return organise_into_folders(input_folder, output_folder, organise_by, copy_move, separator, self.log)

    def metadata_preview(self, paths, selected_fields, options, include_subfolders=False):
        return preview_metadata_changes(paths, selected_fields, options, include_subfolders)

    def metadata_apply(self, paths, selected_fields, options, include_subfolders=False):
        return apply_metadata_changes(paths, selected_fields, options, include_subfolders, self.log)

    def conversion_preview(self, input_folder, output_folder, output_format, include_subfolders=False):
        return preview_conversion(input_folder, output_folder, output_format, include_subfolders)

    def conversion_apply(self, input_folder, output_folder, output_format, quality, include_subfolders=False):
        return batch_convert(input_folder, output_folder, output_format, quality, include_subfolders, self.log)

    def spotdl_check(self):
        return check_spotdl()

    def spotdl_install_update(self):
        return install_or_update_spotdl(self.log)

    def ffmpeg_check(self):
        return check_ffmpeg_for_spotdl()

    def spotdl_download(self, url, output_folder, output_format="mp3", quality="auto"):
        return download_with_spotdl(url, output_folder, output_format, quality, self.log)
