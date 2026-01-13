# Gym Price Tracker 🏋️

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://GitHub.com/mauroociappina/gym-price-tracker/graphs/commit-activity)

Script Python productivo para monitoreo automatizado de precios y promociones de gimnasios competidores. Obtén histórico de precios, detección de cambios y reportes detallados de forma semanal.

> [!IMPORTANT]
> **Aviso sobre Instagram**: Instagram bloquea el scraping automatizado de perfiles públicos. Este proyecto incluye la infraestructura necesaria usando Selenium, pero se recomienda la carga manual de precios inicial o el uso de sitios web oficiales como fuente principal.

## 🎯 Características

- ✅ **Scraping Híbrido**: Soporte para sitios web (Selenium/BeautifulSoup) e Instagram público.
- ✅ **Persistencia Histórica**: Base de datos SQLite integrada para seguimiento a largo plazo.
- ✅ **Análisis Inteligente**: Detección automática de aumentos, bajas y nuevos planes.
- ✅ **Detección de Promociones**: Seguimiento de ofertas temporales y cambios en textos promocionales.
- ✅ **Reportes Multiformato**: Salida formateada en consola, exportación a CSV y JSON detallado.
- ✅ **Arquitectura Robusta**: Containerizado con Docker, logging estructurado y manejo de errores.
- ✅ **Automatización**: Preparado para cron y cloud schedulers (AWS, GCP, Azure).

## 📋 Requisitos

- Python 3.11+
- Google Chrome (para Selenium)
- Docker (opcional, recomendado para automatización)

## 🚀 Instalación Rápida

### Opción 1: Local (Recomendado para desarrollo)

```bash
# 1. Clonar el proyecto
git clone https://github.com/mauroociappina/gym-price-tracker.git
cd gym-price-tracker

# 2. Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar variables de entorno e inicializar
cp .env.example .env
```

### Opción 2: Docker

```bash
docker-compose up --build
```

## ⚙️ Configuración de Gimnasios

Edita `config/gyms.yaml` para agregar los competidores:

```yaml
gyms:
  - name: "SportClub MDP"
    url: "https://www.sportclub.com.ar"
    instagram: "sportclub"
    scraper_type: "web"
    selectors:
      price: ".precio"
      plan_type: ".plan"
```

## 🎮 Funcionamiento y Reportes

Al ejecutar `python track_gym_prices.py`, el sistema:
1. Escanea las fuentes configuradas.
2. Compara con la base de datos histórica.
3. Genera un reporte detallado:

```text
--------------------------------------------------------------------------------
ANÁLISIS DE CAMBIOS DE PRECIOS
--------------------------------------------------------------------------------

📈 AUMENTOS (2):
  ⚠️ ↑ Megatlon - mensual
     $25,000.00 → $27,500.00 (+2,500.00 | +10.0%)

✨ PLANES NUEVOS (1):
  • FitZone - promocion: $18,000.00
```

## 📁 Estructura del Proyecto

```text
gym-price-tracker/
├── src/
│   ├── scrapers/       # Selenium & BS4 Scrapers
│   ├── database/       # SQLite Repository
│   ├── analyzers/      # Change Detection Logic
│   ├── reporters/      # Console & File Generators
│   └── utils/          # Config & Structured Logging
├── config/             # YAML configurations
├── data/               # Persistent SQLite & CSV Reports
└── logs/               # Execution logs
```

## 🔒 Consideraciones Éticas y Legales

Este proyecto ha sido diseñado siguiendo principios de scraping ético:
- Respeto del archivo `robots.txt`.
- Implementación de retardos (delays) entre peticiones.
- Identificación clara mediante User-Agent.
- Acceso exclusivo a información pública (sin login).

## 📄 Licencia

Este proyecto está bajo la Licencia MIT - mira el archivo [LICENSE](LICENSE) para detalles.

---

**Desarrollado por [Mauro Ciappina](https://mauro-ciappina-portfolio.vercel.app/)** 🏋️‍♂️
