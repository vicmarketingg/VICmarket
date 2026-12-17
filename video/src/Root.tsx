import {Composition, staticFile} from 'remotion';
import {parseMedia} from '@remotion/media-parser';
import type {Caption} from '@remotion/captions';
import {VideoLegendado, propsSchema} from './VideoLegendado';

const FPS = 30;
const DURACAO_PADRAO = FPS * 10;

const carregarLegendas = async (arquivo: string): Promise<Caption[]> => {
  try {
    const res = await fetch(staticFile(arquivo));
    if (!res.ok) return [];
    return (await res.json()) as Caption[];
  } catch {
    return [];
  }
};

const duracaoDoVideo = async (arquivo: string): Promise<number | null> => {
  try {
    const {slowDurationInSeconds} = await parseMedia({
      src: staticFile(arquivo),
      fields: {slowDurationInSeconds: true},
      acknowledgeRemotionLicense: true,
    });
    return Math.ceil(slowDurationInSeconds * FPS);
  } catch {
    return null;
  }
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="VideoLegendado"
        component={VideoLegendado}
        fps={FPS}
        width={1080}
        height={1920}
        durationInFrames={DURACAO_PADRAO}
        schema={propsSchema}
        defaultProps={{
          marca: 'vick',
          mostrarAssinatura: true,
          video: 'video.mp4',
          legendas: 'legendas.json',
          msPorBloco: 1200,
          alturaLegenda: 0.7,
          temVideo: false,
          listaLegendas: [],
        }}
        // Lê o vídeo e as legendas da pasta public/ antes de renderizar.
        // A duração final acompanha a do vídeo.
        calculateMetadata={async ({props}) => {
          const [frames, listaLegendas] = await Promise.all([
            duracaoDoVideo(props.video),
            carregarLegendas(props.legendas),
          ]);
          const fimLegendas = listaLegendas.length
            ? Math.ceil((listaLegendas[listaLegendas.length - 1].endMs / 1000) * FPS)
            : 0;
          return {
            durationInFrames: frames ?? Math.max(fimLegendas, DURACAO_PADRAO),
            props: {...props, temVideo: frames !== null, listaLegendas},
          };
        }}
      />
      <Composition
        id="LiviaSerpa"
        component={VideoLegendado}
        fps={FPS}
        width={1080}
        height={1920}
        durationInFrames={DURACAO_PADRAO}
        schema={propsSchema}
        defaultProps={{
          marca: 'liviaSerpa',
          mostrarAssinatura: true,
          video: 'video.mp4',
          legendas: 'legendas.json',
          msPorBloco: 1200,
          alturaLegenda: 0.66,
          temVideo: false,
          listaLegendas: [],
        }}
        // Lê o vídeo e as legendas da pasta public/ antes de renderizar.
        // A duração final acompanha a do vídeo.
        calculateMetadata={async ({props}) => {
          const [frames, listaLegendas] = await Promise.all([
            duracaoDoVideo(props.video),
            carregarLegendas(props.legendas),
          ]);
          const fimLegendas = listaLegendas.length
            ? Math.ceil((listaLegendas[listaLegendas.length - 1].endMs / 1000) * FPS)
            : 0;
          return {
            durationInFrames: frames ?? Math.max(fimLegendas, DURACAO_PADRAO),
            props: {...props, temVideo: frames !== null, listaLegendas},
          };
        }}
      />
    </>
  );
};
