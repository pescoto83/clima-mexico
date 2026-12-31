# Clima México

Temperatura y lluvia diarias de 30 ciudades de México, con actualización automática cada mañana.

| Archivo | Contenido | Fuente |
|---|---|---|
| `datos/clima_diario.csv` | Clima ocurrido desde el 1 de enero de 2023 | NASA POWER |
| `datos/pronostico.csv` | Pronóstico tal como se publicó cada día | Servicio Meteorológico Nacional (CONAGUA) |
| `datos/ciudades.csv` | Catálogo de ciudades | Claves municipales del INEGI |

## Notas
- El clima ocurrido llega con unos días de retraso y NASA corrige valores recientes; cada día se vuelven a bajar los últimos 200 días.
- Los datos de NASA son promedios de zonas de unos 55 km: sirven para comparar ciudades, no colonias.
- **CDMX y Toluca traen exactamente el mismo clima ocurrido**, porque caen en la misma zona de NASA. No las compares entre sí; su pronóstico sí es distinto.
- En ciudades junto a sierras (Monterrey, por ejemplo) la temperatura puede salir más baja que la real. Conviene comparar cada día contra lo normal de esa misma ciudad, no los grados absolutos entre ciudades.
- `dias_anticipacion`: 0 = pronóstico para el mismo día, 1 = para mañana, etc.
- Una celda vacía significa sin dato, no cero.

## Agregar una ciudad
Añade un renglón a `datos/ciudades.csv`; su histórico se descarga solo.

## Créditos
Clima ocurrido: NASA Langley Research Center (LaRC) POWER Project, CC BY 4.0. Pronóstico: Servicio Meteorológico Nacional, CONAGUA.
