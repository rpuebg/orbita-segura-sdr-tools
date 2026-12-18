# Órbita segura SDR Tools

Herramientas Python para el análisis legal de SDR y satélites: análisis de capturas IQ, potencia, espectro e informes.

## Uso defensivo

Uso defensivo y de laboratorio, solo recepción. Respeta la normativa aplicable a la recepción de radio en tu jurisdicción.

## Uso

```bash
python3 iq_report.py captura.iq --sample-rate 2400000 --center-freq 137100000
```

Genera un informe en Markdown con el número de muestras, la duración, la frecuencia central, la potencia y el valor RMS de una captura IQ en formato int8 entrelazado.

## Licencia

MIT. Véase [LICENSE](LICENSE).
