# Código-fonte (`src/`)

Módulos da remoção de ruído por DCT.

## Estrutura

```text
src/
├── io_utils.py         # leitura e gravação de imagens
├── noise.py            # ruído gaussiano
├── color_transform.py  # transformação de cor
├── patches.py          # patches e reconstrução
├── dct_filter.py       # DCT 2D, limiarização rígida e IDCT 2D
├── metrics.py          # MSE e PSNR
├── main.py             # pipeline completo e interface de linha de comando (CLI)
└── README.md
```

## Convenções

- Arrays NumPy em `float64`, com intensidades na escala de 0 a 255.
- Tons de cinza: `(H, W)`. Colorida: `(H, W, 3)`, na ordem RGB.

## Módulos

### `io_utils.py`

| Função                  | O que faz                                            |
| ----------------------- | ---------------------------------------------------- |
| `load_image(path)`      | Carrega a imagem em cinza ou RGB, sem transparência. |
| `save_image(path, img)` | Limita a [0, 255], arredonda e salva em 8 bits.      |

### `noise.py`

| Função                                      | O que faz                                                                                      |
| ------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `add_gaussian_noise(img, sigma, seed=None)` | Soma ruído de média zero e desvio-padrão `sigma`, sem recortar. A mesma `seed` repete o ruído. |

### `color_transform.py`

| Função                            | O que faz                                       |
| --------------------------------- | ----------------------------------------------- |
| `color_matrix()`                  | Matriz ortonormal 3×3 (DCT de 3 pontos).        |
| `rgb_to_decorrelated(img)`        | Converte RGB em três canais descorrelacionados. |
| `decorrelated_to_rgb(img_decorr)` | Faz a transformação inversa.                    |

### `patches.py`

Trabalha com um canal 2D por vez, com patches 8×8 ou 16×16 e passo de 1 pixel.

| Função                                                            | O que faz                                                  |
| ----------------------------------------------------------------- | ---------------------------------------------------------- |
| `image_to_patches(channel, patch_size=16, rows=None)`             | Extrai os patches no formato `(N, P, P)`, linha por linha. |
| `patches_to_image(patches, img_shape, rows=None, normalize=True)` | Soma os patches nas posições originais e calcula a média.  |
| `coverage_map(img_shape, patch_size=16)`                          | Conta quantos patches cobrem cada pixel.                   |

`rows=(r0, r1)` processa só uma faixa de linhas, para usar menos memória. Nesse caso, use `normalize=False`, some todas as faixas e divida por `coverage_map`.

### `dct_filter.py`

| Função                               | O que faz                                                                                          |
| ------------------------------------ | -------------------------------------------------------------------------------------------------- |
| `dct_matrix(n)`                      | Constrói a matriz DCT-II ortonormal 1D de tamanho `n×n` (usada para validação matemática).         |
| `filter_patches_dct(patches, sigma)` | Aplica DCT 2D (`type=2, norm="ortho"`), limiarização rígida ($T = 3\sigma$) e IDCT 2D nos patches. |

### `metrics.py`

| Função                      | O que faz                                                      |
| --------------------------- | -------------------------------------------------------------- |
| `mse(original, processed)`  | Erro quadrático médio.                                         |
| `psnr(original, processed)` | PSNR em dB, com pico 255. Infinito se as imagens forem iguais. |

### `main.py`

Integra todo o fluxo de remoção de ruído (descorrelação de cor, extração por faixas, filtragem DCT, agregação e reconstrução) e oferece a interface via terminal (CLI).

| Função                                                                      | O que faz                                                                                               |
| --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `denoise_image(img, sigma, patch_size=16, block_rows=32, decorrelate=True)` | Executa o pipeline completo de remoção de ruído por faixas e retorna a imagem restaurada em `[0, 255]`. |
| `main(argv=None)`                                                           | Lê os argumentos da linha de comando, executa a filtragem, salva a imagem e exibe MSE, PSNR e tempo.    |

```bash
# na raiz do projeto (use python no Windows ou python3 no Linux)
python src/main.py images/example1.jpg --add-noise --sigma 25 --output images/example1_denoised.png
```
