import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import type {Marca} from './marca';

// "LÍVIA SERPA" com o subtítulo embaixo, no topo do vídeo
export const Assinatura: React.FC<{a: NonNullable<Marca['assinatura']>}> = ({a}) => {
  const frame = useCurrentFrame();
  const opacidade = interpolate(frame, [0, 15], [0, 1], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill style={{alignItems: 'center', paddingTop: 150, opacity: opacidade}}>
      <div
        style={{
          fontFamily: a.fonteNome,
          fontWeight: 500,
          fontSize: 54,
          letterSpacing: '0.32em',
          marginRight: '-0.32em', // compensa o espaço depois da última letra
          color: a.corNome,
          textShadow: '0 2px 12px rgba(14,25,43,0.6)',
        }}
      >
        {a.nome}
      </div>
      <div style={{width: 90, height: 2, background: a.corLinha, margin: '22px 0 18px'}} />
      <div
        style={{
          fontFamily: a.fonteSubtitulo,
          fontWeight: 500,
          fontSize: 24,
          letterSpacing: '0.35em',
          marginRight: '-0.35em',
          color: a.corSubtitulo,
          textShadow: '0 2px 10px rgba(14,25,43,0.7)',
        }}
      >
        {a.subtitulo}
      </div>
    </AbsoluteFill>
  );
};
