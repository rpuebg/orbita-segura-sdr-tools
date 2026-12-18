#!/usr/bin/env python3
"""Informe en Markdown de una captura IQ int8 entrelazada (solo recepción).

v0.2: detección de picos espectrales con FFT radix-2 iterativa y ventana
Hann, implementadas solo con la biblioteca estándar de Python (sin
dependencias externas).
"""

import argparse
import math
from array import array

__version__ = "0.2"


def fft(values):
    """FFT radix-2 iterativa (Cooley-Tukey) de una lista de complejos."""
    n = len(values)
    result = list(values)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            result[i], result[j] = result[j], result[i]
    length = 2
    while length <= n:
        angle = -2.0 * math.pi / length
        w_len = complex(math.cos(angle), math.sin(angle))
        half = length // 2
        for start in range(0, n, length):
            w = 1.0 + 0.0j
            for offset in range(half):
                even = result[start + offset]
                odd = result[start + offset + half] * w
                result[start + offset] = even + odd
                result[start + offset + half] = even - odd
                w *= w_len
        length *= 2
    return result


def detect_peaks(spectrum, window_sum, count, min_distance=3):
    """Máximos locales del espectro, de mayor a menor nivel.

    Devuelve pares (bin, nivel_dBFS). Se excluye el bin de continua (0)
    y se exige una separación mínima entre picos para no repetir el
    lóbulo principal de la ventana Hann.
    """
    n = len(spectrum)
    magnitudes = [abs(value) for value in spectrum]
    candidates = []
    for bin_index in range(1, n):
        magnitude = magnitudes[bin_index]
        if magnitude <= 0.0:
            continue
        if magnitude >= magnitudes[(bin_index - 1) % n] and magnitude >= magnitudes[(bin_index + 1) % n]:
            candidates.append((magnitude, bin_index))
    candidates.sort(reverse=True)
    peaks = []
    for magnitude, bin_index in candidates:
        if any(min(abs(bin_index - chosen), n - abs(bin_index - chosen)) < min_distance for chosen, _ in peaks):
            continue
        level_dbfs = 20.0 * math.log10(magnitude / window_sum) if window_sum else float("-inf")
        peaks.append((bin_index, level_dbfs))
        if len(peaks) >= count:
            break
    return peaks


def main():
    parser = argparse.ArgumentParser(description="Informe de una captura IQ int8 entrelazada")
    parser.add_argument("file", help="Archivo IQ (int8 entrelazado I/Q)")
    parser.add_argument("--sample-rate", type=float, required=True, help="Frecuencia de muestreo en Hz")
    parser.add_argument("--center-freq", type=float, required=True, help="Frecuencia central en Hz")
    parser.add_argument("--fft-size", type=int, default=4096, help="Tamaño de la FFT, potencia de dos (por defecto: 4096)")
    parser.add_argument("--peaks", type=int, default=10, help="Número de picos espectrales a listar (por defecto: 10)")
    parser.add_argument("--version", action="version", version=f"iq_report.py {__version__}")
    args = parser.parse_args()
    if args.fft_size < 8 or args.fft_size & (args.fft_size - 1):
        parser.error("--fft-size debe ser una potencia de dos mayor o igual que 8")
    if args.peaks < 1:
        parser.error("--peaks debe ser mayor o igual que 1")
    values = array("b")
    with open(args.file, "rb") as handle:
        values.frombytes(handle.read())
    if len(values) % 2:
        values.pop()
    samples = len(values) // 2
    power = 0.0
    peak_amplitude = 0.0
    for index in range(samples):
        i_value = values[2 * index] / 127.0
        q_value = values[2 * index + 1] / 127.0
        sample_power = i_value * i_value + q_value * q_value
        power += sample_power
        peak_amplitude = max(peak_amplitude, math.sqrt(sample_power))
    if samples:
        power /= samples
    rms = math.sqrt(power)
    rms_dbfs = 10.0 * math.log10(power) if power > 0.0 else float("-inf")
    duration = samples / args.sample_rate if args.sample_rate else 0.0
    print("# Informe IQ")
    print()
    print(f"- Archivo: `{args.file}`")
    print(f"- Muestras: {samples}")
    print(f"- Duración: {duration:.6f} s")
    print(f"- Frecuencia de muestreo: {args.sample_rate:.0f} Hz")
    print(f"- Frecuencia central: {args.center_freq / 1e6:.6f} MHz")
    print(f"- RMS: {rms:.6f} ({rms_dbfs:.2f} dBFS)")
    print(f"- Amplitud máxima: {peak_amplitude:.6f}")
    print()
    print("## Picos espectrales (FFT con ventana Hann)")
    print()
    fft_size = min(args.fft_size, 1 << (samples.bit_length() - 1)) if samples >= 8 else 0
    if not fft_size:
        print("Captura demasiado corta para el análisis espectral (mínimo 8 muestras).")
        return
    block = [complex(values[2 * index] / 127.0, values[2 * index + 1] / 127.0) for index in range(fft_size)]
    mean = sum(block) / fft_size
    windowed = []
    window_sum = 0.0
    for index, sample in enumerate(block):
        window = 0.5 - 0.5 * math.cos(2.0 * math.pi * index / (fft_size - 1))
        window_sum += window
        windowed.append((sample - mean) * window)
    spectrum = fft(windowed)
    peaks = detect_peaks(spectrum, window_sum, args.peaks)
    print(f"FFT de {fft_size} puntos sobre las primeras {fft_size} muestras, resolución {args.sample_rate / fft_size:.2f} Hz/bin, continua eliminada.")
    print()
    if not peaks:
        print("Sin picos detectables.")
        return
    print("| # | Desplazamiento (kHz) | Frecuencia (MHz) | Nivel (dBFS) |")
    print("|---|---------------------:|-----------------:|-------------:|")
    for rank, (bin_index, level_dbfs) in enumerate(peaks, start=1):
        offset_bin = bin_index if bin_index < fft_size // 2 else bin_index - fft_size
        offset_hz = offset_bin * args.sample_rate / fft_size
        frequency_mhz = (args.center_freq + offset_hz) / 1e6
        print(f"| {rank} | {offset_hz / 1e3:+.3f} | {frequency_mhz:.6f} | {level_dbfs:.2f} |")


if __name__ == "__main__":
    main()
