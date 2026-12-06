#!/usr/bin/env python3
"""Stage 1B (Pre-Render): Word-Level ASR + F0 Voice Gender + MFCC Speaker Timbre + Visual Mouth Mapper.

Runs BEFORE shot generation so we NEVER do double work:
1. Transcribes exact word timestamps via GPU Whisper (openai_whisper-large-v3-turbo).
2. Extracts F0 fundamental frequency (Hz -> male / female / child voice gender) on every spoken phrase.
3. Extracts clean reference voice prints (references/voices/voice_<char_id>.wav) from solo character shots
   and computes MFCC cosine similarity to disambiguate who is speaking in 2-actor / 3-actor shots!
4. Separates on_screen_speech from off_screen_voice (phone listener, background TV, song vocals, voiceover)
   and no_speech_ambient, writing exact speaker bindings into shot_list.json.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path

OFFSCREEN_KEYWORDS = (
    "słucha", "listening", "telefon", "phone", "telewizor", "tv ", "zza kadru",
    "voiceover", "milcz", "silent", "śpi", "sleep", "płacze", "prysznic", "plecami",
)


def ffmpeg(*args) -> None:
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


def run_gpu_whisper_and_f0(wav_path: Path, shots: list[dict], vdir: Path) -> dict:
    """Run word-level Whisper + F0 pitch + solo voice-print MFCC matching inside ComfyUI container."""
    comfy_tmp = Path(os.environ.get("COMFY_TMP_DIR", "./comfyui/temp"))
    comfy_in = Path(os.environ.get("COMFY_INPUT_DIR", "./comfyui/input"))
    container = os.environ.get("COMFY_CONTAINER", "docker-comfyUI")
    if not (comfy_tmp.exists() and shutil.which("docker")):
        return {"words": [], "shot_acoustics": {}}

    tmp_wav = comfy_tmp / f"pre_asr_{wav_path.stat().st_ino}.wav"
    tmp_shots = comfy_tmp / f"pre_shots_{wav_path.stat().st_ino}.json"
    tmp_out = comfy_tmp / f"pre_out_{wav_path.stat().st_ino}.json"
    tmp_script = comfy_tmp / f"pre_run_{wav_path.stat().st_ino}.py"
    shutil.copy2(wav_path, tmp_wav)
    tmp_shots.write_text(json.dumps(shots))

    script = f'''
import json, librosa, numpy as np, torch
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor, pipeline

wav, sr = librosa.load("/comfy-tmp/{tmp_wav.name}", sr=16000, mono=True)
shots = json.loads(open("/comfy-tmp/{tmp_shots.name}").read())

m_id = "/opt/ComfyUI/models/audio_encoders/openai_whisper-large-v3-turbo"
dev = "cuda:0" if torch.cuda.is_available() else "cpu"
dt = torch.float16 if dev != "cpu" else torch.float32
m = AutoModelForSpeechSeq2Seq.from_pretrained(m_id, dtype=dt, low_cpu_mem_usage=True).to(dev).eval()
p = AutoProcessor.from_pretrained(m_id)
asr = pipeline("automatic-speech-recognition", model=m, tokenizer=p.tokenizer, feature_extractor=p.feature_extractor, dtype=dt, device=dev)

words = []
win, step = 28 * sr, 26 * sr
for st_i in range(0, len(wav), step):
    ch = wav[st_i : st_i + win]
    if len(ch) < 4000:
        break
    off = st_i / sr
    res = asr({{"raw": ch, "sampling_rate": 16000}}, return_timestamps="word", generate_kwargs={{"language": "en"}})
    for c in res.get("chunks", []):
        w0 = round(off + (c["timestamp"][0] or 0.0), 2)
        w1 = round(off + (c["timestamp"][1] or 0.0), 2)
        if w1 > w0 and c["text"].strip():
            words.append({{"start": w0, "end": w1, "word": c["text"].strip()}})

# Build solo voice MFCC & F0 profiles per character from single-character shots with speech
solo_mfcc = {{}}
solo_f0 = {{}}
solo_span = {{}}
for sh in shots:
    chars = sh.get("characters", [])
    if len(chars) != 1:
        continue
    cid = chars[0]
    s0, s1 = sh["start_time"], sh["end_time"]
    w_in = [w for w in words if w["end"] > s0 + 0.1 and w["start"] < s1 - 0.1]
    if len(w_in) < 3 or (s1 - s0) < 0.8:
        continue
    seg = wav[int(s0 * sr) : int(s1 * sr)]
    f0, _, _ = librosa.pyin(seg, fmin=75, fmax=400, sr=16000)
    val = f0[~np.isnan(f0)]
    if len(val) >= 4 and (cid not in solo_span or (s1 - s0) > (solo_span[cid][1] - solo_span[cid][0])):
        solo_span[cid] = [s0, s1]
        solo_f0[cid] = round(float(np.median(val)), 1)
        solo_mfcc[cid] = np.mean(librosa.feature.mfcc(y=seg, sr=16000, n_mfcc=20)[1:], axis=1)

shot_acoustics = {{}}
for sh in shots:
    sid = sh["shot_id"]
    s0, s1 = sh["start_time"], sh["end_time"]
    seg = wav[int(s0 * sr) : max(int(s0 * sr) + 800, int(s1 * sr))]
    f0, _, _ = librosa.pyin(seg, fmin=75, fmax=400, sr=16000)
    val = f0[~np.isnan(f0)]
    med_f0 = round(float(np.median(val)), 1) if len(val) >= 3 else 0.0
    gender = "male" if (75 <= med_f0 < 170) else ("female" if 170 <= med_f0 <= 275 else ("child" if med_f0 > 275 else "none"))
    best_char = None
    if len(seg) >= 1024 and len(val) >= 3 and sh.get("characters"):
        mf = np.mean(librosa.feature.mfcc(y=seg, sr=16000, n_mfcc=20)[1:], axis=1)
        sims = {{}}
        for c in sh["characters"]:
            if c in solo_mfcc:
                v1, v2 = mf, solo_mfcc[c]
                sims[c] = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-8))
        if sims:
            best_char = max(sims, key=sims.get)
    shot_acoustics[sid] = {{"f0_hz": med_f0, "gender": gender, "mfcc_best_speaker": best_char}}

open("/comfy-tmp/{tmp_out.name}", "w").write(json.dumps({{"words": words, "solo_spans": solo_span, "solo_f0": solo_f0, "shot_acoustics": shot_acoustics}}, indent=2))
'''
    tmp_script.write_text(script)
    subprocess.run(["docker", "exec", "-e", "OPENBLAS_NUM_THREADS=1", container, "python3", f"/comfy-tmp/{tmp_script.name}"], check=True)
    data = json.loads(tmp_out.read_text())
    for p in (tmp_wav, tmp_shots, tmp_out, tmp_script):
        p.unlink(missing_ok=True)

    # Export clean 32kHz voice reference WAVs for AudioVAE speaker conditioning!
    vdir.mkdir(parents=True, exist_ok=True)
    voice_files = {}
    for cid, (t0, t1) in data.get("solo_spans", {}).items():
        vdst = vdir / f"voice_{cid}.wav"
        ffmpeg("-ss", f"{t0:.4f}", "-to", f"{min(t0 + 4.0, t1):.4f}", "-i", wav_path, "-af", "highpass=f=95,lowpass=f=7200,dynaudnorm=f=75:g=15", "-ac", "2", "-ar", "32000", vdst)
        if comfy_in.exists():
            cname = f"{vdir.parents[1].name}_voice_{cid}.wav"
            shutil.copy2(vdst, comfy_in / cname)
            voice_files[cid] = cname
    data["voice_files"] = voice_files
    return data


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workdir", required=True)
    args = parser.parse_args()

    wd = Path(args.workdir)
    sl_path = wd / "shot_list.json"
    sl = json.loads(sl_path.read_text())
    wav_path = wd / "audio/original_audio.wav"
    vdir = wd / "references/voices"

    asr_data = run_gpu_whisper_and_f0(wav_path, sl["shots"], vdir)
    words = asr_data.get("words", [])
    ac_map = asr_data.get("shot_acoustics", {})
    voice_files = asr_data.get("voice_files", {})
    (wd / "analysis/audio_transcript.json").write_text(json.dumps(asr_data, indent=2, ensure_ascii=False) + "\n")

    counts = {"on_screen_speech": 0, "off_screen_voice": 0, "no_speech_ambient": 0}
    timeline = []

    for sh in sl["shots"]:
        sid = sh["shot_id"]
        s0, s1 = sh["start_time"], sh["end_time"]
        chars = sh.get("characters", [])
        cam_low = (sh.get("camera_action", "") + " " + sh.get("audio_context_note", "")).lower()
        w_in = [w["word"] for w in words if w["end"] > s0 + 0.08 and w["start"] < s1 - 0.08]
        spoken = " ".join(w_in).strip()
        ac = ac_map.get(sid, {"f0_hz": 0.0, "gender": "none", "mfcc_best_speaker": None})

        if not spoken:
            mode, speakers = "no_speech_ambient", []
        elif not chars or any(kw in cam_low for kw in OFFSCREEN_KEYWORDS):
            mode, speakers = "off_screen_voice", []
        else:
            mode = "on_screen_speech"
            # Pick speaker matching MFCC voice print first, else fallback to first visible character
            spk = ac.get("mfcc_best_speaker") or chars[0]
            speakers = [spk]

        sh["lip_sync_mode"] = mode
        sh["speaking_characters"] = speakers
        sh["spoken_text"] = spoken
        sh["voice_gender_detected"] = ac.get("gender", "none")
        sh["voice_f0_hz"] = ac.get("f0_hz", 0.0)
        sh["speaker_voice_refs"] = {c: voice_files[c] for c in chars if c in voice_files}
        counts[mode] += 1
        timeline.append({
            "shot_id": sid,
            "time_range": [s0, s1],
            "visible_characters": chars,
            "lip_sync_mode": mode,
            "speaking_characters": speakers,
            "voice_gender": ac.get("gender"),
            "f0_hz": ac.get("f0_hz"),
            "spoken_text": spoken,
        })

    sl_path.write_text(json.dumps(sl, indent=2, ensure_ascii=False) + "\n")
    (wd / "analysis/dialogue_lip_map.json").write_text(json.dumps({"summary": counts, "voice_files": voice_files, "timeline": timeline}, indent=2, ensure_ascii=False) + "\n")
    print(f"[PRE_RENDER_LIPSYNC_OK] words={len(words)} | voices_extracted={len(voice_files)} | summary={counts}")


if __name__ == "__main__":
    main()
