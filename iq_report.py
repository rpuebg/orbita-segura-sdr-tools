#!/usr/bin/env python3
"""Informe en Markdown de una captura IQ int8 entrelazada (solo recepción)."""

import argparse
import math
from array import array


def main():
    parser = argparse.ArgumentParser(description="Informe de una captura IQ int8 entrelazada")
    parser.add_argument("file", help="Archivo IQ (int8 entrelazado I/Q)")
    parser.add_argument("--sample-rate", type=float, required=True, help="Frecuencia de muestreo en Hz")
    parser.add_argument("--center-freq", type=float, required=True, help="Frecuencia central en Hz")
    args = parser.parse_args()
    values = array("b")
    with open(args.file, "rb") as handle:
        values.frombytes(handle.read())
    if len(values) % 2:
        values.pop()
    samples = len(values) // 2
    power = 0.0
    for index in range(samples):
        i_value = values[2 * index] / 127.0
        q_value = values[2 * index + 1] / 127.0
        power += i_value * i_value + q_value * q_value
    if samples:
        power /= samples
    rms = math.sqrt(power)
    duration = samples / args.sample_rate if args.sample_rate else 0.0
    print("# Informe IQ")
    print()
    print(f"- Archivo: `{args.file}`")
    print(f"- Muestras: {samples}")
    print(f"- Duración: {duration:.6f} s")
    print(f"- Frecuencia de muestreo: {args.sample_rate:.0f} Hz")
    print(f"- Frecuencia central: {args.center_freq / 1e6:.6f} MHz")
    print(f"- Potencia media (normalizada): {power:.6f}")
    print(f"- RMS (normalizado): {rms:.6f}")


if __name__ == "__main__":
    main()
