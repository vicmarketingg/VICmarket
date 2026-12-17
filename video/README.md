# Vídeos legendados da VICK (Remotion + Whisper)

Pega um vídeo vertical (Reels/TikTok/Shorts), transcreve a fala com o Whisper
e gera um novo vídeo com legenda grande, palavra por palavra, destacando em
dourado a palavra que está sendo falada.

## Instalar (uma vez só)

Precisa ter Node 18+, Python 3.10+ e ffmpeg.

```bash
npm install
pip install -r scripts/requirements.txt
```

## Fazer um vídeo

1. Coloque o vídeo em `public/video.mp4` (vertical, 1080x1920 de preferência).
2. Gere as legendas:

   ```bash
   npm run transcrever
   ```

   Isso cria `public/legendas.json`. Dá para abrir esse arquivo e corrigir
   alguma palavra que o Whisper errou antes de renderizar.
   Para mais precisão: `python3 scripts/transcrever.py --modelo medium`.

3. Veja e ajuste no editor (abre no navegador):

   ```bash
   npm run studio
   ```

   No painel da direita dá para mudar quanto tempo cada bloco de palavras
   fica na tela (`msPorBloco`) e a altura da legenda (`alturaLegenda`).

4. Gere o vídeo final:

   ```bash
   npm run render
   ```

   O resultado sai em `out/video.mp4`.

## Onde mexer

- `src/marca.ts`: cores da marca.
- `src/BlocoLegenda.tsx`: visual da legenda (tamanho, fonte, contorno).
- `src/VideoLegendado.tsx`: montagem do vídeo.
- `scripts/transcrever.py`: transcrição com o Whisper.

## Licença do Remotion

O Remotion é gratuito para pessoas físicas e empresas com até 3 funcionários.
Acima disso, precisa de licença paga: https://www.remotion.dev/license
