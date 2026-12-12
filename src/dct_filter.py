# DCT 2D, limiarização rígida e IDCT 2D

import numpy as np
from scipy.fft import dctn, idctn


def dct_matrix(n: int) -> np.ndarray:
    """Constrói a matriz DCT-II ortonormal 1D."""

    if (
        isinstance(n, (bool, np.bool_))
        or not isinstance(n, (int, np.integer))
        or n <= 0
    ):
        raise ValueError("n deve ser um inteiro positivo.")

    k = np.arange(n, dtype=np.float64)[:, None]
    i = np.arange(n, dtype=np.float64)[None, :]

    alpha = np.full(
        (n, 1),
        np.sqrt(2.0 / n),
        dtype=np.float64
    )

    alpha[0, 0] = np.sqrt(1.0 / n)

    return alpha * np.cos(
        np.pi * k * (2.0 * i + 1.0) / (2.0 * n)
    )


def filter_patches_dct(
    patches: np.ndarray,
    sigma: float
) -> np.ndarray:
    """Aplica DCT 2D, limiarização rígida e IDCT 2D."""

    # Validação do desvio-padrão.
    if (
        isinstance(sigma, (bool, np.bool_))
        or not np.isfinite(sigma)
        or sigma < 0
    ):
        raise ValueError(
            "sigma deve ser finito e não negativo."
        )

    # Conversão para float64.
    patches_arr = np.asarray(
        patches,
        dtype=np.float64
    )

    # Validação das dimensões.
    if (
        patches_arr.ndim != 3
        or patches_arr.shape[1] != patches_arr.shape[2]
    ):
        raise ValueError(
            "patches deve ter formato (N, P, P)."
        )

    if patches_arr.shape[1] not in (8, 16):
        raise ValueError(
            "O tamanho do patch P deve ser 8 ou 16."
        )

    # 1. DCT 2D ortonormal.
    coeffs = dctn(
        patches_arr,
        type=2,
        axes=(-2, -1),
        norm="ortho"
    )

    # 2. Limiarização rígida: T = 3 * sigma.
    threshold = 3.0 * float(sigma)

    if threshold > 0.0:
        coeffs[np.abs(coeffs) < threshold] = 0.0

    # 3. DCT 2D inversa.
    filtered = idctn(
        coeffs,
        type=2,
        axes=(-2, -1),
        norm="ortho"
    )

    return np.asarray(filtered, dtype=np.float64)