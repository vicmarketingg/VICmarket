import type {Caption} from '@remotion/captions';

// Monta os blocos da legenda elegante: cada frase é dividida em blocos de
// até 2 linhas, cortando de preferência nas vírgulas e nunca depois de uma
// palavra de ligação ("de", "que", "uma"...).
// Palavras marcadas com *asteriscos* no arquivo de legendas viram destaque
// (itálico + rosé gold). Ex.: " *tecnologia*," ou " *investimento*."
// Uma barra no fim da palavra força o fim do bloco ali. Ex.: " sociais/"

export type Palavra = {texto: string; destaque: boolean; corte: boolean; inicioMs: number; fimMs: number};
export type Bloco = {inicioMs: number; fimMs: number; linhas: Palavra[][]};

export type Limites = {
  letrasPorLinha: number; // tamanho máximo de uma linha, em letras
  palavrasPorLinha: number; // no máximo 6, como pede a identidade
};

const lerPalavra = (c: Caption): Palavra => {
  let bruto = c.text.trim();
  const corte = bruto.endsWith('/');
  if (corte) bruto = bruto.slice(0, -1);
  const m = bruto.match(/^\*(.+?)\*(.*)$/);
  return {
    texto: m ? m[1] + m[2] : bruto,
    destaque: Boolean(m),
    corte,
    inicioMs: c.startMs,
    fimMs: c.endMs,
  };
};

const tamanho = (ps: Palavra[]) => ps.reduce((n, p) => n + p.texto.length, 0) + Math.max(0, ps.length - 1);
const fimDeFrase = (p: Palavra) => /[.?!…]["”]?$/.test(p.texto);
const temVirgula = (p: Palavra) => /[,;:]$/.test(p.texto);

// Palavras que pedem a próxima: nunca devem terminar uma linha ou um bloco
const LIGACAO = new Set(
  ('a o as os um uma uns umas de da do das dos em na no nas nos por pela pelo ' +
    'para pra com sem que e ou mas se qual quais sua seu suas seus minha meu ' +
    'não tão tanto muito mais é ser está estar a gente nosso nossa este esta esse essa ao à')
    .split(' '),
);
const ligacao = (p: Palavra) => LIGACAO.has(p.texto.toLowerCase().replace(/[^\p{L}]/gu, ''));

// Custo de terminar uma linha ou um bloco depois desta palavra (menor = melhor)
const custoCorte = (p: Palavra) => {
  if (fimDeFrase(p)) return -10;
  if (temVirgula(p)) return -6;
  if (ligacao(p)) return 40;
  return 0;
};

const cabe = (linha: Palavra[], l: Limites) =>
  tamanho(linha) <= l.letrasPorLinha && linha.length <= l.palavrasPorLinha;

// Melhor jeito de pôr estas palavras em 1 ou 2 linhas (ou null se não cabem)
const melhoresLinhas = (ps: Palavra[], l: Limites): {linhas: Palavra[][]; custo: number} | null => {
  if (cabe(ps, l)) return {linhas: [ps], custo: 0};
  let melhor: {linhas: Palavra[][]; custo: number} | null = null;
  for (let k = 1; k < ps.length; k++) {
    const a = ps.slice(0, k);
    const b = ps.slice(k);
    if (!cabe(a, l) || !cabe(b, l)) continue;
    const custo = custoCorte(ps[k - 1]) + Math.abs(tamanho(a) - tamanho(b)) / 3;
    if (!melhor || custo < melhor.custo) melhor = {linhas: [a, b], custo};
  }
  return melhor;
};

// Divide uma frase em blocos escolhendo a combinação de cortes de menor custo
const dividirFrase = (frase: Palavra[], l: Limites): Palavra[][][] => {
  const n = frase.length;
  const melhor: {custo: number; de: number; linhas: Palavra[][]}[] = Array(n + 1);
  melhor[0] = {custo: 0, de: -1, linhas: []};
  for (let fim = 1; fim <= n; fim++) {
    for (let ini = fim - 1; ini >= 0; ini--) {
      if (!melhor[ini]) continue;
      const ps = frase.slice(ini, fim);
      const ls = melhoresLinhas(ps, l);
      if (!ls) {
        if (tamanho(ps) > l.letrasPorLinha * 2) break;
        continue;
      }
      const custo =
        melhor[ini].custo +
        12 + // cada bloco a mais custa: prefere blocos cheios
        ls.custo +
        (fim < n ? custoCorte(frase[fim - 1]) : 0) +
        (ps.length < 3 ? 15 : 0); // evita blocos de 1 ou 2 palavras
      if (!melhor[fim] || custo < melhor[fim].custo) melhor[fim] = {custo, de: ini, linhas: ls.linhas};
    }
  }
  const blocos: Palavra[][][] = [];
  for (let fim = n; fim > 0; fim = melhor[fim].de) blocos.unshift(melhor[fim].linhas);
  return blocos;
};

export const montarBlocos = (legendas: Caption[], l: Limites): Bloco[] => {
  const palavras = legendas.map(lerPalavra);

  // 1. separa as frases (e os cortes marcados com "/")
  const frases: Palavra[][] = [[]];
  palavras.forEach((p, i) => {
    frases[frases.length - 1].push(p);
    if ((fimDeFrase(p) || p.corte) && i < palavras.length - 1) frases.push([]);
  });

  // 2. divide cada frase em blocos de até 2 linhas que caibam na tela
  const blocos: Palavra[][][] = frases.filter((f) => f.length).flatMap((f) => dividirFrase(f, l));

  // 3. tempo de cada bloco: da primeira palavra até o começo do próximo
  //    (no máximo 1 segundo depois da última palavra)
  return blocos.map((linhas, i) => {
    const inicioMs = linhas[0][0].inicioMs;
    const ultima = linhas.at(-1)!.at(-1)!;
    const proximo = blocos[i + 1]?.[0][0].inicioMs ?? Infinity;
    return {inicioMs, fimMs: Math.min(proximo, ultima.fimMs + 1000), linhas};
  });
};
