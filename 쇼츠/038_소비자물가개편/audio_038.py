"""4A 입력 대조 전용. 승인 WAV는 읽기만 하고 음원 파일은 쓰지 않는다."""

import numpy as np
from scipy.ndimage import uniform_filter1d
from timeline import WAV, N

from tools.handdrawn_v3 import sound


def voice_pcm():
    # 035·039와 같은 -17 dBFS 기준 2:1 압축. 추가 쉼·피치·배속 변경 없음.
    samples = sound.narration(WAV, N, [])
    rms = np.sqrt(np.maximum(1e-12, uniform_filter1d(samples**2, 1440)))
    excess_db = np.maximum(0, 20 * np.log10(rms) + 17)
    gain_db = uniform_filter1d(-0.5 * excess_db, 720)
    return samples * sound.linear(gain_db)
