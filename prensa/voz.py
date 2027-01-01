"""Medidas físicas de la mezcla mono. Sin modelos, texto ni atribución personal."""
import numpy as np
from .flags import paso

SR = 16000


@paso
def medir(pcm):
    """F0 por autocorrelación normalizada en marcos de 50 ms, avance de 25 ms."""
    x = np.asarray(pcm, dtype=np.float64)
    if x.ndim != 1 or not 0 < x.size <= SR or not np.isfinite(x).all() or abs(x).max() > 1:
        raise ValueError("PCM inválido")
    x = x - x.mean()
    rms = np.sqrt(np.mean(x*x))
    db = round(20*np.log10(max(1e-6, float(rms))), 1)
    f0 = []
    if db > -55:
        for i in range(0, len(x)-799, 400):
            y = x[i:i+800]
            y = y - y.mean()
            if y @ y < 800 * 10**(-55/10):
                continue
            # Entre 70 y 400 Hz. Solo picos periódicos con suficiente energía.
            ac = np.correlate(y, y, "full")[799:1030]
            energia = np.r_[0., np.cumsum(y*y)]
            lag = np.arange(len(ac))
            ac /= np.sqrt(energia[len(y)-lag]*(energia[-1]-energia[lag])).clip(min=1e-12)
            candidatos = np.flatnonzero((ac[1:-1] > ac[:-2]) & (ac[1:-1] >= ac[2:])) + 1
            candidatos = candidatos[(candidatos >= 40) & (ac[candidatos] >= .65)]
            if candidatos.size:
                k = candidatos[ac[candidatos] >= .92*ac[candidatos].max()][0]
                a, b, c = ac[k-1:k+2]
                real = k + .5*(a-c)/(a-2*b+c)
                f0.append(SR/real)
    return dict(db=float(db), hz=round(float(np.median(f0)), 1) if len(f0) >= 3 else None,
                segundos=round(len(x)/SR, 4), periodicos=len(f0))
