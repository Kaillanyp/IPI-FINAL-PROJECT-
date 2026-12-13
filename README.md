# Projeto Final de Introdução ao Processamento de Imagens

Implementação de um algoritmo de remoção de ruído em imagens utilizando a Transformada Discreta do Cosseno (DCT).

## Integrantes

- > **Name**: Gabriel Bismarck Gonçalves Fagundes  
  > **Matrícula**: 170103323
- > **Name**: Kaillany Pereira Santos  
  > **Matrícula**: 211055488
- > **Name**: Suyanne Sara Miranda Silva  
  > **Matrícula**: 222006445

## Artigo de Referência

Yu, G.; Sapiro, G. (2011). _DCT Image Denoising: a Simple and Effective Image Denoising Algorithm._

[Artigo completo (PDF)](./docs/DCTImageDenoising.pdf) | [DOI](https://doi.org/10.5201/ipol.2011.ys-dct)

## Rodar o projeto:

```bash
# criar o ambiente virtual no Linux:
python3.12 -m venv .venv
source .venv/bin/activate

# com o ambiente virtual ativado, instalar as dependências:
pip install --upgrade pip
pip install -r requirements.txt


# Executar o programa:
python3 src/main.py images/example1.jpg


# Rodar os testes
python3 -m tests.test_color ./images/example1.jpg
python3 -m tests.test_noise # testes de ruído
python3 -m tests.test_metrics # testes de ruído
```

## Patches e reconstrução

O módulo `src/patches.py` extrai os patches 8×8 ou 16×16 (passo de 1 pixel), calcula o mapa de cobertura e reconstrói a imagem pela média das sobreposições, inclusive em faixas de linhas.

Com o ambiente virtual ativado, execute na raiz do projeto:

```bash
# testes do módulo (extração, reconstrução, cobertura, faixas e validações)
python3 -m tests.test_patches

# os mesmos testes, mais a reconstrução de uma imagem real
python3 -m tests.test_patches ./images/example1.jpg
```

## Executar os experimentos (`experiments.py`)

Rode `python3 experiments.py` para executar os 330 testes e salvar os gráficos em `resultados/figs/` (`fig_conjunto_teste.png`, `fig_resultado_visual.png` e `fig_psnr_sigma.png`).
