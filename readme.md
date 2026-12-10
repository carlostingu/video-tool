# video-tool

Uma ferramenta simples para baixar, processar e organizar vídeos de diferentes plataformas em um único lugar, utilizando ferramentas gratuitas e open source.

## Sobre o projeto

Desenvolvi o **video-tool** porque precisava baixar vídeos para utilizar como referência e modelar conteúdos, mas não queria depender de serviços pagos ou de várias ferramentas diferentes.

A ideia foi reunir tudo em uma única aplicação, tornando o processo mais simples, rápido e acessível.

O projeto utiliza:

- **yt-dlp:** download de vídeos.
- **FFmpeg:** processamento e conversão de áudio e vídeo.
- **FFprobe:** análise de informações dos arquivos de mídia.
- **Whisper:** transcrição de áudio e geração de legendas, utilizando a biblioteca Python.

## Requisitos

Antes de executar o projeto, você precisa ter:

- Python instalado.
- FFmpeg.
- FFprobe.
- yt-dlp.

Os executáveis `ffmpeg.exe`, `ffprobe.exe` e `yt-dlp.exe` devem estar disponíveis na raiz do projeto ou acessíveis pelo sistema.

O Whisper não precisa de um executável separado, pois é utilizado diretamente através da biblioteca Python e suas dependências.

## Instalação

**1. Ative o ambiente virtual**

Na raiz do projeto, execute:

```bat
Scripts\activate.bat
```

**2. Instale as dependências**

```bash
pip install -r requirements.txt
```

**3. Execute a aplicação**

Utilize o script de inicialização disponibilizado no projeto.

## Cookies do TikTok (Opcional)

Caso queira utilizar sua própria sessão do TikTok, você pode criar um arquivo chamado `cookies.txt` na raiz do projeto.

```text
video-tool/
├── cookies.txt
├── ffmpeg.exe
├── ffprobe.exe
├── yt-dlp.exe
├── main.spec
├── pyproject.toml
├── requirements.txt
└── ...
```

Quando disponível, o sistema poderá utilizar os cookies para realizar operações que dependam de uma sessão autenticada.

**Importante:** Não compartilhe seu arquivo `cookies.txt` e evite enviá-lo para repositórios públicos. Ele pode conter informações sensíveis da sua conta.

## Estrutura do projeto

```text
video-tool/
├── Include/
├── Lib/
├── Scripts/
├── share/
├── src/
├── temp/
├── .gitignore
├── ffmpeg.exe
├── ffprobe.exe
├── main.spec
├── pyproject.toml
├── python.exe
├── README.md
├── requirements.txt
├── video-tool.db
└── yt-dlp.exe
```

## Status do desenvolvimento

O projeto continua em desenvolvimento.

Alguns tratamentos e funcionalidades ainda precisam ser implementados, principalmente para:

- YouTube Shorts.
- Instagram Reels.

Novas melhorias e ajustes serão adicionados conforme a necessidade.

## Objetivo

Manter uma ferramenta gratuita, prática e centralizada para download, processamento e geração de legendas de vídeos, sem depender de plataformas pagas ou de múltiplos serviços externos.

---

**video-tool** — Uma ferramenta feita para resolver um problema real, sem complicar o processo.