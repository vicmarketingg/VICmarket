import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Bloco} from './blocos';
import type {Marca} from './marca';

// Legenda calma e editorial: o bloco inteiro aparece de uma vez, com um
// leve fade. Só as palavras-chave mudam: itálico + cor de destaque.
export const LegendaElegante: React.FC<{bloco: Bloco; altura: number; marca: Marca}> = ({
  bloco,
  altura,
  marca,
}) => {
  const frame = useCurrentFrame();
  const {height} = useVideoConfig();
  const l = marca.legenda;

  const opacidade = interpolate(frame, [0, 5], [0, 1], {extrapolateRight: 'clamp'});
  const subida = interpolate(frame, [0, 6], [14, 0], {extrapolateRight: 'clamp'});

  return (
    <AbsoluteFill>
      <div
        style={{
          position: 'absolute',
          top: height * altura,
          left: '9%',
          right: '9%',
          transform: `translateY(calc(-50% + ${subida}px))`,
          opacity: opacidade,
          textAlign: 'center',
          fontFamily: l.fonte,
          fontWeight: l.peso,
          fontSize: l.tamanho,
          lineHeight: 1.22,
          letterSpacing: l.espacoLetras,
          color: l.cor,
          textShadow:
            '0 2px 6px rgba(8,14,26,0.85), 0 0 18px rgba(8,14,26,0.65), 0 0 40px rgba(8,14,26,0.45)',
        }}
      >
        {bloco.linhas.map((linha, i) => (
          <div key={i} style={{whiteSpace: 'nowrap'}}>
            {linha.map((p, j) => (
              <span key={j}>
                {j > 0 ? ' ' : ''}
                {p.destaque ? <Destaque texto={p.texto} cor={l.corDestaque} /> : p.texto}
              </span>
            ))}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// A pontuação no fim da palavra fica na cor normal, sem itálico
const Destaque: React.FC<{texto: string; cor: string}> = ({texto, cor}) => {
  const [, palavra, pontuacao] = texto.match(/^(.*?)([.,;:!?…"”]*)$/)!;
  return (
    <>
      <span style={{fontStyle: 'italic', color: cor}}>{palavra}</span>
      {pontuacao}
    </>
  );
};

// Película escura suave na parte de baixo, atrás da legenda
export const Pelicula: React.FC = () => (
  <AbsoluteFill
    style={{
      background:
        'linear-gradient(to bottom, rgba(14,25,43,0) 48%, rgba(14,25,43,0.42) 64%, rgba(14,25,43,0.42) 74%, rgba(14,25,43,0) 90%)',
    }}
  />
);
