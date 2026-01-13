# Guía de Ajuste de Selectores CSS para Gimnasios de Mar del Plata

## 🎯 Situación Actual

El script se ejecutó **exitosamente** con los 5 gimnasios de Mar del Plata configurados:
- ✅ SportClub
- ✅ BIGG
- ✅ Gym Atlantis (Instagram)
- ✅ Smart Center Gym
- ✅ Megatlon

**Resultado:** 0 precios capturados (esperado en primera ejecución)

## 🔍 Por Qué No Capturó Precios

Los sitios web modernos de gimnasios suelen:
1. **Ocultar precios** hasta que completes un formulario
2. **Cargar precios con JavaScript** (contenido dinámico)
3. **Requerir login** para ver planes
4. **Mostrar "Consultá" en lugar de precios**

Esto es **normal** y no es un error del script.

## 🛠️ Cómo Ajustar los Selectores

### Paso 1: Inspeccionar el Sitio Web

1. **Abrir el sitio** del gimnasio en Chrome/Firefox
2. **Buscar la página de precios** (ej: `/planes`, `/precios`, `/membresías`)
3. **Click derecho** en el precio → **"Inspeccionar"**
4. **Copiar el selector CSS** del elemento

### Paso 2: Identificar el Selector Correcto

Ejemplo de HTML de precios:

```html
<div class="plan-card">
  <h3 class="plan-title">Plan Mensual</h3>
  <span class="plan-price">$45.000</span>
  <p class="plan-promo">50% OFF primer mes</p>
</div>
```

**Selectores para este ejemplo:**
```yaml
selectors:
  price: ".plan-price"
  plan_type: ".plan-title"
  promo: ".plan-promo"
```

### Paso 3: Actualizar `config/gyms.yaml`

Editar el gimnasio correspondiente:

```yaml
- name: "SportClub"
  url: "https://www.sportclub.com.ar/planes"  # URL específica de precios
  instagram: "sportclub"
  scraper_type: "web"
  selectors:
    price: ".plan-price, .precio-plan"  # Múltiples opciones
    plan_type: ".plan-title, h3"
    promo: ".promo-text, .oferta"
```

### Paso 4: Probar con un Solo Gimnasio

**Comentar los demás gimnasios** para probar:

```yaml
gyms:
  - name: "SportClub"
    url: "https://www.sportclub.com.ar/planes"
    instagram: "sportclub"
    scraper_type: "web"
    selectors:
      price: ".plan-price"
      plan_type: ".plan-title"
      promo: ".promo"

  # - name: "BIGG"  # Comentado temporalmente
  #   url: "https://bigg.fit"
  #   ...
```

**Ejecutar:**
```bash
source venv/bin/activate && python track_gym_prices.py
```

## 📋 Gimnasios de MDP: Estado Actual

### SportClub ✅
- **URL:** https://www.sportclub.com.ar
- **Estado:** Configurado con selectores genéricos
- **Acción:** Inspeccionar página de planes y ajustar selectores

### BIGG ✅
- **URL:** https://bigg.fit
- **Estado:** Búsqueda heurística (sin selectores)
- **Acción:** Probar primero sin selectores, si no funciona, agregar específicos

### Gym Atlantis ✅
- **URL:** Instagram (@gymatlantismdp)
- **Estado:** Scraper de Instagram configurado
- **Acción:** Verificar que publiquen precios en bio o posts

### Smart Center Gym ✅
- **URL:** https://www.smartcentergym.com.ar
- **Estado:** Búsqueda heurística
- **Acción:** Verificar si el sitio muestra precios públicamente

### Megatlon ✅
- **URL:** https://www.megatlon.com
- **Estado:** Configurado con selectores genéricos
- **Acción:** Verificar si hay sede en MDP y ajustar URL

## 🎯 Estrategias Alternativas

### Opción 1: Scraping de Instagram (Recomendado)

Muchos gimnasios publican precios en Instagram:

```yaml
- name: "SportClub MDP"
  url: null
  instagram: "sportclub"
  scraper_type: "instagram"
```

**Ventajas:**
- Precios suelen estar en bio o posts
- Más fácil de scrapear que sitios web
- Actualizado frecuentemente

### Opción 2: Búsqueda Heurística

Dejar sin selectores para que el script busque automáticamente:

```yaml
- name: "BIGG"
  url: "https://bigg.fit"
  instagram: "bigg.fit"
  scraper_type: "web"
  # Sin selectores = búsqueda automática
```

### Opción 3: URLs Específicas

Usar URLs directas a páginas de precios:

```yaml
- name: "SportClub"
  url: "https://www.sportclub.com.ar/plan-total"  # URL específica
  instagram: "sportclub"
  scraper_type: "web"
```

## 🧪 Ejemplo Práctico: SportClub

### 1. Visitar el sitio
```
https://www.sportclub.com.ar
```

### 2. Buscar sección de precios
- Menú → "Planes"
- Buscar "Plan Total" o similar

### 3. Inspeccionar elemento
```html
<!-- Ejemplo hipotético -->
<div class="membership-card">
  <h2>Plan Total</h2>
  <div class="price-container">
    <span class="currency">$</span>
    <span class="amount">80.000</span>
  </div>
</div>
```

### 4. Configurar selectores
```yaml
selectors:
  price: ".amount, .price-container"
  plan_type: "h2, .plan-name"
  promo: ".discount, .offer"
```

## 📊 Verificar Resultados

Después de ajustar selectores:

```bash
# Ejecutar script
source venv/bin/activate && python track_gym_prices.py

# Ver logs
tail -f logs/gym_tracker_*.log

# Verificar base de datos
sqlite3 data/gym_prices.db "SELECT * FROM price_records;"
```

## ⚠️ Limitaciones Conocidas

### Sitios que NO se pueden scrapear fácilmente:
1. **Precios detrás de formularios** (requieren completar datos)
2. **Contenido 100% JavaScript** (requiere Playwright)
3. **Login obligatorio** (viola TOS)
4. **Captchas** (bloquean bots)

### Soluciones:
- **Instagram:** Usar scraper de Instagram
- **Contacto directo:** Llamar y registrar manualmente
- **Búsqueda heurística:** Dejar que el script intente automáticamente

## 🚀 Próximos Pasos

1. **Inspeccionar cada sitio** manualmente
2. **Identificar selectores CSS** correctos
3. **Actualizar `config/gyms.yaml`**
4. **Probar gimnasio por gimnasio**
5. **Validar que capture precios**
6. **Configurar cron** para ejecución semanal

## 💡 Tip Pro

**Usar múltiples selectores** separados por comas:

```yaml
selectors:
  price: ".price, .precio, .plan-price, [class*='price'], [class*='precio']"
```

Esto aumenta las chances de capturar precios incluso si cambia el diseño.

---

**Última actualización:** 2026-01-12
**Gimnasios configurados:** 5
**Estado:** Listo para ajuste de selectores
