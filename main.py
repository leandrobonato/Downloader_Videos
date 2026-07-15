"""
YouTube Video Downloader — ponto de entrada da aplicação.

Uso via argumentos:
    python main.py <url>                # baixa o vídeo na maior resolução
    python main.py <url> --mp3          # baixa e converte para MP3
    python main.py <url> -o minha_pasta # define a pasta de saída

Uso interativo (sem argumentos):
    python main.py
"""

import argparse
import sys

from video_downloader import (
    VideoDownloader,
    convert_to_mp3,
    merge_video_audio,
)
from video_downloader.converter import ConversionError
from video_downloader.downloader import DownloadError
from video_downloader.utils import format_duration, is_valid_youtube_url

BANNER = r"""
==========================================
   YouTube Video Downloader  v1.0
   Video em alta resolucao | Audio em MP3
==========================================
"""


def show_progress(stream, chunk, bytes_remaining):
    """Callback do pytube: desenha uma barra de progresso no terminal."""
    total = stream.filesize or 1
    done = total - bytes_remaining
    percent = done / total * 100
    bar = "#" * int(percent // 2.5) + "-" * (40 - int(percent // 2.5))
    sys.stdout.write(f"\r  [{bar}] {percent:5.1f}%")
    sys.stdout.flush()
    if bytes_remaining == 0:
        sys.stdout.write("\n")


def download_video(url: str, output_dir: str) -> None:
    """Fluxo completo de download de vídeo na maior resolução."""
    downloader = VideoDownloader(output_dir, on_progress=show_progress)

    info = downloader.get_video_info(url)
    print(f'\nTítulo:  {info["title"]}')
    print(f'Canal:   {info["author"]}')
    print(f'Duração: {format_duration(info["length_seconds"])}')

    print("\nBaixando vídeo na maior resolução disponível...")
    result = downloader.download_highest_resolution(url)
    print(f"Resolução obtida: {result.resolution}")

    if result.needs_merge:
        print("Mesclando vídeo e áudio (pode levar alguns minutos)...")
        final_path = merge_video_audio(
            result.video_path,
            result.audio_path,
            downloader.output_dir / f"{result.title}.mp4",
        )
    else:
        final_path = result.video_path

    print(f"\n[OK] Vídeo salvo em: {final_path}")


def download_mp3(url: str, output_dir: str) -> None:
    """Fluxo completo de download de áudio convertido para MP3."""
    downloader = VideoDownloader(output_dir, on_progress=show_progress)

    info = downloader.get_video_info(url)
    print(f'\nTítulo:  {info["title"]}')
    print(f'Canal:   {info["author"]}')
    print(f'Duração: {format_duration(info["length_seconds"])}')

    print("\nBaixando trilha de áudio...")
    result = downloader.download_audio_only(url)

    print("Convertendo para MP3...")
    final_path = convert_to_mp3(
        result.video_path,
        downloader.output_dir / f"{result.title}.mp3",
    )

    print(f"\n[OK] MP3 salvo em: {final_path}")


def interactive_mode(output_dir: str) -> None:
    """Modo interativo: pede o link e o formato desejado no terminal."""
    print(BANNER)

    url = input("Cole o link do YouTube: ").strip()
    if not is_valid_youtube_url(url):
        print("\n[ERRO] Link inválido. Exemplo: https://www.youtube.com/watch?v=XXXXXXXXXXX")
        sys.exit(1)

    print("\nEscolha o formato:")
    print("  1 - Vídeo MP4 (maior resolução)")
    print("  2 - Áudio MP3")
    choice = input("Opção [1/2]: ").strip()

    if choice == "2":
        download_mp3(url, output_dir)
    else:
        download_video(url, output_dir)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Baixa vídeos do YouTube na maior resolução ou converte para MP3."
    )
    parser.add_argument("url", nargs="?", help="link do vídeo do YouTube")
    parser.add_argument(
        "--mp3", action="store_true", help="baixar apenas o áudio em MP3"
    )
    parser.add_argument(
        "-o",
        "--output",
        default="downloads",
        help="pasta de saída (padrão: downloads)",
    )
    args = parser.parse_args()

    try:
        if args.url is None:
            interactive_mode(args.output)
        elif not is_valid_youtube_url(args.url):
            print("[ERRO] Link do YouTube inválido.")
            sys.exit(1)
        elif args.mp3:
            download_mp3(args.url, args.output)
        else:
            download_video(args.url, args.output)
    except (DownloadError, ConversionError) as exc:
        print(f"\n[ERRO] {exc}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\nOperação cancelada pelo usuário.")
        sys.exit(130)


if __name__ == "__main__":
    main()
