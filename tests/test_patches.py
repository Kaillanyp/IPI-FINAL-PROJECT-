"""Testes do módulo de extração e reconstrução de patches."""

import sys
import numpy as np

from src.patches import image_to_patches, patches_to_image, coverage_map


def random_image(height, width, seed=0):
    return np.random.default_rng(seed).uniform(0, 255, (height, width))


def slow_coverage(shape, p):
    # versão lenta na mão só pra conferir se coverage_map bate
    height, width = shape
    result = np.zeros(shape)
    for r in range(height - p + 1):
        for c in range(width - p + 1):
            result[r:r + p, c:c + p] += 1
    return result


def slow_rebuild(patches, shape, p):
    # mesma coisa: soma patch a patch pra comparar com a versão rápida
    height, width = shape
    total = np.zeros(shape)
    count = np.zeros(shape)
    k = 0
    for r in range(height - p + 1):
        for c in range(width - p + 1):
            total[r:r + p, c:c + p] += patches[k]
            count[r:r + p, c:c + p] += 1
            k += 1
    return total / count


def rebuild_by_strips(image, p, block_rows):
    # simula como a Pessoa 3 vai juntar as faixas no main.py
    height, width = image.shape
    total = np.zeros_like(image, dtype=np.float64)
    patch_rows = height - p + 1

    for start in range(0, patch_rows, block_rows):
        end = min(start + block_rows, patch_rows)
        patches = image_to_patches(image, p, rows=(start, end))
        total += patches_to_image(
            patches, image.shape, rows=(start, end), normalize=False
        )

    return total / coverage_map(image.shape, p)


def test_extraction():
    for p in (8, 16):
        image = np.arange(23 * 31, dtype=np.float64).reshape(23, 31)
        patches = image_to_patches(image, p)
        cols = image.shape[1] - p + 1

        assert patches.shape == ((23 - p + 1) * cols, p, p)
        # confere se os índices seguem a ordem linha por linha
        for k in (0, 1, cols - 1, cols, len(patches) - 1):
            r, c = divmod(k, cols)
            assert np.array_equal(patches[k], image[r:r + p, c:c + p])


def test_reconstruction():
    for p in (8, 16):
        # testa desde o tamanho mínimo (PxP) até imagem retangular
        for height, width in ((p, p), (p, p + 9), (p + 9, p), (30, 35)):
            image = random_image(height, width, height + width)
            result = patches_to_image(image_to_patches(image, p), image.shape)
            assert np.allclose(result, image, atol=1e-10)


def test_coverage():
    # checa cantos (=1), soma N*P² e igualdade com a contagem lenta
    for p, shape in ((8, (30, 41)), (16, (40, 45)), (16, (16, 16))):
        result = coverage_map(shape, p)
        count = (shape[0] - p + 1) * (shape[1] - p + 1)
        assert np.array_equal(result, slow_coverage(shape, p))
        assert result.sum() == count * p * p
        assert result[0, 0] == result[0, -1] == 1
        assert result[-1, 0] == result[-1, -1] == 1


def test_modified_patches():
    # garante que a média funciona mesmo depois de alterar os patches
    p, shape = 8, (19, 23)
    rng = np.random.default_rng(3)
    patches = rng.normal(size=((shape[0] - p + 1) * (shape[1] - p + 1), p, p))
    result = patches_to_image(patches, shape)
    assert np.allclose(result, slow_rebuild(patches, shape, p), atol=1e-12)


def test_strips():
    # compara reconstrução por faixas (1, 7 e 32 linhas) com a imagem inteira
    for p in (8, 16):
        image = random_image(45, 38, 5)
        expected = patches_to_image(image_to_patches(image, p), image.shape)
        for block_rows in (1, 7, 32):
            result = rebuild_by_strips(image, p, block_rows)
            assert np.allclose(result, expected, atol=1e-10)
            assert np.allclose(result, image, atol=1e-10)


def test_partial_rows():
    image = random_image(40, 29, 8)
    p, start, end = 8, 3, 9
    patches = image_to_patches(image, p, rows=(start, end))
    result = patches_to_image(patches, image.shape, rows=(start, end))

    # onde a faixa não passa tem que ficar zerado
    assert np.allclose(result[start:end + p - 1], image[start:end + p - 1])
    assert np.all(result[:start] == 0)
    assert np.all(result[end + p - 1:] == 0)


def test_input_and_validation():
    # testa conversão uint8 -> float64 e vários casos que devem dar ValueError
    image = np.random.default_rng(1).integers(0, 256, (30, 30), dtype=np.uint8)
    assert image_to_patches(image, 8).dtype == np.float64

    invalid_calls = [
        lambda: image_to_patches(image, 10),
        lambda: image_to_patches(np.zeros((10, 30)), 16),
        lambda: image_to_patches(np.zeros((30, 30, 3)), 8),
        lambda: image_to_patches(image, 8, rows=(5, 5)),
        lambda: image_to_patches(image, 8, rows=(-1, 3)),
        lambda: image_to_patches(image, 8, rows=(0, 24)),
        lambda: image_to_patches(image, 8.0),
        lambda: coverage_map((40.5, 40), 8),
        lambda: coverage_map((10, 10), 16),
        lambda: patches_to_image(np.zeros((5, 8, 8)), (30, 30)),
    ]

    for call in invalid_calls:
        try:
            call()
        except ValueError:
            continue
        raise AssertionError("Uma entrada inválida não gerou ValueError.")


def run_real_image_test(path):
    # imports aqui dentro pro teste unitário não depender dos arquivos da Pessoa 1
    from src.io_utils import load_image
    from src.metrics import mse, psnr
    from src.color_transform import rgb_to_decorrelated, decorrelated_to_rgb

    image = load_image(path)
    channels = [image] if image.ndim == 2 else [image[:, :, i] for i in range(3)]
    rebuilt = [rebuild_by_strips(ch, 16, 32) for ch in channels]
    result = rebuilt[0] if image.ndim == 2 else np.stack(rebuilt, axis=2)

    print(f"MSE: {mse(image, result):.3e} | PSNR: {psnr(image, result)} dB")
    assert np.allclose(image, result, atol=1e-10)

    if image.ndim == 3:
        transformed = rgb_to_decorrelated(image)
        channels = [transformed[:, :, i] for i in range(3)]
        rebuilt = [rebuild_by_strips(ch, 16, 32) for ch in channels]
        result = decorrelated_to_rgb(np.stack(rebuilt, axis=2))
        assert np.allclose(image, result, atol=1e-10)
        print(f"MSE após transformação de cor: {mse(image, result):.3e}")

    print("Teste com imagem real: OK")


def run_all_tests():
    tests = (
        (test_extraction, "Extração de patches"),
        (test_reconstruction, "Reconstrução sem filtro"),
        (test_coverage, "Mapa de cobertura"),
        (test_modified_patches, "Média com patches alterados"),
        (test_strips, "Processamento por faixas"),
        (test_partial_rows, "Normalização de faixa parcial"),
        (test_input_and_validation, "Tipos de entrada e validações"),
    )
    for test, label in tests:
        test()
        print(f"{label}: OK")


if __name__ == "__main__":
    run_all_tests()
    if len(sys.argv) == 2:
        run_real_image_test(sys.argv[1])
    print("\nTodos os testes passaram!")
 