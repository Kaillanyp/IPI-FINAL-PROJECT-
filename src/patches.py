# Pessoa 2: extração e agregação de patches

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def _valid_patch_size(patch_size):
    # evita que passe bool ou float (tipo 8.0)
    if isinstance(patch_size, (bool, np.bool_)) or not isinstance(patch_size, (int, np.integer)):
        raise ValueError("patch_size deve ser 8 ou 16.")
    if patch_size not in (8, 16):
        raise ValueError("patch_size deve ser 8 ou 16.")
    return int(patch_size)


def _valid_shape(shape, patch_size):
    # garante tupla (H, W) inteira e maior ou igual ao tamanho do patch
    if len(shape) != 2:
        raise ValueError("img_shape deve conter altura e largura.")
    if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer)) for v in shape):
        raise ValueError("altura e largura devem ser inteiros.")

    height, width = map(int, shape)
    if height < patch_size or width < patch_size:
        raise ValueError("A imagem não pode ser menor que o patch.")
    return height, width


def _valid_rows(rows, total_rows):
    # se não passar faixa, pega todas as linhas possíveis; senão valida [r0, r1)
    if rows is None:
        return 0, total_rows
    if not isinstance(rows, (tuple, list)) or len(rows) != 2:
        raise ValueError("rows deve ser uma tupla (r0, r1).")
    if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer)) for v in rows):
        raise ValueError("Os limites de rows devem ser inteiros.")

    start, end = map(int, rows)
    if start < 0 or start >= end or end > total_rows:
        raise ValueError("Faixa de linhas inválida.")
    return start, end


def _coverage_1d(size, patch_size, first, last):
    # conta direto quantos patches cobrem cada posição sem precisar montar matriz
    positions = np.arange(size)
    return np.maximum(
        np.minimum(positions, last)
        - np.maximum(first, positions - patch_size + 1) + 1,
        0,
    )


def coverage_map(img_shape, patch_size=16):
    """Retorna quantos patches cobrem cada pixel da imagem."""
    p = _valid_patch_size(patch_size)
    height, width = _valid_shape(img_shape, p)

    # como é uma grade retangular, cruzar linha x coluna já dá o mapa 2D
    rows = _coverage_1d(height, p, 0, height - p)
    cols = _coverage_1d(width, p, 0, width - p)
    return np.outer(rows, cols).astype(np.float64)


def image_to_patches(channel, patch_size=16, rows=None):
    """Extrai patches PxP, da esquerda para a direita e de cima para baixo.

    rows limita as linhas iniciais dos patches ao intervalo [r0, r1).
    O resultado tem formato (quantidade, P, P).
    """
    channel = np.asarray(channel, dtype=np.float64)
    if channel.ndim != 2:
        raise ValueError("O canal de entrada deve ser uma matriz 2D.")

    p = _valid_patch_size(patch_size)
    height, width = _valid_shape(channel.shape, p)
    start, end = _valid_rows(rows, height - p + 1)

    # sliding_window_view não copia a imagem; o .copy() no fim deixa o array independente
    windows = sliding_window_view(channel, (p, p))
    return windows[start:end].reshape(-1, p, p).copy()


def patches_to_image(patches, img_shape, rows=None, normalize=True):
    """Soma os patches nas posições originais e, opcionalmente, calcula a média."""
    patches = np.asarray(patches, dtype=np.float64)
    if patches.ndim != 3 or patches.shape[1] != patches.shape[2]:
        raise ValueError("patches deve ter formato (N, P, P).")

    p = _valid_patch_size(patches.shape[1])
    height, width = _valid_shape(img_shape, p)
    patch_cols = width - p + 1
    start, end = _valid_rows(rows, height - p + 1)

    expected = (end - start) * patch_cols
    if len(patches) != expected:
        raise ValueError(f"Esperava {expected} patches, recebi {len(patches)}.")

    grid = patches.reshape(end - start, patch_cols, p, p)
    total = np.zeros((height, width), dtype=np.float64)

    # Cada operação soma uma posição interna de todos os patches da faixa.
    for dy in range(p):
        for dx in range(p):
            total[start + dy:end + dy, dx:dx + patch_cols] += grid[:, :, dy, dx]

    # no processamento por faixas, devolve só a soma pra dividir pela cobertura no final
    if not normalize:
        return total

    if rows is None:
        coverage = coverage_map((height, width), p)
    else:
        row_count = _coverage_1d(height, p, start, end - 1)
        col_count = _coverage_1d(width, p, 0, width - p)
        coverage = np.outer(row_count, col_count)

    return np.divide(total, coverage, out=np.zeros_like(total), where=coverage > 0)