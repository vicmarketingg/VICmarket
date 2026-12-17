import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import type {TikTokPage} from '@remotion/captions';
import type {Marca} from './marca';

export const BlocoLegenda: React.FC<{pagina: TikTokPage; altura: number; marca: Marca}> = ({
  pagina,
  altura,
  marca,
}) => {
  const frame = useCurrentFrame();
  const {fps, height} = useVideoConfig();
  const l = marca.legenda;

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
          fontFamily: l.fonte,
          fontWeight: l.peso,
          fontSize: l.tamanho,
          letterSpacing: l.espacoLetras,
          lineHeight: 1.15,
          textTransform: 'uppercase',
          color: l.cor,
          WebkitTextStroke: `${Math.round(l.tamanho / 6)}px ${l.contorno}`,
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
                  color: ativa ? l.corDestaque : l.cor,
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
