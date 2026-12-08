import numpy as np

def add_gaussian_noise(
    img: np.ndarray,
    sigma: float,
    seed: int | None = None
) -> np.ndarray:
    """Adiciona ruído gaussiano à imagem.

    Gera ruído com distribuição normal, média zero e desvio-padrão
    sigma, adicionando-o aos pixels da imagem.

    Args:
        img: Imagem de entrada, representada como um array NumPy.
        sigma: Desvio-padrão do ruído gaussiano. Deve ser não negativo.
        seed: Semente opcional para reproduzir a geração do ruído
            em diferentes execuções.

    Returns:
        Nova imagem com o ruído adicionado, em np.float64.
        Os valores não são recortados para o intervalo [0, 255],
        permitindo que o tratamento seja feito nas etapas seguintes.

    Raises:
        ValueError: Se sigma for negativo.
    """

    if sigma < 0:
        raise ValueError("Sigma não pode ser negativo.")

    # Cria um gerador aleatório; a seed permite reproduzir o ruído.
    rng = np.random.default_rng(seed)

    # Gera um valor de ruído para cada posição da imagem.
    noise = rng.normal(
        loc=0.0,
        scale=sigma,
        size=img.shape
    )

    # Converte a imagem para float64 e adiciona o ruído sem modificar a original.
    return img.astype(np.float64, copy=False) + noise