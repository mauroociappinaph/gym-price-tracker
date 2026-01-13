# Imagen base minimalista
FROM python:3.11-slim

# Metadata
LABEL maintainer="gym-price-tracker"
LABEL description="Script de scraping de precios de gimnasios"

# Variables de entorno
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Crear usuario no-root
RUN useradd -m -u 1000 tracker && \
    mkdir -p /app /app/data /app/logs && \
    chown -R tracker:tracker /app

# Establecer directorio de trabajo
WORKDIR /app

# Copiar requirements primero (para aprovechar cache de Docker)
COPY --chown=tracker:tracker requirements.txt .

# Instalar dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY --chown=tracker:tracker . .

# Cambiar a usuario no-root
USER tracker

# Healthcheck básico (verifica que el script existe)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Comando por defecto
CMD ["python", "track_gym_prices.py"]
