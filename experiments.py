import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
from skimage import data

from src.main import denoise_image
from src.metrics import psnr
from src.noise import add_gaussian_noise

OUT = Path("resultados")
FIGS = OUT / "figs"
TEST = Path("images/test")

FONTES = {
    "astronaut": data.astronaut,
    "coffee": data.coffee,
    "chelsea": data.chelsea,
    "camera": data.camera,
    "brick": data.brick,
    "moon": data.moon,
}
IMAGENS = ["astronaut", "coffee", "chelsea", "example1", "camera", "brick", "moon"]
RGB = {"astronaut", "coffee", "chelsea", "example1"}
SIGMAS = [10, 20, 30, 50, 100]
SEEDS = [42, 43, 44]
rotulo = lambda n: "burano" if n == "example1" else n


def preparar_imagens():
    TEST.mkdir(parents=True, exist_ok=True)
    imgs = {}
    for n in IMAGENS:
        if n == "example1":
            img = np.asarray(Image.open("images/example1.jpg").convert("RGB"), dtype=np.float64)
        else:
            raw = FONTES[n]().astype(np.float64)
            if raw.max() <= 1.0:
                raw *= 255.0
            h, w = raw.shape[:2]
            lado = min(h, w)
            raw = raw[(h - lado) // 2:(h + lado) // 2, (w - lado) // 2:(w + lado) // 2]
            pil = Image.fromarray(np.clip(raw, 0, 255).astype(np.uint8)).resize((256, 256), Image.Resampling.LANCZOS)
            img = np.asarray(pil, dtype=np.float64)
        imgs[n] = img
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(TEST / f"{n}.png")
    return imgs


def rodar(tarefa):
    nome, img, seed, sigma, patch, dec = tarefa
    ruid = add_gaussian_noise(img, sigma, seed=seed)
    t0 = time.perf_counter()
    filt = denoise_image(ruid, sigma, patch, 32, dec)
    return {
        "img": nome, "seed": seed, "sigma": sigma, "P": patch, "dec": dec,
        "psnr_noisy": float(psnr(img, ruid)), "psnr_den": float(psnr(img, filt)),
        "time": time.perf_counter() - t0,
    }


def executar(imgs):
    OUT.mkdir(parents=True, exist_ok=True)
    tarefas = [
        (n, img, sd, sg, p, dec)
        for n, img in imgs.items() for sd in SEEDS for sg in SIGMAS
        for p in (8, 16) for dec in ((True, False) if img.ndim == 3 else (True,))
    ]
    print(f"Executando {len(tarefas)} testes...", flush=True)
    with ProcessPoolExecutor() as pool:
        todos = list(pool.map(rodar, tarefas))
    for n in IMAGENS:
        (OUT / f"res_{n}.json").write_text(json.dumps([r for r in todos if r["img"] == n], indent=2))
    return todos


def mostrar(ax, img, titulo):
    u8 = np.clip(np.round(img), 0, 255).astype(np.uint8)
    ax.imshow(u8, cmap="gray" if u8.ndim == 2 else None, vmin=0, vmax=255)
    ax.set_title(titulo, fontsize=7)
    ax.axis("off")


def gerar_figs(imgs, dados):
    FIGS.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 8, "font.family": "serif"})
    med = lambda n, s, p, d=True, c="psnr_den": float(np.mean([
        x[c] for x in dados if x["img"] == n and x["sigma"] == s and x["P"] == p and x["dec"] == d
    ]))

    # 1. Conjunto de teste
    fig, axes = plt.subplots(1, len(IMAGENS), figsize=(1.05 * len(IMAGENS), 1.6))
    for ax, n in zip(axes, IMAGENS):
        mostrar(ax, imgs[n], rotulo(n))
    fig.tight_layout(pad=0.3)
    fig.savefig(FIGS / "fig_conjunto_teste.png", dpi=200)
    plt.close(fig)

    # 2. Comparação visual com zoom
    fig, axes = plt.subplots(4, 3, figsize=(6.0, 6.4))
    for i, n in enumerate(("astronaut", "camera")):
        orig = imgs[n]
        ruid = add_gaussian_noise(orig, 30, seed=42)
        filt = denoise_image(ruid, 30, 8)
        rec = (slice(40, 120), slice(40, 120)) if n == "astronaut" else (slice(20, 100), slice(100, 180))
        for j, (im, tit) in enumerate([
            (orig, "Original"),
            (ruid, f"Ruidosa ({psnr(orig, ruid):.2f} dB)"),
            (filt, f"Filtrada 8x8 ({psnr(orig, filt):.2f} dB)"),
        ]):
            mostrar(axes[2 * i, j], im, f"{rotulo(n)}: {tit}")
            mostrar(axes[2 * i + 1, j], im[rec], "Detalhe")
    fig.tight_layout(pad=0.35)
    fig.savefig(FIGS / "fig_resultado_visual.png", dpi=200)
    plt.close(fig)

    # 3. Curvas PSNR x Sigma
    grupos = [
        ([n for n in IMAGENS if n in RGB], "Coloridas (média de 4)", True),
        ([n for n in IMAGENS if n not in RGB], "Em cinza (média de 3)", False),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for ax, (g, tit, eh_rgb) in zip(axes, grupos):
        curva = lambda p, d=True, c="psnr_den": [np.mean([med(n, s, p, d, c) for n in g]) for s in SIGMAS]
        ax.plot(SIGMAS, curva(8, c="psnr_noisy"), "k:o", label="Ruidosa")
        ax.plot(SIGMAS, curva(8), "-s", label="DCT 8x8")
        ax.plot(SIGMAS, curva(16), "-^", label="DCT 16x16")
        if eh_rgb:
            ax.plot(SIGMAS, curva(8, False), "--s", alpha=0.6, label="8x8 sem descorrel.")
            ax.plot(SIGMAS, curva(16, False), "--^", alpha=0.6, label="16x16 sem descorrel.")
        ax.set(xlabel="Sigma", ylabel="PSNR (dB)", title=tit)
        ax.grid(alpha=0.3)
        ax.legend(fontsize=6)
    fig.tight_layout(pad=0.35)
    fig.savefig(FIGS / "fig_psnr_sigma.png", dpi=200)
    plt.close(fig)


def main():
    imgs = preparar_imagens()
    jsons = [OUT / f"res_{n}.json" for n in IMAGENS]
    dados = (
        [x for p in jsons for x in json.loads(p.read_text())]
        if all(p.exists() for p in jsons) else executar(imgs)
    )
    gerar_figs(imgs, dados)
    print("Concluído!")


if __name__ == "__main__":
    main()
