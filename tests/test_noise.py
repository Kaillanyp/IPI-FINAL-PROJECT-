import numpy as np

from src.noise import add_gaussian_noise


def test_gaussian_noise():
    """Verifica as propriedades do ruído gaussiano."""

    img = np.full((500, 500), 128.0, dtype=np.float64)

    # Testa reprodutibilidade
    noisy1 = add_gaussian_noise(img, sigma=25, seed=42)
    noisy2 = add_gaussian_noise(img, sigma=25, seed=42)

    assert np.array_equal(noisy1, noisy2)

    # Testa se a imagem original não foi modificada
    assert np.all(img == 128.0)

    # Recupera o ruído gerado
    noise = noisy1 - img

    # Verifica média e desvio-padrão aproximados
    assert abs(noise.mean()) < 0.5
    assert abs(noise.std() - 25) < 0.5

    # Verifica se os valores não foram recortados
    assert noise.min() < 0
    assert noise.max() > 0

    print("Ruído gaussiano: OK")
    print("Reprodutibilidade: OK")
    print("Média próxima de zero: OK")
    print("Desvio-padrão próximo de sigma: OK")
    print("Imagem original preservada: OK")


if __name__ == "__main__":
    test_gaussian_noise()