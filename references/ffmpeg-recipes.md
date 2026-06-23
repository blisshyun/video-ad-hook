# ffmpeg 자주 쓰는 옵션 모음 (video-test 전용)

기본 흐름은 SKILL.md에 다 있어요. 여기는 **이상한 영상**(긴 영상, 가로/세로 섞임, 코덱 이상)이 들어왔을 때만 펼쳐서 읽으세요.

## 1. 기본 프레임 추출 복습

```bash
# 2초 간격, 전체 영상
ffmpeg -i input.mp4 -vf "fps=1/2" -q:v 2 frames/frame_%04d.png -y

# 0~3초만 0.5초 간격 (= 1초에 2장 = fps=2)
ffmpeg -i input.mp4 -ss 0 -t 3 -vf "fps=2" -q:v 2 frames/hook_%04d.png -y
```

- `-q:v 2` = JPG/PNG 품질 1~31, 낮을수록 좋음. 2가 비전 분석에 충분.
- `-y` = 같은 이름 파일 있어도 덮어쓰기 (안 그러면 인터랙티브 질문 떠서 멈춤).

## 2. 영상 길이·코덱·해상도 먼저 확인

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration \
        -show_entries format=duration,size,bit_rate \
        -of json input.mp4
```

JSON으로 받아서 jq로 파싱:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 input.mp4
# → 30.024000  (초 단위)
```

## 3. 25MB 넘는 영상 → 오디오만 압축

```bash
ffmpeg -i input.mp4 -vn -acodec libmp3lame -ab 64k audio.mp3 -y
```

- `-vn` = 비디오 제외
- `-ab 64k` = 오디오 비트레이트 64kbps. 음성 인식엔 충분, 보통 5~10배 압축.

여전히 25MB 넘으면 더 낮춰: `-ab 32k` (음성만이면 OK).

## 4. 30초 넘는 영상 → 청크로 잘라서 STT 여러 번

whisper-1은 한 번에 25MB / 보통 30초 단위로 잘 동작. 1분 넘는 광고는 30초씩 자르기:

```bash
# 30초 단위로 잘라 chunk_000.mp3, chunk_001.mp3 ...
ffmpeg -i input.mp4 -vn -acodec libmp3lame -ab 64k \
       -f segment -segment_time 30 -reset_timestamps 1 \
       chunk_%03d.mp3 -y
```

이후 각 chunk를 whisper에 따로 보내고 segment 타임스탬프에 청크 오프셋(30 × 청크번호) 더해서 합치기.

## 5. 세로 영상 → 비전 분석 시 회전 잘못 잡힘 방지

iPhone으로 찍은 .mov는 메타데이터로만 회전이 표시돼서 ffmpeg이 가로로 뽑을 때가 있음. 강제로 똑바로:

```bash
ffmpeg -i input.mov -vf "transpose=cclock_flip" -q:v 2 frames/frame_%04d.png -y
```

- `transpose=1` = 시계방향 90도
- `transpose=2` = 반시계방향 90도
- `transpose=cclock_flip` = 반시계 + 좌우 반전 (세로 영상에 자주 맞음)

먼저 프레임 한 장 뽑아 보고 방향 안 맞으면 transpose 옵션 바꿔서 다시.

## 6. 첫 프레임 단독 추출 (썸네일 확인용)

```bash
ffmpeg -i input.mp4 -frames:v 1 -q:v 2 first_frame.png -y
```

## 7. 컷 전환 자동 감지 (참고용, 후킹 강도 추정에 도움)

```bash
ffmpeg -i input.mp4 -vf "select='gt(scene,0.4)',showinfo" -f null - 2>&1 \
  | grep showinfo | grep pts_time
```

- `scene` 점수 0.4 이상 = 컷 전환 발생 (0~1, 높을수록 큰 변화)
- 출력의 `pts_time:X.XX` 가 컷 시점(초)
- 첫 3초에 컷이 3번 이상이면 "빠른 컷 후킹", 0번이면 "정적 후킹" 같은 메모에 활용

## 8. 흔한 에러

- `Conversion failed!` → 입력 코덱이 깨졌거나 손상. `ffprobe`로 먼저 확인.
- `Permission denied` → 출력 폴더 권한. `mkdir -p` 먼저.
- `Stream specifier 'a' matches no streams` → 음성 트랙 없는 영상. STT 스킵.
- 첫 프레임이 새카만 PNG → 인코딩이 늦게 시작되는 영상. `-ss 0.1` 같이 살짝 미뤄서 뽑기.
