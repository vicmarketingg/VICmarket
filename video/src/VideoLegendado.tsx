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
import {cores} from './marca';

export const propsSchema = z.object({
  // Arquivos dentro da pasta public/
  video: z.string(),
  legendas: z.string(),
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
  video,
  msPorBloco,
  alturaLegenda,
  temVideo,
  listaLegendas,
}) => {
  const {fps} = useVideoConfig();

  const {pages} = useMemo(
    () =>
      createTikTokStyleCaptions({
        captions: listaLegendas as Caption[],
        combineTokensWithinMilliseconds: msPorBloco,
      }),
    [listaLegendas, msPorBloco],
  );

  return (
    <AbsoluteFill style={{backgroundColor: cores.tinta}}>
      {temVideo ? (
        <OffthreadVideo src={staticFile(video)} style={{objectFit: 'cover'}} />
      ) : (
        <FundoSemVideo />
      )}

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
            <BlocoLegenda pagina={pagina} altura={alturaLegenda} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

// Aparece no Studio enquanto não há vídeo em public/video.mp4
const FundoSemVideo: React.FC = () => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(circle at 30% 20%, ${cores.vermelho}, ${cores.vermelhoEscuro} 60%, ${cores.tinta})`,
      justifyContent: 'center',
      alignItems: 'center',
      color: cores.douradoClaro,
      fontFamily: 'sans-serif',
      fontSize: 44,
      textAlign: 'center',
      padding: 80,
    }}
  >
    Coloque seu vídeo em public/video.mp4
  </AbsoluteFill>
);
