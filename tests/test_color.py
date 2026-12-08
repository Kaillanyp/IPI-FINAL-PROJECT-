import numpy as np

from src.io_utils import load_image
from src.color_transform import (
    color_matrix,
    rgb_to_decorrelated,
    decorrelated_to_rgb
)


def test_color_matrix():
    """Verifica as dimensões, o tipo e a ortonormalidade da matriz M."""
    M = color_matrix()

    assert M.shape == (3, 3)
    assert M.dtype == np.float64
    assert np.allclose(M @ M.T, np.eye(3))

    print("Matriz ortonormal: OK")


def test_rgb_to_decorrelated(image):
    """Testa as transformações direta e inversa dos canais de cor.

    Args:
        image: Imagem RGB original no formato (H, W, 3).
    """
    decorrelated = rgb_to_decorrelated(image)

    # Verifica se a transformação preserva as dimensões e o tipo.
    assert decorrelated.shape == image.shape
    assert decorrelated.dtype == np.float64

    reconstructed = decorrelated_to_rgb(decorrelated)

    assert reconstructed.shape == image.shape
    assert reconstructed.dtype == np.float64

    # Verifica se a imagem reconstruída é equivalente à original.
    assert np.allclose(reconstructed, image, atol=1e-10)

    print("Transformação RGB -> decorrelacionada: OK")
    print("Transformação decorrelacionada -> RGB: OK")
    print("Teste de ida e volta: OK")


def test_load_image(path):
    """Verifica o carregamento e a padronização da imagem.

    Args:
        path: Caminho do arquivo de imagem.

    Returns:
        Imagem carregada como array NumPy do tipo float64.
    """
    image = load_image(path)

    assert image.dtype == np.float64
    assert image.ndim == 3
    assert image.shape[2] == 3
    assert image.min() >= 0
    assert image.max() <= 255

    print("Carregamento da imagem: OK")

    return image


def run_tests(path):
    """Executa todos os testes do módulo de cores.

    Args:
        path: Caminho da imagem utilizada nos testes.
    """

    test_color_matrix()

    image = test_load_image(path)

    test_rgb_to_decorrelated(image)

    print("\nTodos os testes passaram!")


if __name__ == "__main__":
    import sys

    # Verifica se o caminho da imagem foi informado.
    if len(sys.argv) != 2:
        print("Uso: python3 -m tests.test_color <caminho_da_imagem>")
    else:
        run_tests(sys.argv[1])