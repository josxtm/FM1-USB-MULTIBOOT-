"""Read-only measurements of native integer PCM and separate calibration WAVs."""

from array import array
from hashlib import file_digest, sha256
from math import sqrt
from struct import unpack
import sys
import wave


def file_sha(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def inspect_container(path):
    """Check RIFF chunk boundaries and plain, interleaved integer PCM."""
    with path.open('rb') as stream:
        header = stream.read(12)
        if len(header) != 12 or header[:4] != b'RIFF' or header[8:] != b'WAVE':
            raise ValueError('expected RIFF/WAVE PCM container')
        end = unpack('<I', header[4:8])[0] + 8
        if end != path.stat().st_size:
            raise ValueError('truncated PCM or RIFF size mismatch')
        fmt = data_size = None
        while stream.tell() < end:
            chunk = stream.read(8)
            if len(chunk) != 8:
                raise ValueError('truncated RIFF chunk header')
            kind, size = unpack('<4sI', chunk)
            next_chunk = stream.tell() + size + size % 2
            if next_chunk > end:
                raise ValueError('RIFF chunk exceeds container')
            if kind == b'fmt ':
                if fmt is not None or size < 16:
                    raise ValueError('invalid RIFF fmt chunk')
                fmt = unpack('<HHIIHH', stream.read(16))
            if kind == b'data':
                if fmt is None or data_size is not None:
                    raise ValueError('expected one PCM data chunk after fmt')
                data_size = size
            stream.seek(next_chunk)
        if fmt is None or not data_size:
            raise ValueError('missing PCM fmt or data')
        tag, channels, rate, byte_rate, align, bits = fmt
        if (tag != 1 or channels not in (1, 2) or bits not in (16, 24, 32) or rate <= 0
                or align != channels * (bits // 8) or byte_rate != rate * align or data_size % align):
            raise ValueError('invalid or unsupported RIFF PCM geometry')
        return channels, bits // 8, rate, data_size // align


def samples(data, width):
    if width == 3:
        return [int.from_bytes(data[index:index + 3], 'little', signed=True)
                for index in range(0, len(data), 3)]
    result = array('h' if width == 2 else 'i', data)
    if sys.byteorder != 'little':
        result.byteswap()
    return result


def geometry(stream):
    channels, width, rate, frames = (stream.getnchannels(), stream.getsampwidth(),
                                     stream.getframerate(), stream.getnframes())
    if channels not in (1, 2) or width not in (2, 3, 4) or rate <= 0 or frames <= 0:
        raise ValueError('expected nonempty mono/stereo PCM16, PCM24 or PCM32 WAV')
    return channels, width, rate, frames


def compare_wav(first, second):
    hashes = [file_sha(path) for path in (first, second)]
    declared = [inspect_container(path) for path in (first, second)]
    with wave.open(str(first), 'rb') as left, wave.open(str(second), 'rb') as right:
        channels, width, rate, frames = geometry(left)
        if declared != [(channels, width, rate, frames), geometry(right)]:
            raise ValueError('decoded WAV geometry disagrees with RIFF')
        if geometry(right) != (channels, width, rate, frames):
            raise ValueError('repeat WAV geometries differ')
        pcm = [sha256(), sha256()]
        peaks = [0, 0]
        rails = [0, 0]
        first_active = [None, None]
        last_active = [None, None]
        full_scale = 1 << (width * 8 - 1)
        squared_difference = 0
        maximum_difference = 0
        remaining = frames
        while remaining:
            size = min(remaining, 65536)
            blocks = [left.readframes(size), right.readframes(size)]
            for index, block in enumerate(blocks):
                if len(block) != size * channels * width:
                    raise ValueError('truncated PCM')
                pcm[index].update(block)
            for index, (x, y) in enumerate(zip(*(samples(block, width) for block in blocks), strict=True)):
                frame = frames - remaining + index // channels
                for side, sample in enumerate((x, y)):
                    if sample:
                        if first_active[side] is None:
                            first_active[side] = frame
                        last_active[side] = frame
                peaks[0] = max(peaks[0], abs(x))
                peaks[1] = max(peaks[1], abs(y))
                rails[0] += x in (-full_scale, full_scale - 1)
                rails[1] += y in (-full_scale, full_scale - 1)
                delta = x - y
                maximum_difference = max(maximum_difference, abs(delta))
                squared_difference += delta * delta
            remaining -= size

    if hashes != [file_sha(path) for path in (first, second)]:
        raise ValueError('WAV changed during measurement')
    return {'channels': channels, 'bits': width * 8, 'sample_rate': rate, 'frames': frames,
            'repeats': [{'wav_sha256': hashes[i], 'pcm_sha256': pcm[i].hexdigest(),
                         'peak_fs': peaks[i] / full_scale, 'rail_samples': rails[i],
                         'first_active_frame': first_active[i], 'last_active_frame': last_active[i]} for i in range(2)],
            'same_wav': hashes[0] == hashes[1], 'same_pcm': pcm[0].digest() == pcm[1].digest(),
            'max_difference_fs': maximum_difference / full_scale,
            'rms_difference_fs': sqrt(squared_difference / (frames * channels)) / full_scale}


def pcm_file_facts(path):
    channels, width, rate, frames = inspect_container(path)
    digest = sha256()
    rails = 0
    full_scale = 1 << (width * 8 - 1)
    with wave.open(str(path), 'rb') as stream:
        if geometry(stream) != (channels, width, rate, frames):
            raise ValueError('decoded calibration geometry disagrees with RIFF')
        remaining = frames
        while remaining:
            count = min(65536, remaining)
            data = stream.readframes(count)
            if len(data) != count * channels * width:
                raise ValueError('truncated calibration PCM')
            digest.update(data)
            rails += sum(n in (-full_scale, full_scale - 1) for n in samples(data, width))
            remaining -= count
    return {'sample_rate_hz': rate, 'channels': channels, 'bits': width * 8,
            'frames': frames, 'encoding': 'signed_pcm_le', 'pcm_sha256': digest.hexdigest(),
            'clip_samples': rails}


def measure_markers(path, sample_rate, markers, radius, min_peak_fs):
    """Measure two unique impulse peaks in known windows of a separate calibration."""
    declared = inspect_container(path)
    with wave.open(str(path), 'rb') as stream:
        channels, width, rate, frames = geometry(stream)
        if (channels, width, rate, frames) != declared:
            raise ValueError('decoded calibration geometry disagrees with RIFF')
        if rate != sample_rate or markers[0] < radius or markers[1] + radius >= frames:
            raise ValueError('calibration rate or marker window differs')
        offsets = []
        for marker in markers:
            stream.setpos(marker - radius)
            length = 2 * radius + 1
            block = stream.readframes(length)
            if len(block) != length * channels * width:
                raise ValueError('truncated calibration PCM')
            values = samples(block, width)
            peaks = [max(abs(v) for v in values[i:i + channels])
                     for i in range(0, len(values), channels)]
            peak = max(peaks)
            if peak < min_peak_fs * (1 << (8 * width - 1)) or peaks.count(peak) != 1:
                return {'wav_sha256': file_sha(path), 'status': 'unresolved_markers'}
            offsets.append(peaks.index(peak) - radius)

    return {'wav_sha256': file_sha(path), 'status': 'measured', 'offset_frames': offsets,
            'latency_ms': 1000 * offsets[0] / sample_rate,
            'drift_frames': offsets[1] - offsets[0],
            'drift_ms': 1000 * (offsets[1] - offsets[0]) / sample_rate}


def pcm_anchor(path, first_frame, frames):
    channels, width, _, total = inspect_container(path)
    if type(first_frame) is not int or type(frames) is not int or not (
        0 <= first_frame < first_frame + frames <= total and frames <= 4096
    ):
        raise ValueError('invalid audio anchor window')
    with wave.open(str(path), 'rb') as stream:
        stream.setpos(first_frame)
        data = stream.readframes(frames)
    if len(data) != frames * channels * width or not any(data):
        raise ValueError('missing or silent audio anchor')
    return sha256(data).hexdigest()


def active_between(path, start, end):
    """Test digital silence only inside the requested frame range."""
    with wave.open(str(path), 'rb') as stream:
        stream.setpos(start)
        remaining = end - start
        frame_bytes = stream.getsampwidth() * stream.getnchannels()
        while remaining:
            count = min(remaining, 65536)
            chunk = stream.readframes(count)
            if len(chunk) != count * frame_bytes:
                raise ValueError('truncated PCM in musical window')
            if any(chunk):
                return True
            remaining -= count
    return False
