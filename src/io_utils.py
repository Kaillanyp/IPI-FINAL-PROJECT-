# Pessoa 1: leitura, gravação e ruído

import numpy as np
from PIL import Image


def load_image(path: str) -> np.ndarray:
    """Carrega uma imagem e padroniza sua representação.

    Representação: np.float64.
    Intensidades: de 0 a 255.
    Formato: RGB (colorida) ou L (tons de cinza).
    Transparência: descartada.
    """
    image = Image.open(path)

    # Converte para RGB ou L, descartando transparência
    if image.mode == "L":
        image = image.convert("L")
    else:
        image = image.convert("RGB")

    # Converte para np.float64
    image_array = np.asarray(image, dtype=np.float64)

	# Garante intensidades entre 0 e 255
    image_array = np.clip(image_array, 0, 255)

    # Confere o formato retornado
    expected_shape = (
        image_array.ndim == 2
        or (image_array.ndim == 3 and image_array.shape[2] == 3)
    )
    assert expected_shape, "Formato de imagem inválido."
    assert image_array.dtype == np.float64

    return image_array