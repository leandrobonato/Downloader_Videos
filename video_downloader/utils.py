"""Funções utilitárias: validação de URL e sanitização de nomes de arquivo."""

import re

# Padrões aceitos: youtube.com/watch?v=, youtu.be/, youtube.com/shorts/
_YOUTUBE_URL_PATTERN = re.compile(
    r"^(https?://)?(www\.|m\.)?"
    r"(youtube\.com/(watch\?v=|shorts/)|youtu\.be/)"
    r"[\w-]{11}"
)

# Caracteres proibidos em nomes de arquivo no Windows/Linux/macOS
_INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def is_valid_youtube_url(url: str) -> bool:
    """Verifica se a string é uma URL válida de vídeo do YouTube."""
    return bool(_YOUTUBE_URL_PATTERN.match(url.strip()))


def sanitize_filename(name: str, max_length: int = 150) -> str:
    """Substitui caracteres inválidos para nome de arquivo e limita o tamanho."""
    clean = _INVALID_FILENAME_CHARS.sub(" ", name)
    clean = re.sub(r"\s+", " ", clean).strip().rstrip(".")
    return clean[:max_length].rstrip() or "video"


def format_size(num_bytes: int) -> str:
    """Formata bytes em unidade legível (KB, MB, GB)."""
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def format_duration(seconds: int) -> str:
    """Formata segundos como HH:MM:SS ou MM:SS."""
    hours, remainder = divmod(int(seconds), 3600)
    minutes, secs = divmod(remainder, 60)
    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"
