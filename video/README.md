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

4. Gere o vídeo final na identidade visual de cada marca:

   ```bash
   npm run render:livia
   ```

   ```bash
   npm run render:vick
   ```

   O resultado sai em `out/video-livia.mp4` ou `out/video-vick.mp4`.

## Destaques e cortes (estilo da Lívia)

A legenda da Lívia mostra a frase em blocos de até 2 linhas, em Playfair
Display, com as palavras-chave em itálico rosé gold. Depois de rodar o
Whisper, abra o arquivo de legendas e marque:

- `*palavra*` para destacar uma palavra (de 1 a 3 por frase, pelo sentido).
  Ex.: `" *investimento*."`
- `/` no fim de uma palavra para terminar o bloco ali.
  Ex.: `" sociais/"`

Sem marcações, a legenda é dividida automaticamente: nas vírgulas e no fim
das frases, e nunca depois de palavras como "de", "que" ou "uma".

## Marcas

| Marca | Legenda | Destaque | Extra |
|---|---|---|---|
| Lívia Serpa | Playfair Display, branco quente `#F6F2E9`, frases em até 2 linhas | itálico rosé gold `#E0BBA2` nas palavras-chave | "LÍVIA SERPA / TECNOLOGIAS APLICADAS À ESTÉTICA" no topo, fundo em degradê `#182A40` → `#0E192B` |
| VICK Marketing | Inter ExtraBold, branco, caixa alta | dourado `#D4AF37` na palavra falada | sem assinatura |

No Studio dá para desligar a assinatura (`mostrarAssinatura`). Para criar
outra marca, copie um bloco em `src/marca.ts`, adicione o nome dela em
`src/VideoLegendado.tsx` (campo `marca`) e uma composição em `src/Root.tsx`.

## Onde mexer

- `src/marca.ts`: cores e fontes de cada marca.
- `src/LegendaElegante.tsx` e `src/blocos.ts`: legenda da Lívia.
- `src/Assinatura.tsx`: nome da marca no topo do vídeo.
- `src/BlocoLegenda.tsx`: visual da legenda (tamanho, fonte, contorno).
- `src/VideoLegendado.tsx`: montagem do vídeo.
- `scripts/transcrever.py`: transcrição com o Whisper.

## Licença do Remotion

O Remotion é gratuito para pessoas físicas e empresas com até 3 funcionários.
Acima disso, precisa de licença paga: https://www.remotion.dev/license
