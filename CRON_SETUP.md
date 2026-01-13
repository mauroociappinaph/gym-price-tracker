# Configuración de Automatización con Cron

Este archivo contiene ejemplos de configuración para automatizar la ejecución del script todos los lunes a las 6:00 AM.

## 📅 Formato de Cron

```
┌───────────── minuto (0 - 59)
│ ┌───────────── hora (0 - 23)
│ │ ┌───────────── día del mes (1 - 31)
│ │ │ ┌───────────── mes (1 - 12)
│ │ │ │ ┌───────────── día de la semana (0 - 6) (0 = domingo)
│ │ │ │ │
│ │ │ │ │
* * * * *
```

## 🐳 Opción 1: Con Docker (Recomendado)

### Editar crontab

```bash
crontab -e
```

### Agregar línea

```bash
# Ejecutar todos los lunes a las 6:00 AM
0 6 * * 1 cd /Users/mauroociappina/Desktop/App\ de\ scraping\ de\ la\ competenci/gym-price-tracker && docker-compose up >> logs/cron.log 2>&1
```

**Nota:** Ajustar la ruta completa al proyecto.

## 🐍 Opción 2: Con Python Local

### Agregar a crontab

```bash
# Ejecutar todos los lunes a las 6:00 AM
0 6 * * 1 cd /Users/mauroociappina/Desktop/App\ de\ scraping\ de\ la\ competenci/gym-price-tracker && /Users/mauroociappina/Desktop/App\ de\ scraping\ de\ la\ competenci/gym-price-tracker/venv/bin/python track_gym_prices.py >> logs/cron.log 2>&1
```

## 📋 Verificar Cron Configurado

```bash
# Listar tareas cron actuales
crontab -l

# Ver logs de cron del sistema (macOS)
tail -f /var/log/system.log | grep cron

# Ver logs del script
tail -f /ruta/al/proyecto/logs/cron.log
```

## 🧪 Probar Cron Manualmente

```bash
# Ejecutar el comando exacto que cron ejecutará
cd /Users/mauroociappina/Desktop/App\ de\ scraping\ de\ la\ competenci/gym-price-tracker && docker-compose up >> logs/cron.log 2>&1
```

## ⏰ Otros Horarios Útiles

```bash
# Todos los días a las 6:00 AM
0 6 * * * comando

# Todos los lunes y viernes a las 9:00 AM
0 9 * * 1,5 comando

# Cada 6 horas
0 */6 * * * comando

# Primer día de cada mes a las 8:00 AM
0 8 1 * * comando
```

## 🔍 Troubleshooting

### Cron no ejecuta el script

1. **Verificar permisos:**
   ```bash
   chmod +x track_gym_prices.py
   ```

2. **Verificar rutas absolutas:**
   - Cron no tiene el mismo PATH que tu shell
   - Usar rutas absolutas para todo

3. **Verificar logs:**
   ```bash
   tail -f logs/cron.log
   ```

4. **Probar comando manualmente:**
   - Copiar el comando exacto de crontab
   - Ejecutar en terminal
   - Verificar errores

### Docker no inicia

1. **Verificar que Docker Desktop esté corriendo**
2. **Usar ruta absoluta a docker-compose:**
   ```bash
   0 6 * * 1 cd /ruta && /usr/local/bin/docker-compose up
   ```

## 🌐 Alternativas Cloud

### AWS EventBridge

```json
{
  "schedule": "cron(0 9 * * MON *)",
  "timezone": "America/Argentina/Buenos_Aires"
}
```

### GCP Cloud Scheduler

```bash
gcloud scheduler jobs create http gym-tracker-weekly \
  --schedule="0 6 * * 1" \
  --time-zone="America/Argentina/Buenos_Aires" \
  --uri="https://gym-tracker-xxx.run.app"
```

### Azure Logic Apps

- Trigger: Recurrence
- Frequency: Week
- On these days: Monday
- At these hours: 6
- At these minutes: 0

## 📧 Notificaciones por Email (Opcional)

### Agregar a cron para recibir email en caso de error

```bash
MAILTO=tu-email@ejemplo.com
0 6 * * 1 cd /ruta && docker-compose up
```

**Nota:** Requiere configurar `sendmail` o similar en el sistema.

---

**Última actualización:** 2026-01-12
