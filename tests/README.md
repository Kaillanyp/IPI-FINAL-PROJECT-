# Testes (`tests/`)

## Estrutura

```text
tests/
├── test_color.py    # transformação de cor
├── test_noise.py    # ruído gaussiano
├── test_metrics.py  # MSE e PSNR
├── test_patches.py  # patches e reconstrução
└── README.md
```

## Como rodar

Na raiz do projeto, com o ambiente virtual ativado:

```bash
python3 -m tests.test_color ./images/example1.jpg
python3 -m tests.test_noise
python3 -m tests.test_metrics
python3 -m tests.test_patches
python3 -m tests.test_patches ./images/example1.jpg  # inclui imagem real
```

## O que cada teste verifica

| Arquivo           | Módulos testados              | Verificações                                                                                               |
| ----------------- | ----------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `test_color.py`   | `color_transform`, `io_utils` | Matriz ortonormal, carregamento da imagem colorida e ida e volta da transformação.                         |
| `test_noise.py`   | `noise`, `color_transform`    | Reprodutibilidade, média e desvio-padrão do ruído, original preservada e crominância nula em pixels cinza. |
| `test_metrics.py` | `metrics`                     | Valores de MSE e PSNR, imagens idênticas e dimensões diferentes.                                           |
| `test_patches.py` | `patches`                     | Extração, reconstrução, cobertura, faixas de linhas e entradas inválidas.                                  |

Com uma imagem como argumento, `test_patches.py` também usa `io_utils`, `metrics` e `color_transform`.
