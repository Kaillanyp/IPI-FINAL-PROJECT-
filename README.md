<div align="center">
  <img src="https://github.com/user-attachments/assets/dfad9149-cb02-4821-8b15-1ed1b413db16" alt="Universidade de Brasília" width="150">
  <h1>Projeto Final de Introdução ao Processamento de Imagens</h1>
  <p><strong>Remoção de Ruído Gaussiano em Imagens por Limiarização na Transformada Discreta do Cosseno</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Instituição-UnB-003366?style=for-the-badge" alt="UnB" />
    <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12" />
    <a href="./docs/Project_Final_IPI.pdf"><img src="https://img.shields.io/badge/Relatório-PDF-B31B1B?style=for-the-badge&logo=adobeacrobatreader&logoColor=white" alt="Relatório PDF" /></a>
    <a href="https://youtu.be/2Hd1HfpHg5o"><img src="https://img.shields.io/badge/Apresentação-YouTube-FF0000?style=for-the-badge&logo=youtube&logoColor=white" alt="Vídeo da Apresentação" /></a>
  </p>
</div>

---

## Sobre o Projeto

Implementação de um algoritmo de remoção de ruído em imagens utilizando a **Transformada Discreta do Cosseno (DCT)**, desenvolvido para a disciplina **CIC0162 — Introdução ao Processamento de Imagens (IPI)** na **Universidade de Brasília (UnB)**.

## Integrantes

- > **Name**: Gabriel Bismarck Gonçalves Fagundes  
  > **Matrícula**: 170103323
- > **Name**: Kaillany Pereira Santos  
  > **Matrícula**: 211055488
- > **Name**: Suyanne Sara Miranda Silva  
  > **Matrícula**: 222006445

## Documentação e Referências

- **Relatório Final do Projeto:** [Project_Final_IPI.pdf](./docs/Project_Final_IPI.pdf)
- **Vídeo de Apresentação:** [Assistir no YouTube](https://youtu.be/2Hd1HfpHg5o)
  - ↳ Ou [assistir também pelo Google Drive](https://drive.google.com/drive/folders/1TJwIvQN9173xM7gMW3FpV5-eSE5Ls1LJ?usp=drive_link)
- **Artigo de Referência:** Yu, G.; Sapiro, G. (2011). _DCT Image Denoising: a Simple and Effective Image Denoising Algorithm._ — [Artigo completo (PDF)](./docs/DCTImageDenoising.pdf) | [DOI](https://doi.org/10.5201/ipol.2011.ys-dct)

---

## Demonstração Visual

Exemplo de aplicação do filtro DCT sobre uma imagem degradada por ruído gaussiano:

|             Original             |                Com Ruído                |            Filtrada (Denoised)            |
| :------------------------------: | :-------------------------------------: | :---------------------------------------: |
| ![Original](images/example1.jpg) | ![Com Ruído](images/example1_noisy.png) | ![Denoised](images/example1_denoised.png) |

---

## Estrutura do Repositório

```text
IPI-FINAL-PROJECT/
├── docs/               # Relatório final (Project_Final_IPI.pdf) e artigo de referência
├── images/             # Imagens de exemplo e conjunto de teste
├── resultados/         # Métricas em JSON e gráficos gerados (resultados/figs/)
├── src/                # Código-fonte principal do filtro DCT, patches e métricas
├── tests/              # Testes unitários dos módulos
├── experiments.py      # Script para execução dos 330 testes experimentais
├── Makefile            # Atalhos de execução e testes
└── requirements.txt    # Dependências do projeto
```

---

## Rodar o projeto:

> **Nota para Windows:** No PowerShell/CMD com o ambiente virtual ativado, utilize `python` no lugar de `python3` (evitando que o Windows redirecione para a Microsoft Store).

### Linux / macOS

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
python3 -m tests.test_metrics # testes de métricas
```

### Windows (PowerShell)

```powershell
# criar e ativar o ambiente virtual:
python -m venv .venv
.venv\Scripts\Activate.ps1

# com o ambiente virtual ativado, instalar as dependências:
pip install --upgrade pip
pip install -r requirements.txt

# Executar o programa:
python src/main.py images/example1.jpg

# Rodar os testes
python -m tests.test_color ./images/example1.jpg
python -m tests.test_noise
python -m tests.test_metrics
```

---

## Patches e reconstrução

O módulo `src/patches.py` extrai os patches 8×8 ou 16×16 (passo de 1 pixel), calcula o mapa de cobertura e reconstrói a imagem pela média das sobreposições, inclusive em faixas de linhas.

Com o ambiente virtual ativado, execute na raiz do projeto (use `python` no Windows ou `python3` no Linux):

```bash
# testes do módulo (extração, reconstrução, cobertura, faixas e validações)
python -m tests.test_patches

# os mesmos testes, mais a reconstrução de uma imagem real
python -m tests.test_patches ./images/example1.jpg
```

---

## Executar os experimentos (`experiments.py`)

Rode `python experiments.py` (ou `python3 experiments.py` no Linux) para executar os 330 testes e salvar os gráficos em `resultados/figs/` (`fig_conjunto_teste.png`, `fig_resultado_visual.png` e `fig_psnr_sigma.png`).

---

<div align="center">
  <sub><strong>UnB — Universidade de Brasília</strong> | Introdução ao Processamento de Imagens (IPI) — 2026.2</sub>
</div>
