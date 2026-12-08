# Pessoa 1: transformação RGB

import numpy as np


def color_matrix():
    """Cria a matriz ortonormal M de correlação de cores
    cujas linhas correspondem às três componentes da DCT de 3
    pontos."""

    M = np.array([
        [1 / np.sqrt(3),  1 / np.sqrt(3),  1 / np.sqrt(3)],
        [1 / np.sqrt(2),  0,              -1 / np.sqrt(2)],
        [1 / np.sqrt(6), -2 / np.sqrt(6),  1 / np.sqrt(6)]
    ], dtype=np.float64)

    return M

def rgb_to_decorrelated(img: np.ndarray) -> np.ndarray:
    """Converte uma imagem RGB para três canais decorrelacionados."""

    if img.ndim != 3 or img.shape[2] != 3:
        raise ValueError("A imagem deve estar no formato RGB (H, W, 3).")

    img = img.astype(np.float64, copy=False)
    M = color_matrix()

    return img @ M.T

def decorrelated_to_rgb(img_decorr: np.ndarray) -> np.ndarray:
    """Converte uma imagem decorrelacionada de volta para RGB."""

    if img_decorr.ndim != 3 or img_decorr.shape[2] != 3:
        raise ValueError("A imagem deve possuir três canais.")

    img_decorr = img_decorr.astype(np.float64, copy=False)
    M = color_matrix()

    return img_decorr @ M