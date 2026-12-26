# style-shorts
한 캐릭터를 8가지 그림체로 보여주는 9:16 쇼츠(20초) 생성기. 그림·음악 모두 코드로 만든다.

    pip install skia-python numpy opencv-python-headless   # 리눅스는 libegl1 libgl1 필요, ffmpeg 필요
    python render.py fox out      # fox cat penguin rabbit dino
    python render.py fox out ig   # 인스타 릴스판(카드 도입부, 커버 이미지 포함)

- `scenes.py` 캐릭터 장면 (움직임은 모두 2초 주기)
- `styles.py` 그림체 12종
- `music.py` 배경음악, `render.py` 편집·자막·출력 (`EP`에서 문구와 그림체 순서 변경)
- `sheet.py` 그림체 미리보기, `UPLOAD.md` 유튜브 제목·설명, `INSTAGRAM.md` 인스타 캡션
- 글꼴: Jua (`assets/Jua-LICENSE.txt`)
