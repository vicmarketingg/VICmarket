# Apostila de Radiofrequência Microagulhada — identidade Lívia Serpa

Refaz a diagramação da apostila (PDF exportado sem identidade) com as cores e fontes da Lívia, sem alterar o conteúdo.

```
pip install pymupdf
python3 apostila-rfmn/extrair.py original.pdf conteudo.json        # texto, listas, tabelas e links
python3 apostila-rfmn/montar.py conteudo.json saida [foto.jpg]     # capa.html e miolo.html
NODE_PATH=<pasta com playwright> node apostila-rfmn/imprimir.js saida
```

Depois junte `capa.pdf` e `miolo.pdf` (pymupdf `insert_pdf`). A foto opcional vai no lado direito da capa.
Os PDFs gerados ficam fora do repositório (`saida/`).

## Versão em slides (16:9)

```
python3 apostila-rfmn/slides.py conteudo.json slides.html [--foto foto.jpg] [--desc "linha de descrição da capa"]
NODE_PATH=<pasta com playwright> node apostila-rfmn/imprimir_slides.js slides.html saida.pdf
```

Cada seção vira um ou mais slides (tabelas e listas longas continuam no slide seguinte, sem perder linhas);
cada módulo abre com um slide de capítulo. A foto opcional entra no lado direito da capa.

O título da capa e do rodapé vem do título do PDF original (antes do " — "). Funciona para qualquer apostila no mesmo formato (RFMN, Linear Z/HIFU…); módulos com letra (2B, 4B) são aceitos.
