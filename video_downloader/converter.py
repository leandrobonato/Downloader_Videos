"""
Módulo de conversão e mesclagem de mídia usando moviepy.

Responsabilidades:
    - Mesclar vídeo (sem áudio) + áudio em um único MP4 — necessário para
      downloads adaptativos acima de 720p (ver downloader.py).
    - Converter qualquer arquivo com trilha de áudio em MP3.

Compatível com moviepy 1.x (`moviepy.editor`, `set_audio`) e
moviepy 2.x (`moviepy`, `with_audio`).
"""

from pathlib import Path
from typing import Union

try:  # moviepy >= 2.0
    from moviepy import AudioFileClip, VideoFileClip
except ImportError:  # moviepy 1.x
    from moviepy.editor import AudioFileClip, VideoFileClip

PathLike = Union[str, Path]


class ConversionError(Exception):
    """Erro de conversão com mensagem amigável para o usuário final."""


def merge_video_audio(
    video_path: PathLike,
    audio_path: PathLike,
    output_path: PathLike,
    remove_sources: bool = True,
) -> Path:
    """Mescla um arquivo de vídeo sem áudio com uma trilha de áudio.

    Args:
        video_path: vídeo sem trilha de áudio (stream adaptativo).
        audio_path: trilha de áudio correspondente.
        output_path: caminho do MP4 final.
        remove_sources: apaga os arquivos temporários após a mesclagem.

    Returns:
        Caminho do arquivo final gerado.
    """
    video_path, audio_path = Path(video_path), Path(audio_path)
    output_path = Path(output_path)

    video = audio = None
    try:
        video = VideoFileClip(str(video_path))
        audio = AudioFileClip(str(audio_path))

        if hasattr(video, "with_audio"):  # moviepy 2.x
            final = video.with_audio(audio)
        else:  # moviepy 1.x
            final = video.set_audio(audio)

        final.write_videofile(
            str(output_path),
            codec="libx264",
            audio_codec="aac",
            logger=None,
        )
    except Exception as exc:
        raise ConversionError(f"Falha ao mesclar áudio e vídeo: {exc}") from exc
    finally:
        if video is not None:
            video.close()
        if audio is not None:
            audio.close()

    if remove_sources:
        video_path.unlink(missing_ok=True)
        audio_path.unlink(missing_ok=True)

    return output_path


def convert_to_mp3(
    source_path: PathLike,
    output_path: PathLike,
    bitrate: str = "192k",
    remove_source: bool = True,
) -> Path:
    """Extrai/converte a trilha de áudio de um arquivo para MP3.

    Args:
        source_path: arquivo de origem (vídeo ou áudio).
        output_path: caminho do MP3 final.
        bitrate: taxa de bits do MP3 (padrão 192k).
        remove_source: apaga o arquivo de origem após a conversão.

    Returns:
        Caminho do MP3 gerado.
    """
    source_path, output_path = Path(source_path), Path(output_path)

    audio = None
    try:
        audio = AudioFileClip(str(source_path))
        audio.write_audiofile(str(output_path), bitrate=bitrate, logger=None)
    except Exception as exc:
        raise ConversionError(f"Falha ao converter para MP3: {exc}") from exc
    finally:
        if audio is not None:
            audio.close()

    if remove_source:
        source_path.unlink(missing_ok=True)

    return output_path
