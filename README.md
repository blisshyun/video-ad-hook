# video-ad-hook 🎬

**영상 광고 소재(.mp4)의 "첫 3초 후킹"을 자동 분석하는 Claude Code 스킬.**

Meta(페이스북·인스타·릴스)·틱톡·유튜브쇼츠 영상 광고를 받으면, 프레임과 음성을
쪼개서 **무엇이 사람을 3초 안에 멈춰 세웠는지**를 분석하고, 성과 수치(hook_rate /
hold_rate)와 매칭해 상·하위 소재의 차이를 리포트로 만들어 줍니다.

> 💸 **STT는 로컬·무료(faster-whisper).** OpenAI API 키가 필요 없습니다. 모델은 첫
> 실행 때 1회 자동 다운로드되고, 이후로는 완전 오프라인으로 동작합니다.

## 무엇을 하나

1. **시각** — `ffmpeg`으로 2초 간격(초반 3초는 0.5초 간격) 프레임 추출 → 비전 분석
2. **음성** — `faster-whisper`로 멘트를 타임스탬프와 함께 텍스트화
3. **매핑** — 초반 3초의 "멘트 × 장면 × 자막"을 묶음
4. **분류** — 후킹 패턴 5종 라벨링: 질문 / 공감 / 충격 / 혜택 / 사회적증거
5. **리포트** — hook_rate·hold_rate와 매칭해 상·하위 그룹 차이 + 다음 제작 가설

## 설치

이 스킬은 [Claude Code](https://claude.com/claude-code)용입니다.

```bash
# 1) 스킬 폴더로 클론 (또는 다운로드 후 복사)
git clone https://github.com/<your-account>/video-ad-hook.git \
  ~/.claude/skills/video-ad-hook

# 2) 의존성 설치
cd ~/.claude/skills/video-ad-hook
pip install -r requirements.txt        # faster-whisper

# 3) ffmpeg 확인 (없으면 설치)
ffmpeg -version || brew install ffmpeg  # macOS
#                || sudo apt install ffmpeg  # Ubuntu/Debian
```

설치 후 Claude Code에서 `/video-ad-hook` 로 호출하거나, 그냥 영상 + 성과 수치를
주면서 "이 영상 후킹 분석해줘" 라고 하면 자동으로 실행됩니다.

## 사용 예

```
~/Desktop/reels/ 폴더에 mp4 8개 있어. 파일명에 hook/hold 박혀 있어. 분석해줘.
```
```
~/Downloads/new_ad.mp4. hook_rate 28%, hold_rate 11%. 후킹 어떻게 잡혔는지 봐줘.
```
```
이 3개가 잘된 영상, 저 3개가 안된 영상. 첫 3초 차이 봐줘.
```

## 직접 STT만 돌리기

스킬과 별개로 트랜스크립트만 뽑고 싶을 때:

```bash
python3 scripts/transcribe.py video.mp4 --lang ko --model medium --out video.json
```

| 옵션 | 설명 |
|---|---|
| `--model` | `tiny`/`base`/`small`/`medium`(기본)/`large-v3`. 정확도↑는 large-v3, 속도↑는 small |
| `--device` | `cpu`(기본) / `cuda`(GPU 있으면 훨씬 빠름) |
| `--lang` | `ko`(기본) / `en` / `ja` ... / `auto`(자동 감지) |

출력 JSON은 OpenAI `verbose_json`과 호환됩니다(`segments[].start/end/text` + word 단위).

## 요구사항

- Python 3.8+
- ffmpeg
- faster-whisper (`requirements.txt`)

## 라이선스

MIT — 자유롭게 쓰고 고치고 재배포하세요.
