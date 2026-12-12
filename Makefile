# Configurações do projeto
PYTHON = .venv/bin/python
SIGMA = 25
PATCH_SIZE = 16
BLOCK_ROWS = 32
SEED = 42

# Caminhos das imagens
ORIGINAL = images/example1.jpg
NOISY = images/example1_noisy.png
OUTPUT = images/example1_denoised.png

.DEFAULT_GOAL := run

.PHONY: run install setup test noise patch8 patch16 clean help

# Executa o algoritmo de remoção de ruído
run:
	$(PYTHON) -m src.main $(NOISY) \
		--sigma $(SIGMA) \
		--patch-size $(PATCH_SIZE) \
		--block-rows $(BLOCK_ROWS) \
		--reference $(ORIGINAL) \
		--output $(OUTPUT)

# Cria o ambiente virtual
setup:
	python3 -m venv .venv
	$(PYTHON) -m pip install -r requirements.txt

# Instala as dependências
install:
	$(PYTHON) -m pip install -r requirements.txt

# Executa os testes
test:
	$(PYTHON) -m pytest tests/ -v

# Adiciona ruído artificial e aplica o filtro
noise:
	$(PYTHON) -m src.main $(ORIGINAL) \
		--sigma $(SIGMA) \
		--add-noise \
		--seed $(SEED) \
		--patch-size $(PATCH_SIZE) \
		--block-rows $(BLOCK_ROWS) \
		--output $(OUTPUT)

# Executa com patches 8x8
patch8:
	$(MAKE) run PATCH_SIZE=8 OUTPUT=images/example1_denoised_8.png

# Executa com patches 16x16
patch16:
	$(MAKE) run PATCH_SIZE=16 OUTPUT=images/example1_denoised_16.png

# Remove as imagens geradas pelo filtro
clean:
	rm -f images/example1_denoised.png
	rm -f images/example1_denoised_8.png
	rm -f images/example1_denoised_16.png

# Exibe os comandos disponíveis
help:
	@echo "make          - Executa o algoritmo DCT"
	@echo "make run      - Executa o algoritmo DCT"
	@echo "make setup    - Cria o ambiente virtual"
	@echo "make install  - Instala as dependencias"
	@echo "make test     - Executa os testes"
	@echo "make noise    - Adiciona ruido e aplica o filtro"
	@echo "make patch8   - Executa com patches 8x8"
	@echo "make patch16  - Executa com patches 16x16"
	@echo "make clean    - Remove as imagens filtradas"
	@echo "make help     - Exibe os comandos"