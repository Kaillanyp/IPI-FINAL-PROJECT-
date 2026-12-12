import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from src.color_transform import (
    rgb_to_decorrelated,
    decorrelated_to_rgb
)

from src.io_utils import load_image, save_image
from src.noise import add_gaussian_noise
from src.metrics import mse, psnr

from src.patches import (
    image_to_patches,
    patches_to_image,
    coverage_map
)

from src.dct_filter import filter_patches_dct


def denoise_image(
    img,
    sigma,
    patch_size=16,
    block_rows=32,
    decorrelate=True
):
    # Remove o ruído de uma imagem utilizando DCT local

    img = np.asarray(img, dtype=np.float64)

    # Validação dos parâmetros.
    if img.ndim != 2 and not (
        img.ndim == 3 and img.shape[2] == 3
    ):
        raise ValueError(
            "A imagem deve estar em tons de cinza ou RGB."
        )

    if not np.isfinite(sigma) or sigma < 0:
        raise ValueError("Sigma deve ser finito e não negativo.")

    if patch_size not in (8, 16):
        raise ValueError("O patch deve ser 8 ou 16.")

    if (
        isinstance(block_rows, (bool, np.bool_))
        or not isinstance(block_rows, (int, np.integer))
        or block_rows <= 0
    ):
        raise ValueError("block_rows deve ser inteiro positivo.")

    height, width = img.shape[:2]

    if height < patch_size or width < patch_size:
        raise ValueError("A imagem é menor que o patch.")

    # Verifica se a imagem é colorida.
    is_rgb = img.ndim == 3

    # Descorrelação dos canais RGB.
    if is_rgb and decorrelate:
        channels = rgb_to_decorrelated(img)

    elif is_rgb:
        channels = img.copy()

    else:
        channels = img[:, :, np.newaxis]

    # Calcula o mapa de cobertura.
    coverage = coverage_map(
        (height, width),
        patch_size
    )

    # Armazena os canais restaurados.
    restored = np.zeros_like(
        channels,
        dtype=np.float64
    )

    total_rows = height - patch_size + 1

    # Processa cada canal separadamente.
    for c in range(channels.shape[2]):

        channel = channels[:, :, c]

        accumulated = np.zeros(
            (height, width),
            dtype=np.float64
        )

        # Processamento por faixas.
        for start in range(0, total_rows, block_rows):

            end = min(start + block_rows, total_rows)

            # Extrai os patches da faixa.
            patches = image_to_patches(
                channel,
                patch_size=patch_size,
                rows=(start, end)
            )

            # Aplica DCT, limiarização e IDCT.
            filtered_patches = filter_patches_dct(
                patches,
                sigma
            )

            # Soma os patches filtrados.
            accumulated += patches_to_image(
                filtered_patches,
                img_shape=(height, width),
                rows=(start, end),
                normalize=False
            )

        # Calcula a média dos pixels sobrepostos.
        restored[:, :, c] = accumulated / coverage

    # Reconstrói a imagem.
    if is_rgb and decorrelate:
        restored = decorrelated_to_rgb(restored)

    elif not is_rgb:
        restored = restored[:, :, 0]

    # Limita os valores ao intervalo válido.
    return np.clip(restored, 0, 255)


def main(argv=None):
    """Executa o algoritmo completo de remoção de ruído."""

    # Diretório raiz do projeto.
    project_root = Path(__file__).resolve().parent.parent

    images_dir = project_root / "images"

    # Argumentos de execução.
    parser = argparse.ArgumentParser(
        description="DCT Image Denoising"
    )

    parser.add_argument(
        "image",
        nargs="?",
        default=str(images_dir / "example1_noisy.png")
    )

    parser.add_argument(
        "--sigma",
        type=float,
        default=25.0
    )

    parser.add_argument(
        "--patch-size",
        type=int,
        choices=[8, 16],
        default=16
    )

    parser.add_argument(
        "--block-rows",
        type=int,
        default=32
    )

    parser.add_argument(
        "--output",
        default=str(images_dir / "example1_denoised.png")
    )

    parser.add_argument(
        "--add-noise",
        action="store_true"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42
    )

    parser.add_argument(
        "--no-decorrelate",
        action="store_true"
    )

    parser.add_argument(
        "--reference",
        default=None
    )

    args = parser.parse_args(argv)

    input_path = Path(args.image)
    output_path = Path(args.output)

    # Verifica se a imagem existe.
    if not input_path.is_file():
        parser.error(
            f"Imagem não encontrada: {input_path.resolve()}"
        )

    print("=" * 50)
    print("DCT IMAGE DENOISING")
    print("=" * 50)

    print(f"Imagem de entrada: {input_path}")
    print(f"Sigma: {args.sigma}")
    print(f"Limiar: {3 * args.sigma}")
    print(f"Patch: {args.patch_size}x{args.patch_size}")

    # Carrega a imagem
    image = load_image(str(input_path))

    print(f"Dimensões: {image.shape}")

    reference = None

    # Adiciona ruído, caso solicitado.
    if args.add_noise:

        reference = image.copy()

        noisy = add_gaussian_noise(
            image,
            sigma=args.sigma,
            seed=args.seed
        )

    else:
        noisy = image

    # Carrega a referência limpa, caso informada.
    if args.reference:
        reference = load_image(args.reference)

    print("\nIniciando a remoção de ruído...")

    start_time = perf_counter()

    # Executa o algoritmo.
    denoised = denoise_image(
        noisy,
        sigma=args.sigma,
        patch_size=args.patch_size,
        block_rows=args.block_rows,
        decorrelate=not args.no_decorrelate
    )

    elapsed = perf_counter() - start_time

    # Cria o diretório de saída, caso não exista.
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Salva a imagem restaurada.
    save_image(str(output_path), denoised)

    print("\nProcessamento concluído!")
    print(f"Tempo de execução: {elapsed:.3f} segundos")
    print(f"Imagem salva em: {output_path.resolve()}")

    # Calcula as métricas, caso exista referência.
    if reference is not None:

        print("\nMÉTRICAS DE QUALIDADE")
        print("-" * 50)

        print(f"MSE antes: {mse(reference, noisy):.4f}")
        print(f"MSE depois: {mse(reference, denoised):.4f}")

        print(f"PSNR antes: {psnr(reference, noisy):.4f} dB")
        print(f"PSNR depois: {psnr(reference, denoised):.4f} dB")

        improvement = (
            psnr(reference, denoised)
            - psnr(reference, noisy)
        )

        print(f"Ganho de PSNR: {improvement:.4f} dB")

    print("=" * 50)


if __name__ == "__main__":
    main()