import sys
from io_utils import load_image


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 main.py <caminho_da_imagem>")
        return

    path = sys.argv[1]

    image = load_image(path)

    print("Imagem carregada com sucesso!")
    print("Formato:", image.shape)
    print("Tipo:", image.dtype)
    print("Intensidade mínima:", image.min())
    print("Intensidade máxima:", image.max())


if __name__ == "__main__":
    main()