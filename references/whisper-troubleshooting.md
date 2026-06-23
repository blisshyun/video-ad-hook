# faster-whisper STT 트러블슈팅

`scripts/transcribe.py`(faster-whisper) 응답이 이상하거나 느릴 때만 읽으세요.

## 설치 / 실행 오류

| 증상 | 원인 | 해결 |
|---|---|---|
| `ImportError: faster_whisper` | 미설치 | `pip install faster-whisper` (또는 `pip install -r requirements.txt`) |
| `pip` 권한 오류 | 시스템 파이썬 | 가상환경 권장: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` |
| 첫 실행이 한참 멈춤 | 모델 가중치 다운로드(1회) | 정상. `medium` ~1.5GB. 끝나면 캐시되어 이후 빠름 |
| `ffmpeg not found` | ffmpeg 미설치 | (mac) `brew install ffmpeg` / (ubuntu) `sudo apt install ffmpeg` |
| `CUDA ... not available` | GPU 없음/드라이버 | `--device cpu` 로 실행(기본값). GPU 강제하지 말 것 |

## 정확도가 낮을 때

- **모델을 키운다**: `--model large-v3` (가장 정확, 대신 느리고 메모리 큼). 균형은 `medium`.
- **언어를 고정한다**: 한국어 광고인데 영어로 잘못 감지하면 `--lang ko` 명시(기본값). 다국어 섞이면 `--lang auto`.
- **브랜드명·고유명사 오류**: STT가 광고 도메인 신조어·브랜드를 자주 틀림. 핵심 후킹 멘트는 사용자에게 한 번 확인받기.
- **환각(없는 말 생성)**: 무음·BGM만 있는 구간에서 발생. `transcribe.py`는 `vad_filter=True`로 이미 완화하지만, 그래도 이상하면 오디오만 추출해 재시도.

## 속도가 느릴 때

- **CPU에서 느림**: 기본 `compute_type=int8`로 이미 최적화됨. 그래도 느리면 `--model small`로 1차 훑고 핵심만 `medium` 재추출.
- **여러 영상**: 한 번에 다 돌리지 말고 순차 처리. 모델은 첫 1회만 로드되면 이후 영상은 빠름.
- **긴 영상**: 영상째 넣지 말고 오디오만 추출 후 전달.
  ```bash
  ffmpeg -i <영상> -vn -acodec libmp3lame -ab 64k out.mp3 -y
  python3 scripts/transcribe.py out.mp3 --lang ko
  ```

## 출력 형식

`transcribe.py`는 OpenAI verbose_json과 호환되는 JSON을 만듭니다:

```json
{
  "language": "ko",
  "duration": 28.4,
  "text": "전체 트랜스크립트...",
  "segments": [
    { "start": 0.0, "end": 2.4, "text": "...", "words": [{"start":0.0,"end":0.3,"word":"이거"}] }
  ]
}
```

- 평문만 필요하면: `jq -r '.text' video_01.json`
- 0~3초 구간 멘트만: `jq '.segments[] | select(.start < 3)' video_01.json`
- 단어 단위 타임스탬프: `.segments[].words[]`
