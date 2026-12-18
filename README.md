# Órbita segura SDR Tools

Herramientas Python para el análisis legal de SDR y satélites: análisis de capturas IQ, potencia, espectro e informes.

## Uso defensivo

Uso defensivo y de laboratorio, solo recepción. Respeta la normativa aplicable a la recepción de radio en tu jurisdicción.

## Uso

```bash
python3 iq_report.py captura.iq --sample-rate 2400000 --center-freq 137100000
```

Genera un informe en Markdown con el número de muestras, la duración, la frecuencia central, la potencia y el valor RMS de una captura IQ en formato int8 entrelazado.

Desde la v0.2, `iq_report.py` incluye además detección de picos espectrales: aplica una FFT radix-2 con ventana Hann (con eliminación de la continua) y lista los picos principales con su desplazamiento respecto a la frecuencia central, su frecuencia absoluta y su nivel en dBFS. Todo ello solo con la biblioteca estándar de Python, sin dependencias externas. El tamaño de la FFT y el número de picos se pueden ajustar con `--fft-size` (potencia de dos, 4096 por defecto) y `--peaks` (10 por defecto):

```bash
python3 iq_report.py captura.iq --sample-rate 2400000 --center-freq 137100000 --fft-size 8192 --peaks 15
```

## Licencia

MIT. Véase [LICENSE](LICENSE).
