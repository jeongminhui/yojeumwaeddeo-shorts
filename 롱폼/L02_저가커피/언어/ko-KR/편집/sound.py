"""Original score for '늘 마시던 걸로요'. All instruments are synthesized here."""
from pathlib import Path
from functools import lru_cache

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly

ROOT = Path(__file__).resolve().parents[1]
RATE = 24000
BPM = 99
BEAT = 60 / BPM


def rms(x):
    return np.sqrt(np.mean(x*x) + 1e-12)


def note(key):
    return 440 * 2**((key-69)/12)


@lru_cache(None)
def keys(key, kind):
    hz = note(key)
    t = np.arange(RATE * 2) / RATE
    angle = np.pi*2 * hz * t
    if kind == 'bass':
        tone = np.sin(angle+.15*np.sin(angle))+.38*np.sin(2*angle)+.12*np.sin(3*angle)
        env = (1-np.exp(-t*145))*np.exp(-4.9*t)
    elif kind == 'bell':
        tone = np.sin(angle)+.24*np.sin(2.002*angle)*np.exp(-7*t)
        env = (1-np.exp(-t*300))*np.exp(-5*t)
    else:
        tone = np.sin(angle+.82*np.exp(-9*t)*np.sin(2*angle))
        tone += .48*np.sin(angle*1.003)+.12*np.sin(angle*2)*np.exp(-7*t)
        env = (1-np.exp(-t*91))*np.exp(-3.05*t)
    return (tone * env).astype('float32')


def percussion(seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(RATE*.28)) / RATE
    noise = rng.normal(size=len(t))
    hat = sosfilt(butter(2, 5800, 'highpass', fs=RATE, output='sos'), noise)
    hat *= np.exp(-t*60)
    kick = np.sin(2*np.pi*(55*t-1.75*np.exp(-50*t))) * np.exp(-t*21)
    rim = (np.sin(2*np.pi*479*t) + .42*noise)*np.exp(-t*64)
    return kick, hat, rim


def put(track, second, sound, loudness, pan=0):
    start = round(second*RATE)
    n = min(len(track)-start,len(sound))
    if n <= 0:
        return
    track[start:start+n,0] += sound[:n]*loudness*(1-pan)
    track[start:start+n,1] += sound[:n]*loudness*(1+pan)


def score(seconds, cues):
    # A relaxed two-bar pulse, a sparse middle section and a final open major seventh.
    chords = [(38,[53,57,60,64]),(43,[53,57,59,64]),(36,[52,55,59,62]),
              (41,[52,55,57,60]),(35,[50,53,57,62]),(40,[50,56,59,65]),
              (33,[48,52,55,59]),(45,[49,55,59,64])]
    motif = [72,69,67,64,65,68,69,73]
    kick, hat, rim = percussion(22)
    out = np.zeros((round(seconds*RATE),2), np.float32)
    for bar in range(int(seconds/BEAT/4)+1):
        now = bar*BEAT*4
        if now >= cues[609]:
            break
        root, harmony = chords[bar%8]
        quiet = cues[207] <= now < cues[211] or cues[410] <= now < cues[501]
        for beat, level in [(0,.12),(1.63,.060),(2.55,.077)]:
            if quiet and beat:
                continue
            for j, pitch in enumerate(harmony):
                put(out,now+beat*BEAT+j*.012,keys(pitch,'keys'),level,(j-1.5)*.16)
        put(out,now+.014,keys(root,'bass'),.35)
        if quiet:
            continue
        put(out,now+2.05*BEAT,keys(root+7,'bass'),.22)
        if bar%4==3:
            put(out,now+3.59*BEAT,keys(chords[(bar+1)%8][0]-1,'bass'),.185)
        if bar % 8 in (0,3,6):
            for pos, pitch in [(2.07, motif[bar%8]),(2.62, motif[bar%8]+3),(3.10,motif[bar%8])]:
                put(out,now+pos*BEAT,keys(pitch,'bell'),.051,-.15)
        for j in range(4):
            put(out,now+BEAT*(j+.565),hat,.067,.25)
            if j in [1,3]:
                put(out,now+BEAT*(j+.029),rim,.078,-.18)
            else:
                put(out,now+j*BEAT,kick,.18)
    # The voice is alone for the greeting. Resolve the tune on the last word.
    for where, notes in [(611,[50,53,57,60,64]),(612,[43,53,57,59]),(613,[36,52,55,59,62,67])]:
        for j, pitch in enumerate(notes):
            put(out,cues[where]+.08*j,keys(pitch,'keys'),.19,j*.08-.19)
    for i in [105,106,109,215,217,305,306,503,606,607]:
        put(out,cues[i]+.10,keys(76 if i%2 else 79,'bell'),.23)
    delay = int(.097*RATE)
    out[delay:] += out[:-delay,::-1]*.105
    out[:4800] *= np.linspace(0,1,4800)[:,None]
    out[-RATE:] *= np.linspace(1,0,RATE)[:,None]
    return out


def make_mix(timeline, dest):
    seconds = timeline['duration']
    cues = {x['id']:x['start'] for x in timeline['cues']}
    bed = score(seconds,cues)
    bed *= .0115 / rms(bed)
    voice = np.zeros(len(bed),dtype='float32')
    for ch in timeline['chapters']:
        sr, samples = wavfile.read(ROOT / '내레이션' / ch['file'])
        samples = samples.astype('float32') / 32768
        if sr != RATE:
            samples = resample_poly(samples,RATE,sr)
        # The raw recording keeps its rhythm. Only trim the leading and trailing room tone.
        start = round(ch['time']*RATE)
        take = samples[round(ch['in']*RATE):round(ch['out']*RATE)]
        take = sosfilt(butter(2,72,'highpass',fs=RATE,output='sos'),take)
        take = np.tanh(take * (.139/rms(take)))
        take[:220] *= np.linspace(0,1,220)
        take[-340:] *= np.linspace(1,0,340)
        voice[start:start+len(take)] = take
    mix = voice[:,None]+bed
    mix *= min(.935/np.max(np.abs(mix)),1.)
    wavfile.write(dest,RATE,(mix*32767).astype('int16'))
