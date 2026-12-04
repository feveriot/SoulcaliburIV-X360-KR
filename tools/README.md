# tools

패치 제작에 쓴 파이썬 스크립트입니다. 게임 데이터는 포함하지 않습니다.

| 파일 | 역할 |
|---|---|
| sctext.py | SC4·SC5 텍스트(`sc4-text`) 복호·암호화, 문자열 테이블 파싱 |
| xdvd.py / xpatch.py | XDVDFS(Xbox 360 ISO) 목록·파일 제자리 교체 |
| xex.py / xexpatch.py | XEX2 복호·해압 / 패치 후 재암호화 |
| cpk.py | CRI CPK(ITOC) 목록, CRILAYLA 해제 |
| glyph_inject.py | 한자 텍스처(DXT1)에 한글 글리프 주입 |
| build_text.py / make_msj.py / anis_prep.py | 번역 적용·텍스트 재조립 |
| vcdiff.py | VCDIFF(xdelta3 호환) 생성·검증 |
