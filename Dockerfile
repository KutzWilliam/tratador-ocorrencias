# Usa uma imagem Python leve e oficial
FROM python:3.9-slim

# Define o diretório de trabalho dentro do container
WORKDIR /app

# Instala apenas o essencial para compilar bibliotecas matemáticas (se necessário)
# Removemos o 'software-properties-common' que causou o erro
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Cria um arquivo de requirements temporário para instalar as libs
COPY requirements.txt .

# Atualiza o pip e instala as dependências
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copia o restante do código da sua aplicação para o container
COPY . .

# Expõe a porta padrão do Streamlit
EXPOSE 8501

# Checagem de saúde (Healthcheck)
HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health || exit 1

# Comando para iniciar a aplicação
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]