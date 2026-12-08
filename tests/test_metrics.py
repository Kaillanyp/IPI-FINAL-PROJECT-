import numpy as np

from src.metrics import mse, psnr


def test_mse():
    """Verifica o cálculo do erro quadrático médio."""

    original = np.array([[100, 150], [200, 250]], dtype=np.float64)
    processed = np.array([[110, 140], [200, 230]], dtype=np.float64)

    # Erros ao quadrado: 100, 100, 0 e 400.
    assert mse(original, processed) == 150.0

    print("Cálculo do MSE: OK")


def test_psnr():
    """Verifica o cálculo do PSNR."""

    original = np.array([[100, 150], [200, 250]], dtype=np.float64)
    processed = np.array([[110, 140], [200, 230]], dtype=np.float64)

    expected = 10 * np.log10((255 ** 2) / 150)

    assert np.isclose(psnr(original, processed), expected)

    print("Cálculo do PSNR: OK")


def test_identical_images():
    """Verifica o resultado para imagens idênticas."""

    image = np.array([[100, 150], [200, 250]], dtype=np.float64)

    assert mse(image, image) == 0.0
    assert psnr(image, image) == float("inf")

    print("Imagens idênticas: OK")


def test_different_shapes():
    """Verifica se imagens com dimensões diferentes geram erro."""

    image1 = np.zeros((2, 2))
    image2 = np.zeros((3, 3))

    try:
        mse(image1, image2)
        assert False, "Era esperado um ValueError."
    except ValueError:
        pass

    print("Validação das dimensões: OK")


def run_tests():
    """Executa todos os testes das métricas."""

    test_mse()
    test_psnr()
    test_identical_images()
    test_different_shapes()

    print("\nTodos os testes passaram!")


if __name__ == "__main__":
    run_tests()