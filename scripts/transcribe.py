#!/usr/bin/env python3
"""
transcribe.py — 로컬·무료 STT (faster-whisper)

OpenAI whisper-1 API를 대체합니다. API 키가 필요 없고, 모델은 첫 실행 때 1회 자동
다운로드되어 이후로는 완전 오프라인·무료로 동작합니다.

출력 JSON은 OpenAI verbose_json과 같은 형태(segments[].start/end/text + text)라
기존 분석 단계(jq 등)를 그대로 쓸 수 있습니다. word 단위 타임스탬프도 함께 담깁니다.

사용:
  python3 transcribe.py <영상/오디오 파일> [--out out.json] [--lang ko] [--model medium]

  --model  tiny | base | small | medium(기본) | large-v3
           가벼우면 small, 정확도 우선이면 large-v3.
  --device cpu(기본) | cuda    GPU 있으면 cuda가 훨씬 빠름.
  --lang   ko(기본). 자동 감지하려면 auto.
"""
import argparse, json, sys, os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input", help="영상 또는 오디오 파일 경로 (mp4도 그대로 가능)")
    ap.add_argument("--out", default=None, help="출력 JSON 경로 (기본: <input>.json)")
    ap.add_argument("--lang", default="ko", help="언어 코드 (ko/en/ja...), 자동감지는 auto")
    ap.add_argument("--model", default="medium",
                    help="tiny/base/small/medium/large-v3 (기본 medium)")
    ap.add_argument("--device", default="cpu", help="cpu(기본) 또는 cuda")
    args = ap.parse_args()

    if not os.path.exists(args.input):
        sys.exit(f"[transcribe] 파일을 찾을 수 없음: {args.input}")

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("[transcribe] faster-whisper 미설치. 먼저: pip install faster-whisper")

    # CPU는 int8이 빠르고 메모리도 적게 씀. GPU는 float16.
    compute_type = "int8" if args.device == "cpu" else "float16"
    print(f"[transcribe] 모델 로드: {args.model} ({args.device}/{compute_type}) "
          f"— 첫 실행이면 모델 다운로드에 시간이 걸립니다", file=sys.stderr)
    model = WhisperModel(args.model, device=args.device, compute_type=compute_type)

    language = None if args.lang == "auto" else args.lang
    segments_gen, info = model.transcribe(
        args.input,
        language=language,
        word_timestamps=True,   # 초반 3초 후킹 매핑용 단어 단위 타임스탬프
        vad_filter=True,        # 무음 구간 제거로 환각(hallucination) 감소
    )

    segments, full_text = [], []
    for seg in segments_gen:
        words = [
            {"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word}
            for w in (seg.words or [])
        ]
        segments.append({
            "id": seg.id,
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text,
            "words": words,
        })
        full_text.append(seg.text)
        print(f"[{seg.start:6.1f}s → {seg.end:6.1f}s] {seg.text}", file=sys.stderr)

    result = {
        "task": "transcribe",
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "duration": round(info.duration, 2),
        "text": "".join(full_text).strip(),
        "segments": segments,
    }

    out = args.out or (os.path.splitext(args.input)[0] + ".json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"[transcribe] 완료 → {out}  (감지 언어: {info.language}, "
          f"{info.language_probability:.0%})", file=sys.stderr)


if __name__ == "__main__":
    main()
