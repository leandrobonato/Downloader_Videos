"""
Módulo de download de vídeos do YouTube usando pytube.

Estratégia de resolução máxima:
    O YouTube serve resoluções acima de 720p apenas como streams "adaptativos"
    (DASH), nos quais vídeo e áudio vêm em arquivos separados. Este módulo:

    1. Busca o stream de vídeo adaptativo de maior resolução;
    2. Baixa também o melhor stream de áudio;
    3. Sinaliza (via DownloadResult.needs_merge) que os dois precisam ser
       mesclados — tarefa do módulo `converter` (moviepy).

    Se não houver stream adaptativo disponível, recua para o melhor stream
    progressivo (vídeo + áudio juntos, máx. 720p), que não requer mesclagem.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from pytube import YouTube
from pytube.exceptions import PytubeError

from .utils import sanitize_filename


class DownloadError(Exception):
    """Erro de download com mensagem amigável para o usuário final."""


@dataclass
class DownloadResult:
    """Resultado de um download, consumido pelo conversor e pela CLI."""

    title: str
    video_path: Path
    audio_path: Optional[Path]  # preenchido apenas em downloads adaptativos
    resolution: str
    needs_merge: bool


class VideoDownloader:
    """Encapsula a interação com o pytube.

    Args:
        output_dir: pasta de destino dos arquivos baixados.
        on_progress: callback opcional (stream, chunk, bytes_remaining)
            repassado ao pytube para exibir progresso.
    """

    def __init__(
        self,
        output_dir: str = "downloads",
        on_progress: Optional[Callable] = None,
    ) -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self._on_progress = on_progress

    # ------------------------------------------------------------------ #
    # API pública
    # ------------------------------------------------------------------ #

    def get_video_info(self, url: str) -> dict:
        """Retorna metadados do vídeo sem baixá-lo."""
        yt = self._create_youtube(url)
        return {
            "title": yt.title,
            "author": yt.author,
            "length_seconds": yt.length,
            "views": yt.views,
        }

    def download_highest_resolution(self, url: str) -> DownloadResult:
        """Baixa o vídeo na maior resolução disponível.

        Retorna um DownloadResult; quando `needs_merge` é True, o chamador
        deve mesclar `video_path` + `audio_path` com o módulo converter.
        """
        yt = self._create_youtube(url)
        title = sanitize_filename(yt.title)

        video_stream = (
            yt.streams.filter(adaptive=True, only_video=True, file_extension="mp4")
            .order_by("resolution")
            .desc()
            .first()
        )
        audio_stream = (
            yt.streams.filter(only_audio=True).order_by("abr").desc().first()
        )

        if video_stream and audio_stream:
            video_path = self._download_stream(
                video_stream, filename=f"{title}_video_temp.mp4"
            )
            audio_path = self._download_stream(
                audio_stream, filename=f"{title}_audio_temp.mp4"
            )
            return DownloadResult(
                title=title,
                video_path=video_path,
                audio_path=audio_path,
                resolution=video_stream.resolution or "desconhecida",
                needs_merge=True,
            )

        # Fallback: stream progressivo (áudio embutido, máx. 720p)
        progressive = (
            yt.streams.filter(progressive=True, file_extension="mp4")
            .order_by("resolution")
            .desc()
            .first()
        )
        if progressive is None:
            raise DownloadError(
                "Nenhum stream de vídeo disponível para este link."
            )

        video_path = self._download_stream(progressive, filename=f"{title}.mp4")
        return DownloadResult(
            title=title,
            video_path=video_path,
            audio_path=None,
            resolution=progressive.resolution or "desconhecida",
            needs_merge=False,
        )

    def download_audio_only(self, url: str) -> DownloadResult:
        """Baixa apenas a trilha de áudio (para conversão em MP3)."""
        yt = self._create_youtube(url)
        title = sanitize_filename(yt.title)

        audio_stream = (
            yt.streams.filter(only_audio=True).order_by("abr").desc().first()
        )
        if audio_stream is None:
            raise DownloadError(
                "Nenhum stream de áudio disponível para este link."
            )

        audio_path = self._download_stream(
            audio_stream, filename=f"{title}_audio_temp.mp4"
        )
        return DownloadResult(
            title=title,
            video_path=audio_path,
            audio_path=audio_path,
            resolution=audio_stream.abr or "desconhecida",
            needs_merge=False,
        )

    # ------------------------------------------------------------------ #
    # Internos
    # ------------------------------------------------------------------ #

    def _create_youtube(self, url: str) -> YouTube:
        try:
            return YouTube(url, on_progress_callback=self._on_progress)
        except PytubeError as exc:
            raise DownloadError(
                f"Não foi possível acessar o vídeo: {exc}"
            ) from exc

    def _download_stream(self, stream, filename: str) -> Path:
        try:
            saved = stream.download(
                output_path=str(self.output_dir), filename=filename
            )
        except PytubeError as exc:
            raise DownloadError(f"Falha durante o download: {exc}") from exc
        return Path(saved)
