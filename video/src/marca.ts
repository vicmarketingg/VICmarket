import {staticFile} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Cada marca define as cores e as fontes do vídeo.
// Para criar uma marca nova, copie um dos blocos abaixo e troque os valores.
export type Marca = {
  nome: string;
  fundo: string; // aparece quando não há vídeo
  // karaoke: palavra por palavra, em caixa alta, a palavra falada muda de cor
  // elegante: frase em blocos de até 2 linhas, palavras-chave em itálico
  estilo: 'karaoke' | 'elegante';
  legenda: {
    fonte: string;
    peso: number;
    tamanho: number;
    cor: string;
    corDestaque: string; // palavra falada (karaoke) ou palavra-chave (elegante)
    contorno: string;
    espacoLetras: string;
  };
  // Assinatura com o nome da marca (opcional)
  assinatura?: {
    nome: string;
    subtitulo: string;
    fonteNome: string;
    fonteSubtitulo: string;
    corNome: string;
    corSubtitulo: string;
    corLinha: string;
  };
};

const fonte = (family: string, arquivo: string, weight: string) =>
  loadFont({family, url: staticFile(`fontes/${arquivo}`), weight});

// Fontes guardadas em public/fontes, então o vídeo renderiza sem internet
fonte('Inter', 'Inter-ExtraBold.woff2', '800');
fonte('Montserrat', 'Montserrat-Bold.woff2', '700');
fonte('Montserrat', 'Montserrat-Medium.woff2', '500');
fonte('Playfair Display', 'PlayfairDisplay-Medium.woff2', '500');
fonte('Playfair Display', 'PlayfairDisplay-Regular.woff2', '400');
loadFont({
  family: 'Playfair Display',
  url: staticFile('fontes/PlayfairDisplay-Italic.woff2'),
  weight: '400',
  style: 'italic',
});

export const vick: Marca = {
  nome: 'VICK Marketing',
  fundo: 'radial-gradient(circle at 30% 20%, #B11226, #7A0C1A 60%, #1A1714)',
  estilo: 'karaoke',
  legenda: {
    fonte: 'Inter',
    peso: 800,
    tamanho: 86,
    cor: '#FFFFFF',
    corDestaque: '#D4AF37',
    contorno: '#1A1714',
    espacoLetras: '0',
  },
};

export const liviaSerpa: Marca = {
  nome: 'Lívia Serpa',
  fundo: 'linear-gradient(to bottom, #182A40, #0E192B)',
  estilo: 'elegante',
  legenda: {
    fonte: 'Playfair Display',
    peso: 400,
    tamanho: 60,
    cor: '#F6F2E9', // branco quente
    corDestaque: '#E0BBA2', // rosé gold, sempre em itálico
    contorno: '#0E192B',
    espacoLetras: '0',
  },
  assinatura: {
    nome: 'LÍVIA SERPA',
    subtitulo: 'TECNOLOGIAS APLICADAS À ESTÉTICA',
    fonteNome: 'Playfair Display',
    fonteSubtitulo: 'Montserrat',
    corNome: '#F6F2E9',
    corSubtitulo: '#E0BBA2',
    corLinha: '#E0BBA2',
  },
};

export const marcas = {vick, liviaSerpa};
export type NomeMarca = keyof typeof marcas;
