# Documentação Técnica — YouTube Video Downloader

> Versão 1.0 · Última atualização: julho/2026

## 1. Visão geral

Aplicação CLI em Python que baixa vídeos do YouTube na maior resolução disponível e converte áudio para MP3. O projeto é dividido em uma camada de interface (`main.py`) e um pacote de domínio (`video_downloader/`) com três módulos independentes.

```text
┌─────────────────────────────────────────────────┐
│                    main.py                      │
│   CLI: argparse, modo interativo, progresso     │
└───────────────┬─────────────────────────────────┘
                │
┌───────────────▼───────────┐   ┌─────────────────────────┐
│ video_downloader/          │   │ video_downloader/       │
│ downloader.py (pytube)     │──▶│ converter.py (moviepy)  │
│ - metadados                │   │ - mesclagem A/V         │
│ - streams adaptativos      │   │ - conversão MP3         │
│ - fallback progressivo     │   └─────────────────────────┘
└───────────────┬───────────┘
                │
┌───────────────▼───────────┐
│ video_downloader/utils.py  │
│ validação, sanitização,    │
│ formatação                 │
└───────────────────────────┘
```

## 2. Conceito-chave: streams progressivos vs. adaptativos

O YouTube distribui vídeos de duas formas:

| Tipo | Conteúdo | Resolução máxima | Pós-processamento |
|---|---|---|---|
| **Progressivo** | Vídeo + áudio no mesmo arquivo | 720p | Nenhum |
| **Adaptativo (DASH)** | Vídeo e áudio em arquivos separados | Máxima do vídeo (1080p, 4K...) | Mesclagem obrigatória |

Para cumprir o requisito de "maior resolução", o `downloader.py` prioriza streams **adaptativos** e delega a mesclagem ao `converter.py` (moviepy + FFmpeg). Se não houver adaptativos, recua para o melhor progressivo.

## 3. Referência dos módulos

### 3.1 `video_downloader.downloader`

#### Classe `VideoDownloader(output_dir="downloads", on_progress=None)`

Encapsula toda a interação com o pytube. Cria a pasta de saída automaticamente.

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `output_dir` | `str` | Pasta de destino dos downloads |
| `on_progress` | `Callable` | Callback pytube `(stream, chunk, bytes_remaining)` |

**Métodos:**

- **`get_video_info(url) -> dict`** — retorna `title`, `author`, `length_seconds` e `views` sem baixar o vídeo.
- **`download_highest_resolution(url) -> DownloadResult`** — baixa vídeo adaptativo de maior resolução + melhor áudio (`needs_merge=True`), ou o melhor progressivo como fallback (`needs_merge=False`).
- **`download_audio_only(url) -> DownloadResult`** — baixa apenas o melhor stream de áudio, para posterior conversão em MP3.

#### Dataclass `DownloadResult`

| Campo | Tipo | Descrição |
|---|---|---|
| `title` | `str` | Título sanitizado (seguro para nome de arquivo) |
| `video_path` | `Path` | Arquivo de vídeo (ou de áudio, em `download_audio_only`) |
| `audio_path` | `Path \| None` | Trilha de áudio separada, quando adaptativo |
| `resolution` | `str` | Resolução do vídeo ou bitrate do áudio |
| `needs_merge` | `bool` | Se `True`, mesclar com `merge_video_audio` |

#### Exceção `DownloadError`

Lançada em qualquer falha do pytube, com mensagem amigável. A CLI a captura e exibe sem traceback.

### 3.2 `video_downloader.converter`

Compatível com moviepy 1.x e 2.x (detecta `with_audio` vs. `set_audio` e o caminho de import correto).

- **`merge_video_audio(video_path, audio_path, output_path, remove_sources=True) -> Path`**
  Mescla vídeo sem áudio + trilha de áudio em um MP4 (`libx264` + `aac`). Remove os arquivos temporários ao final, salvo se `remove_sources=False`.

- **`convert_to_mp3(source_path, output_path, bitrate="192k", remove_source=True) -> Path`**
  Extrai a trilha de áudio de qualquer arquivo e grava como MP3.

- **Exceção `ConversionError`** — falhas do moviepy/FFmpeg com mensagem amigável.

### 3.3 `video_downloader.utils`

- **`is_valid_youtube_url(url) -> bool`** — aceita `youtube.com/watch?v=`, `youtu.be/` e `youtube.com/shorts/`, com ou sem `https://`/`www.`.
- **`sanitize_filename(name, max_length=150) -> str`** — remove caracteres inválidos para nome de arquivo no Windows/Linux/macOS.
- **`format_size(num_bytes) -> str`** — bytes → `"12.3 MB"`.
- **`format_duration(seconds) -> str`** — segundos → `"MM:SS"` ou `"HH:MM:SS"`.

### 3.4 `main.py`

| Função | Responsabilidade |
|---|---|
| `main()` | Parse de argumentos e roteamento para os fluxos |
| `interactive_mode(output_dir)` | Menu guiado no terminal |
| `download_video(url, output_dir)` | Fluxo: info → download → mesclagem (se necessário) |
| `download_mp3(url, output_dir)` | Fluxo: info → download de áudio → conversão MP3 |
| `show_progress(...)` | Barra de progresso ASCII conectada ao pytube |

**Argumentos da CLI:**

```text
python main.py [url] [--mp3] [-o/--output PASTA]

url          link do YouTube (omitido → modo interativo)
--mp3        baixa apenas o áudio e converte para MP3
-o, --output pasta de saída (padrão: downloads)
```

**Códigos de saída:** `0` sucesso · `1` erro de validação/download/conversão · `130` interrompido pelo usuário (Ctrl+C).

## 4. Fluxo de execução (download de vídeo)

1. CLI valida a URL (`is_valid_youtube_url`).
2. `get_video_info` exibe título, canal e duração.
3. `download_highest_resolution` baixa vídeo adaptativo + áudio (arquivos `*_temp`), com progresso no terminal.
4. Se `needs_merge`, `merge_video_audio` gera o MP4 final e apaga os temporários.
5. CLI informa o caminho do arquivo salvo.

No fluxo MP3, os passos 3–4 são substituídos por `download_audio_only` + `convert_to_mp3`.

## 5. Uso como biblioteca

O pacote pode ser importado em outros projetos:

```python
from video_downloader import VideoDownloader, merge_video_audio, convert_to_mp3

dl = VideoDownloader(output_dir="saida")
resultado = dl.download_highest_resolution("https://youtu.be/XXXXXXXXXXX")

if resultado.needs_merge:
    merge_video_audio(
        resultado.video_path,
        resultado.audio_path,
        dl.output_dir / f"{resultado.title}.mp4",
    )
```

## 6. Solução de problemas

| Sintoma | Causa provável | Solução |
|---|---|---|
| `HTTP Error 400/410`, `RegexMatchError` | YouTube mudou a estrutura interna; pytube desatualizado | `pip install -U pytube`; se persistir, migrar para [`pytubefix`](https://pypi.org/project/pytubefix/) (API compatível: trocar `from pytube import ...` por `from pytubefix import ...` em `downloader.py`) |
| `OSError: ffmpeg not found` na mesclagem/MP3 | FFmpeg ausente do PATH | Instalar FFmpeg e reiniciar o terminal (`ffmpeg -version` para conferir) |
| `VideoUnavailable` | Vídeo privado, removido ou com restrição de região/idade | Verificar o link no navegador |
| Mesclagem muito lenta | Reencodificação `libx264` em vídeos longos/4K | Comportamento esperado; depende de CPU |
| Nome do arquivo diferente do título | Caracteres inválidos removidos por `sanitize_filename` | Comportamento esperado |

## 7. Possíveis evoluções

- Download de playlists completas (`pytube.Playlist`).
- Interface gráfica (Tkinter/PyQt) ou API web (FastAPI).
- Escolha manual de resolução e bitrate.
- Downloads paralelos com `concurrent.futures`.
- Testes automatizados com `pytest` e mocks do pytube.
