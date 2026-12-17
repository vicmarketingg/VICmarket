import {AbsoluteFill, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {TikTokPage} from '@remotion/captions';
import {loadFont} from '@remotion/fonts';
import {cores} from './marca';

// Fonte guardada no projeto (public/fontes), então renderiza mesmo sem internet
const fontFamily = 'Inter';
loadFont({family: fontFamily, url: staticFile('fontes/Inter-ExtraBold.woff2'), weight: '800'});

export const BlocoLegenda: React.FC<{pagina: TikTokPage; altura: number}> = ({
  pagina,
  altura,
}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();

  // Entrada com um leve "pulo"
  const entrada = spring({frame, fps, config: {damping: 200}, durationInFrames: 6});
  const escala = interpolate(entrada, [0, 1], [0.85, 1]);

  // Tempo absoluto (em ms) do frame atual
  const agoraMs = pagina.startMs + (frame / fps) * 1000;

  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'center'}}>
      <div
        style={{
          position: 'absolute',
          top: height * altura,
          transform: `translateY(-50%) scale(${escala})`,
          width: '86%',
          textAlign: 'center',
          fontFamily,
          fontWeight: 800,
          fontSize: 86,
          lineHeight: 1.15,
          textTransform: 'uppercase',
          color: cores.branco,
          WebkitTextStroke: `14px ${cores.tinta}`,
          paintOrder: 'stroke',
          whiteSpace: 'pre-wrap',
        }}
      >
        {pagina.tokens.map((t) => {
          const ativa = t.fromMs <= agoraMs && agoraMs < t.toMs;
          // O espaço antes da palavra fica fora do bloco, senão ele some
          const espaco = t.text.startsWith(' ') ? ' ' : '';
          return (
            <span key={t.fromMs}>
              {espaco}
              <span
                style={{
                  color: ativa ? cores.dourado : cores.branco,
                  display: 'inline-block',
                  margin: '0 0.04em',
                }}
              >
                {t.text.trim()}
              </span>
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
