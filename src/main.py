import sys
from pathlib import Path
import numpy as np
from color_transform import rgb_to_decorrelated, decorrelated_to_rgb
from io_utils import load_image, save_image
from metrics import mse, psnr
from noise import add_gaussian_noise

def generate_noisy_image_sample(image_argv):
    """Gera a imagem ruidosa para testes"""
    image = load_image(image_argv)
    noisy = add_gaussian_noise(image, sigma=25, seed=42)
    save_image("images/example1_noisy.png", noisy)

def demonstrate_color_reconstruction(image: np.ndarray, image_argv) -> None:
    """Demonstra a transformação de cor e a reconstrução da imagem.

    Aplica a transformação RGB para canais decorrelacionados e sua
    inversa, verificando se a imagem reconstruída é equivalente
    à original.

    Args:
        image: Imagem RGB original no formato (H, W, 3).
    """

    decorrelated = rgb_to_decorrelated(image)
    reconstructed = decorrelated_to_rgb(decorrelated)

    image_name = Path(image_argv).stem

    save_image(f"images/{image_name}_reconstructed.png", reconstructed)

    error = mse(image, reconstructed)
    quality = psnr(image, reconstructed)

    print(f"MSE: {error:.12f}")
    print(f"PSNR: {quality} dB")

    assert np.allclose(image, reconstructed, atol=1e-10)

    print("Reconstrução praticamente igual à original: OK")



def main():
    # recebe o caminho da imagem pelo terminal
    if len(sys.argv) != 2:
        print("Uso: python3 -m src.main <caminho_da_imagem>")
        return

    image = load_image(sys.argv[1])

    demonstrate_color_reconstruction(image, sys.argv[1])

    # a linha abaixo cria uma imagem ruidosa para testes, já está disponível em images/example1.noisy.png
    # generate_noisy_image_sample(sys.argv[1])

if __name__ == "__main__":
    main()