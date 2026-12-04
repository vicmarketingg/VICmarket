# PDFs com a identidade da Dra. Lívia Serpa

`recolorir.py` aplica a identidade visual da Lívia em PDFs de aula cujas páginas são imagens:

- fundo marrom-escuro → azul-marinho (mantém o degradê);
- dourado/cobre de títulos, linhas e ícones → rose gold;
- marca "LUNYA · Tecnologia que transforma" → "LÍVIA SERPA · Tecnologias aplicadas à estética", inclusive no texto pesquisável;
- ilustrações, fotos, texto branco e tamanho das letras ficam como estão.

```
pip install pymupdf pillow numpy
python3 pdf-livia/recolorir.py entrada.pdf saida.pdf
```

Os PDFs gerados ficam em `saida/` e não vão para o repositório (material do curso).
