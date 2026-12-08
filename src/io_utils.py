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

from PIL import Image
import numpy as np


def save_image(path: str, img: np.ndarray) -> None:
    """Salva uma imagem após limitar e converter seus valores para uint8.

    Args:
        path: Caminho onde a imagem será salva.
        img: Imagem representada como array NumPy, em tons de cinza
            (H, W) ou RGB (H, W, 3).
    """

    # Limita os valores ao intervalo válido de intensidade.
    img = np.clip(img, 0, 255)

    # Arredonda os valores para o inteiro mais próximo.
    img = np.floor(img + 0.5)

    # Converte para o formato de 8 bits por canal.
    img = img.astype(np.uint8)

    # Cria e salva a imagem.
    Image.fromarray(img).save(path)
