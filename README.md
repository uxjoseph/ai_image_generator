# AI 이미지 무제한 생성기

> macOS에서 클릭 몇 번으로 무제한 AI 이미지를 즉시 생성하고 소장하세요—속도·크레딧 제한 없이, 단 한 번의 구매로 끝!

## 🎨 주요 특징

- **완전 무제한**: 크레딧, 대기열, 추가 비용 없이 원하는 만큼 이미지 생성
- **로컬 실행**: 인터넷 연결 불필요, 개인정보 수집 없음
- **간편한 사용**: 프롬프트만 입력하면 즉시 생성
- **Stable Diffusion 3 Medium 엔진 내장**
- **Apple Silicon 최적화**: M1/M2/M3 칩의 성능을 최대한 활용

## 💻 시스템 요구사항

- macOS 12 이상
- Apple Silicon (M1/M2/M3) 또는 8GB VRAM 이상의 GPU
- 4GB 이상의 여유 디스크 공간

## 🚀 빠른 시작

1. **설치**
```bash
# 저장소 클론
git clone https://github.com/[YOUR_USERNAME]/ai-image-generator.git
cd ai-image-generator

# 가상환경 생성 및 활성화
python3 -m venv .venv
source .venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

2. **실행**
```bash
python src/main.py
```

3. **이미지 생성**
   - 프롬프트 입력
   - 해상도 및 비율 선택
   - Generate 버튼 클릭
   - 생성된 이미지 저장

## 📖 상세 가이드

자세한 사용 방법은 다음 문서를 참고하세요:
- [USER_GUIDE.md](USER_GUIDE.md) - 사용자 가이드
- [DEVELOPMENT_GUIDE.md](DEVELOPMENT_GUIDE.md) - 개발 가이드
- [prd.md](prd.md) - 제품 요구사항 문서

## 🎯 주요 기능

### MVP 기능
- ✅ 간단한 프롬프트 입력 인터페이스
- ✅ Stable Diffusion 3 Medium 엔진
- ✅ 다양한 해상도 및 비율 선택 (512/768/1024, 1:1/2:3 등)
- ✅ 프롬프트 템플릿 라이브러리 (카테고리별 20개)
- ✅ 생성 결과 갤러리 및 로컬 저장
- ✅ GPU/Metal 성능 자동 감지
- ✅ 실시간 진행 상태 표시

### 향후 계획
- 🔜 다크모드 UI
- 🔜 배치 생성
- 🔜 이미지→이미지 변환 (Img2Img)
- 🔜 커스텀 모델 지원

## 📊 성능 최적화

Apple Silicon에서 Metal Performance Shaders(MPS)를 활용하여 최적화되었습니다.
자세한 내용은 [PERFORMANCE_OPTIMIZATIONS.md](PERFORMANCE_OPTIMIZATIONS.md)를 참고하세요.

## 🛡️ 라이선스

이 프로젝트는 개인적 사용 및 교육 목적으로 제공됩니다.
Stable Diffusion 3 Medium 모델의 라이선스 조건을 준수해야 합니다.

## 🤝 기여

버그 리포트와 기능 제안은 Issues에서 받습니다.

## 📧 문의

문제가 발생하거나 질문이 있으시면 Issues를 통해 문의해주세요.

---

Made with ❤️ for AI Art Enthusiasts

