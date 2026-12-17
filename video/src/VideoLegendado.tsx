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
import type {Caption} from '@remotion/captions';
import {BlocoLegenda} from './BlocoLegenda';
import {Assinatura} from './Assinatura';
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

  const {pages} = useMemo(
    () =>
      createTikTokStyleCaptions({
        captions: listaLegendas as Caption[],
        combineTokensWithinMilliseconds: msPorBloco,
      }),
    [listaLegendas, msPorBloco],
  );

  return (
    <AbsoluteFill style={{background: marca.fundo}}>
      {temVideo ? (
        <OffthreadVideo src={staticFile(video)} style={{objectFit: 'cover'}} />
      ) : (
        <AvisoSemVideo />
      )}

      {mostrarAssinatura && marca.assinatura ? <Assinatura a={marca.assinatura} /> : null}

      {pages.map((pagina, i) => {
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
