# Pessoa 1: MSE e PSNR

import numpy as np


def mse(original: np.ndarray, processed: np.ndarray) -> float:
    """Calcula o erro quadrático médio entre duas imagens.

    Args:
        original: Imagem de referência.
        processed: Imagem processada.

    Returns:
        Erro quadrático médio entre as imagens.

    Raises:
        ValueError: Se as imagens possuírem dimensões diferentes.
    """

    if original.shape != processed.shape:
        raise ValueError("As imagens devem possuir as mesmas dimensões.")

    # Converte para float64 para evitar problemas com operações em uint8.
    original = original.astype(np.float64)
    processed = processed.astype(np.float64)

    return float(np.mean((original - processed) ** 2))


def psnr(original: np.ndarray, processed: np.ndarray) -> float:
    """Calcula a relação sinal-ruído de pico (PSNR) entre duas imagens.

    Args:
        original: Imagem de referência.
        processed: Imagem processada.

    Returns:
        PSNR em decibéis (dB). Retorna infinito se as imagens forem iguais.

    Raises:
        ValueError: Se as imagens possuírem dimensões diferentes.
    """

    error = mse(original, processed)

    # Imagens idênticas possuem PSNR infinito.
    if error == 0:
        return float("inf")

    return float(10 * np.log10((255 ** 2) / error))