# Código-fonte (`src/`)

Módulos da remoção de ruído por DCT.

## Estrutura

```text
src/
├── io_utils.py         # leitura e gravação de imagens
├── noise.py            # ruído gaussiano
├── color_transform.py  # transformação de cor
├── patches.py          # patches e reconstrução
├── metrics.py          # MSE e PSNR
├── main.py             # demonstração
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

### `metrics.py`

| Função                      | O que faz                                                      |
| --------------------------- | -------------------------------------------------------------- |
| `mse(original, processed)`  | Erro quadrático médio.                                         |
| `psnr(original, processed)` | PSNR em dB, com pico 255. Infinito se as imagens forem iguais. |

### `main.py`

Aplica a transformação de cor e a inversa em uma imagem RGB, salva o resultado em `images/` e mostra MSE e PSNR. Ainda não aplica o filtro DCT.

```bash
# na raiz do projeto
python3 src/main.py images/example1.jpg
```
