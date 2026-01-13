# Guía para subir a GitHub y Publicar en LinkedIn

## 🐙 Pasos para GitHub

### 1. Crear el repositorio en GitHub
1. Ve a [GitHub](https://github.com/new).
2. Nombre del repo: `gym-price-tracker` (o el que prefieras).
3. Descripción: `Python tool for automated gym price monitoring and competitive analysis.`
4. Publico.
5. **NO** selecciones "Initialize this repository with a README" (ya lo tenemos).

### 2. Comandos en la terminal
Ejecuta estos comandos en la carpeta del proyecto (`/Users/mauroociappina/Desktop/App de scraping de la competenci/gym-price-tracker`):

```bash
# Inicializar git
git init

# Agregar todos los archivos
git add .

# Primer commit
git commit -m "feat: initial implementation of gym price tracker with selenium"

# Cambiar a la rama principal
git branch -M main

# Conectar con el repo remoto (REEMPLAZA <tu-usuario> por tu nombre de usuario de GitHub)
git remote add origin https://github.com/<tu-usuario>/gym-price-tracker.git

# Subir al repo
git push -u origin main
```

---

## 💼 Pasos para LinkedIn

### 1. Preparar la publicación
Te sugiero usar un tono profesional pero entusiasta. Aquí tienes el borrador listo:

**Texto del Post:**
> 🏋️‍♂️ **Nuevo Proyecto: Automatización y Análisis Competitivo para el Sector Fitness**
>
> He desarrollado **Gym Price Tracker**, una herramienta profesional en Python diseñada para monitorear automáticamente los cambios de precios y promociones de gimnasios competidores.
>
> En un mercado tan dinámico como el fitness, tener datos históricos y alertas sobre movimientos de la competencia es una ventaja estratégica clave.
>
> **🚀 ¿Qué hace este script?**
> ✅ **Scraping Híbrido**: Extrae datos de sitios web (Selenium) e Instagram.
> ✅ **Persistencia Inteligente**: Almacena histórico en SQLite.
> ✅ **Análisis de Tendencias**: Detecta aumentos, bajas y nuevas ofertas semanalmente.
> ✅ **Reportes Automáticos**: Genera reportes en consola, CSV y JSON listos para analizar.
> ✅ **Docker Ready**: Listo para correr en cualquier servidor o nube.
>
> **🛠️ Stack Técnico:** Python, Selenium, BeautifulSoup, SQLite, Docker.
>
> Este proyecto no es solo un scraper; es una infraestructura completa para la toma de decisiones basada en datos.
>
> 📂 **Repositorio en GitHub:** [LINK A TU REPO]
> 🌐 **Portfolio:** https://mauro-ciappina-portfolio.vercel.app/
>
> #Python #Automation #DataAnalytics #FitnessIndustry #WebScraping #MarketingIntelligence #OpenSource
>

---

## 💡 Recomendaciones para GitHub
- Asegúrate de que el archivo `.env` NO se suba (ya está en `.gitignore`, así que no hay problema).
- Si tienes screenshots del script corriendo (el resumen que sale en consola), agrégalas a la carpeta `docs` y ponlas en el README para que sea visualmente impactante.
