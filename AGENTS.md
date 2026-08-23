# Recolector de Carreteras México

Sistema de recolección de noticias sobre carreteras y autopistas de México.
Genera un informe Word (.docx) con título, enlace, fuente y fecha de cada noticia.

## Características

- **Fuentes**: 19 búsquedas RSS de Google News con frases exactas (rutas específicas y temáticas: inversión, construcción, bloqueos, SICT, casetas, robos, asaltos)
- **Velocidad**: recolección en paralelo con aiohttp
- **Filtro**: solo noticias de las últimas 24 horas
- **Veracidad**: verificación cruzada + detección de clickbait
- **Salida**: informe .docx en `datos/` que se abre automáticamente al terminar
- **Portable**: ejecutable .exe sin dependencias externas (PyInstaller onefile)

## Estructura

```
├── config/settings.py          # Fuentes RSS y configuración
├── colectores/
│   ├── async_collector.py      # Colector async con reintentos
│   └── news_collector.py       # Parser RSS/XML
├── generadores/
│   └── doc_generator.py        # Generador del informe Word (.docx)
├── verificadores/
│   └── data_verifier.py        # Verificación cruzada + detección clickbait
├── datos/                      # Informes .docx generados
├── main.py                     # Punto de entrada
├── build.py                    # Script para crear ejecutable
└── requirements.txt            # Dependencias
```

## Uso

```bash
# Instalar dependencias
pip install -r requirements.txt

python main.py              # recolecta -> genera Reportes_Carreteras/<fecha_hora>/Informe_*.docx -> lo abre
python main.py --collect    # solo recolecta y genera el informe (no lo abre)
python main.py --build      # crea el ejecutable
```

Cada ejecución crea una subcarpeta `AAAA-MM-DD_HH-MM-SS` (fecha y hora de
creación) dentro de `Reportes_Carreteras/`, donde se guarda su informe.
El informe contiene el listado completo de noticias de la ejecución, agrupadas
por feed de origen. Cada entrada incluye título en negritas, hipervínculo
clicable y una línea con fuente y fecha (`dd/mm/yyyy HH:MM`).

## Crear ejecutable

```bash
pip install pyinstaller
python build.py
```

El ejecutable se crea en el Escritorio como `RecolectorCarreteras.exe`.

## Distribución a otro PC (portabilidad)

El `.exe` es totalmente portable:

**No requiere en el PC destino:**
- Python ni dependencias: todo va empaquetado dentro del exe
- Instalación: basta copiar el archivo (USB, Drive, zip)

**Requisitos mínimos del PC destino:**
1. Windows 10/11 de 64 bits (mismo donde se compiló)
2. Conexión a internet (para los feeds RSS)
3. Algún visor de `.docx` asociado (Word, LibreOffice...) para abrir el informe automáticamente

**Comportamiento:** al ejecutarlo se crea la carpeta `Reportes_Carreteras/`
junto al exe, con una subcarpeta por ejecución (fecha y hora de creación)
que recopila su informe. No deja rutas fijas al equipo de origen.

**Avisos comunes:**
- SmartScreen/antivirus puede mostrar "Windows protegió tu PC" → "Más información → Ejecutar de todas formas" (falso positivo habitual de PyInstaller)
- El primer arranque tarda unos segundos extra (~5-10 seg): el exe onefile se auto-extrae a temp

## Plan de rediseño v1.1 (web → documento)

| Cambio | Detalle |
|--------|---------|
| Eliminado | Panel web Flask (carpeta `web/`, flask en requirements/build.py) |
| Nuevo | `generadores/doc_generator.py` — informe .docx con python-docx |
| Contenido informe | Título + link clicable + fuente/fecha, agrupado por feed, listado completo |
| Flujo exe | Recolectar → generar .docx → abrirlo con visor predeterminado |
| Limpieza | `logs/` vacío, JSON viejo de config anterior, `.spec` obsoleto |

## Fuentes RSS

19 búsquedas de Google News que reflejan el glosario de palabras del cliente,
con frases exactas (`%22...%22`) y filtradas a México (`gl=MX&ceid=MX:es-419`):

- **Rutas específicas** (10): Pinfra; Autopistas Siglo XXI, Monterrey-Nuevo
  Laredo, Rumbo Nuevo (Tamaulipas), Colima, México-Toluca, Tepic-Guadalajara,
  Tepic-Mazatlán, Mazatlán-Culiacán y Las Varas-Vallarta
- **Temáticas México + término exacto** (9): "Inversión", "Construcción",
  "Bloqueo", "SICT", "Caseta", "Robo" y "Asalto" — cada una combinada con
  Carretera o Autopista según el glosario
- Solo se conservan noticias de las últimas 24 horas
- Detalle en `config/settings.py`
