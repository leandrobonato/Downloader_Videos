# 🎬 YouTube Video Downloader

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![pytube](https://img.shields.io/badge/pytube-15.0%2B-red)
![moviepy](https://img.shields.io/badge/moviepy-1.0%2B-orange)
![License](https://img.shields.io/badge/Licen%C3%A7a-MIT-green)

Aplicação de linha de comando em **Python** que baixa vídeos do YouTube na **maior resolução disponível** (incluindo 1080p e superiores) e, opcionalmente, converte o conteúdo para **MP3** — tudo com uma interface simples e amigável no terminal.

---

## ✨ Funcionalidades

- 📥 **Download em alta resolução** — vai além do limite de 720p dos downloads convencionais: baixa os streams adaptativos de vídeo e áudio separadamente e os mescla automaticamente em um único MP4.
- 🎵 **Conversão para MP3** — extraia apenas o áudio de qualquer vídeo, com bitrate de 192 kbps.
- 📊 **Barra de progresso em tempo real** no terminal.
- 🖥️ **Dois modos de uso** — interativo (guiado por menu) ou por argumentos de linha de comando (automatizável em scripts).
- 🛡️ **Validação de links** e tratamento de erros com mensagens claras para o usuário final.
- 🧩 **Arquitetura modular** — download, conversão e utilidades em módulos independentes, fáceis de reutilizar e testar.

## 🖼️ Demonstração

```text
==========================================
   YouTube Video Downloader  v1.0
   Video em alta resolucao | Audio em MP3
==========================================

Cole o link do YouTube: https://www.youtube.com/watch?v=XXXXXXXXXXX

Escolha o formato:
  1 - Vídeo MP4 (maior resolução)
  2 - Áudio MP3
Opção [1/2]: 1

Título:  Nome do Vídeo
Canal:   Nome do Canal
Duração: 10:32

Baixando vídeo na maior resolução disponível...
  [########################################] 100.0%
Resolução obtida: 1080p
Mesclando vídeo e áudio (pode levar alguns minutos)...

[OK] Vídeo salvo em: downloads\Nome do Vídeo.mp4
```

## 🚀 Instalação

### Pré-requisitos

- [Python 3.8+](https://www.python.org/downloads/)
- [FFmpeg](https://ffmpeg.org/download.html) instalado e disponível no PATH (usado pelo moviepy para mesclagem e conversão)

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/Downloader_Videos.git
cd Downloader_Videos

# 2. (Opcional, recomendado) Crie um ambiente virtual
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/macOS

# 3. Instale as dependências
pip install -r requirements.txt
```

## 📖 Como usar

### Modo interativo

```bash
python main.py
```

O programa pergunta o link e o formato desejado.

### Modo por argumentos

```bash
# Baixar vídeo na maior resolução
python main.py "https://www.youtube.com/watch?v=XXXXXXXXXXX"

# Baixar apenas o áudio em MP3
python main.py "https://www.youtube.com/watch?v=XXXXXXXXXXX" --mp3

# Escolher a pasta de saída
python main.py "https://www.youtube.com/watch?v=XXXXXXXXXXX" -o "C:\Meus Videos"
```

## 🏗️ Estrutura do projeto

```text
Downloader_Videos/
├── main.py                    # CLI: argumentos, modo interativo e progresso
├── video_downloader/
│   ├── __init__.py            # API pública do pacote
│   ├── downloader.py          # Download via pytube (streams adaptativos)
│   ├── converter.py           # Mesclagem A/V e conversão MP3 via moviepy
│   └── utils.py               # Validação de URL e sanitização de nomes
├── requirements.txt
├── docs/
│   └── DOCUMENTACAO.md        # Documentação técnica completa
└── README.md
```

## 🛠️ Tecnologias

| Tecnologia | Papel no projeto |
|---|---|
| [Python](https://www.python.org/) | Linguagem base da aplicação |
| [pytube](https://pytube.io/) | Acesso aos streams do YouTube e download |
| [moviepy](https://zulko.github.io/moviepy/) | Mesclagem de áudio/vídeo e conversão para MP3 |
| [FFmpeg](https://ffmpeg.org/) | Motor de codificação usado pelo moviepy |

## ⚠️ Observações importantes

- O `pytube` depende da estrutura interna do YouTube e pode parar de funcionar temporariamente quando o site muda. Se ocorrerem erros como `HTTP 400` ou `RegexMatchError`, atualize a biblioteca (`pip install -U pytube`) ou considere o fork mantido pela comunidade [`pytubefix`](https://pypi.org/project/pytubefix/), que possui API compatível.
- Este projeto tem fins **educacionais e de portfólio**. Baixe apenas conteúdos que você tenha direito de usar, respeitando os [Termos de Serviço do YouTube](https://www.youtube.com/t/terms) e os direitos autorais dos criadores.

## 📚 Documentação

A documentação técnica completa — arquitetura, referência de API dos módulos, fluxo de execução e guia de solução de problemas — está em [docs/DOCUMENTACAO.md](docs/DOCUMENTACAO.md).

## 👤 Autor

**Leandro Miozzo Bonato**

Projeto desenvolvido para portfólio — demonstra domínio de Python, arquitetura modular, integração de bibliotecas de mídia e construção de interfaces de linha de comando.

## 📄 Licença

Distribuído sob a licença MIT. Sinta-se livre para usar, estudar e adaptar.
