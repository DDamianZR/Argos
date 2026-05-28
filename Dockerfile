FROM python:3.11-slim

WORKDIR /app

# Copiar archivos de configuración primero para aprovechar la caché de capas
COPY pyproject.toml README.md LICENSE _version.py ./

# Instalar dependencias (sin extras de desarrollo)
RUN pip install --no-cache-dir -e ".[search]"

# Copiar el código fuente
COPY config.py state.py graph.py main.py ./
COPY models/ ./models/
COPY nodes/ ./nodes/
COPY tools/ ./tools/

# Variable de entorno por defecto (puede sobreescribirse)
ENV OLLAMA_BASE_URL=http://ollama:11434
ENV OLLAMA_MODEL=llama3
ENV LOG_LEVEL=INFO

ENTRYPOINT ["python", "main.py"]
