import {useMemo} from 'react';
import {z} from 'zod';
import {
  AbsoluteFill,
  OffthreadVideo,
  Sequence,
  staticFile,
  useVideoConfig,
} from 'remotion';
import {createTikTokStyleCaptions} from '@remotion/captions';
import type {Caption, TikTokPage} from '@remotion/captions';
import {BlocoLegenda} from './BlocoLegenda';
import {Assinatura} from './Assinatura';
import {LegendaElegante, Pelicula} from './LegendaElegante';
import {montarBlocos} from './blocos';
import {marcas} from './marca';

export const propsSchema = z.object({
  // Arquivos dentro da pasta public/
  video: z.string(),
  legendas: z.string(),
  // Qual identidade visual usar
  marca: z.enum(['vick', 'liviaSerpa']),
  // Mostra o nome da marca no topo (só se a marca tiver assinatura)
  mostrarAssinatura: z.boolean(),
  // Quanto tempo cada bloco de palavras fica na tela (em milissegundos)
  msPorBloco: z.number().min(200).max(5000),
  // Altura da legenda: 0 = topo, 1 = rodapé
  alturaLegenda: z.number().min(0).max(1),
  // Preenchidos automaticamente; não precisa mexer
  temVideo: z.boolean(),
  listaLegendas: z.array(z.any()),
});

export type Props = z.infer<typeof propsSchema>;

export const VideoLegendado: React.FC<Props> = ({
  marca: nomeMarca,
  mostrarAssinatura,
  video,
  msPorBloco,
  alturaLegenda,
  temVideo,
  listaLegendas,
}) => {
  const {fps} = useVideoConfig();
  const marca = marcas[nomeMarca];

  const pages = useMemo(
    () =>
      quebrarNoFimDaFrase(
        createTikTokStyleCaptions({
          captions: listaLegendas as Caption[],
          combineTokensWithinMilliseconds: msPorBloco,
        }).pages,
      ),
    [listaLegendas, msPorBloco],
  );

  const blocos = useMemo(
    () =>
      montarBlocos(listaLegendas as Caption[], {
        // ~0,45 da altura da letra é a largura média de um caractere; 860px é a
        // largura segura, longe dos ícones laterais do Instagram e do TikTok
        letrasPorLinha: Math.floor(860 / (marca.legenda.tamanho * 0.45)),
        palavrasPorLinha: 6,
      }),
    [listaLegendas, marca],
  );

  return (
    <AbsoluteFill style={{background: marca.fundo}}>
      {temVideo ? (
        <OffthreadVideo src={staticFile(video)} style={{objectFit: 'cover'}} />
      ) : (
        <AvisoSemVideo />
      )}

      {mostrarAssinatura && marca.assinatura ? <Assinatura a={marca.assinatura} /> : null}

      {marca.estilo === 'elegante' ? (
        <>
          <Pelicula />
          {blocos.map((bloco, i) => {
            const inicio = Math.round((bloco.inicioMs / 1000) * fps);
            const fim = Math.round((bloco.fimMs / 1000) * fps);
            return (
              <Sequence key={i} from={inicio} durationInFrames={Math.max(1, fim - inicio)} layout="none">
                <LegendaElegante bloco={bloco} altura={alturaLegenda} marca={marca} />
              </Sequence>
            );
          })}
        </>
      ) : null}

      {marca.estilo === 'karaoke' && pages.map((pagina, i) => {
        const proxima = pages[i + 1] ?? null;
        const inicio = Math.round((pagina.startMs / 1000) * fps);
        const fimMs = Math.min(
          proxima ? proxima.startMs : Infinity,
          pagina.startMs + pagina.durationMs + msPorBloco,
        );
        const duracao = Math.max(1, Math.round(((fimMs - pagina.startMs) / 1000) * fps));
        return (
          <Sequence key={i} from={inicio} durationInFrames={duracao} layout="none">
            <BlocoLegenda pagina={pagina} altura={alturaLegenda} marca={marca} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

// Aparece no Studio enquanto não há vídeo em public/
const AvisoSemVideo: React.FC = () => (
  <AbsoluteFill
    style={{
      justifyContent: 'center',
      alignItems: 'center',
      color: 'rgba(255,255,255,0.35)',
      fontFamily: 'Montserrat',
      fontWeight: 500,
      fontSize: 34,
    }}
  >
    (sem vídeo em public/)
  </AbsoluteFill>
);

// Separa num bloco novo a palavra que vem depois de ponto final, "?" ou "!",
// pra uma frase não dividir a tela com o começo da próxima
const quebrarNoFimDaFrase = (pages: TikTokPage[]): TikTokPage[] =>
  pages.flatMap((pagina) => {
    const grupos: TikTokPage['tokens'][] = [[]];
    pagina.tokens.forEach((t, i) => {
      grupos[grupos.length - 1].push(t);
      const fimDeFrase = /[.?!…]$/.test(t.text.trim());
      if (fimDeFrase && i < pagina.tokens.length - 1) grupos.push([]);
    });
    return grupos.map((tokens) => ({
      text: tokens.map((t) => t.text).join(''),
      startMs: tokens[0].fromMs,
      durationMs: tokens[tokens.length - 1].toMs - tokens[0].fromMs,
      tokens,
    }));
  });
