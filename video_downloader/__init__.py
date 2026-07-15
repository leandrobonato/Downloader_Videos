"""
Video Downloader — pacote para download e conversão de vídeos do YouTube.

Módulos:
    downloader: lógica de download via pytube (maior resolução disponível).
    converter:  mesclagem de áudio/vídeo e conversão para MP3 via moviepy.
    utils:      validação de URL e sanitização de nomes de arquivo.
"""

from .downloader import VideoDownloader, DownloadResult
from .converter import merge_video_audio, convert_to_mp3

__version__ = "1.0.0"
__all__ = [
    "VideoDownloader",
    "DownloadResult",
    "merge_video_audio",
    "convert_to_mp3",
]
