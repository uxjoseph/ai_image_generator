# 🛡️ AI Image Studio - 에러 방지 가이드

## 📋 개요

이 문서는 AI Image Studio 개발 및 실행 과정에서 발생할 수 있는 일반적인 에러들과 그 해결책, 그리고 예방 방법을 다룹니다.

---

## 🚨 주요 발생 에러와 해결책

### 1. urllib3.packages.six.moves 에러

#### ❌ **에러 메시지**
```bash
ModuleNotFoundError: No module named 'urllib3.packages.six.moves'
```

#### 🔍 **원인 분석**
- urllib3 버전 호환성 문제
- urllib3 2.0+ 버전에서 six 의존성 제거됨
- 가상환경 미활성화로 시스템 Python 사용

#### ✅ **해결 방법**
```bash
# 1. 가상환경 활성화 확인
source .venv/bin/activate

# 2. 호환 패키지 설치/업그레이드
pip install --upgrade urllib3 six requests

# 3. 의존성 재설치
pip install --upgrade -r requirements.txt
```

### 2. enable_model_cpu_offload 에러

#### ❌ **에러 메시지**
```bash
Failed to load model: `enable_model_cpu_offload` requires accelerator, but not found
```

#### 🔍 **원인 분석**
- Apple Silicon MPS에서 CPU 오프로딩 미지원
- accelerate 라이브러리와 MPS 호환성 문제
- 메모리 최적화 기능 설정 오류

#### ✅ **해결 방법**
```python
# MPS 환경에서는 CPU 오프로딩 제거
if self.device == "mps":
    # Apple Silicon 최적화 - MPS는 CPU 오프로딩 미지원
    self.pipeline.enable_attention_slicing()
    logger.info("MPS optimization: attention slicing enabled")
elif self.device == "cuda":
    # CUDA에서는 try-catch로 안전하게 처리
    try:
        self.pipeline.enable_model_cpu_offload()
    except Exception as e:
        logger.warning(f"CPU offload failed: {e}")
```

### 3. 검은색 이미지 생성 문제 (Apple Silicon MPS)

#### ❌ **문제 현상**
- 이미지가 생성되지만 전체가 검은색으로 나옴
- `RuntimeWarning: invalid value encountered in cast` 경고 발생
- 이미지 파일은 저장되지만 내용이 비어있음

#### 🔍 **원인 분석**
- Apple Silicon MPS에서 float16 데이터 타입 호환성 문제
- Guidance scale이 높을 때 NaN 값 발생
- MPS Generator 설정 문제

#### ✅ **해결 방법**
```python
# 1. MPS에서 float32 사용
if self.device == "mps":
    torch_dtype = torch.float32  # Apple Silicon에서 안정적
elif self.device == "cuda":
    torch_dtype = torch.float16  # CUDA에서 메모리 효율적
else:
    torch_dtype = torch.float32  # CPU에서 기본값

# 2. MPS에 최적화된 파라미터 사용
if self.device == "mps":
    steps = 25          # 더 많은 스텝으로 안정성 확보
    guidance = 6.0      # 낮은 guidance로 NaN 방지
else:
    steps = 20
    guidance = 7.5

# 3. MPS Generator 안전 설정
if self.device == "mps":
    generator = torch.Generator().manual_seed(seed)  # CPU에서 생성
else:
    generator = torch.Generator(device=self.device).manual_seed(seed)
```

#### 🚨 **CPU 폴백 옵션**
```bash
# MPS에서 문제 지속 시 CPU 모드 강제 사용
export FORCE_CPU=true
python src/main.py
```

---

### 4. 성능 최적화 (속도 향상)

#### ⚡ **빠른 이미지 생성을 위한 설정**
- 해상도: 768x768 권장 (2-3초), 512x512 최고속 (1-2초)
- Apple Silicon: 15 inference steps로 자동 최적화
- NVIDIA GPU: 18 inference steps로 자동 최적화

#### 🧹 **메모리 관리**
```python
# 각 생성 후 자동 메모리 정리
torch.mps.empty_cache()  # Apple Silicon
torch.cuda.empty_cache() # NVIDIA
gc.collect()            # Python 가비지 컬렉션
```

#### 🎛️ **파이프라인 최적화** (자동 적용됨)
- attention_slicing: 메모리 50% 절약
- vae_slicing: VAE 속도 30% 향상
- vae_tiling: 고해상도 안정성
- memory_efficient_attention: 어텐션 최적화

#### 📊 **성능 모니터링**
- Apple Silicon: 평균 2-3초 (768x768)
- NVIDIA GPU: 평균 1-2초 (768x768)
- CPU 모드: 평균 10-30초 (품질 우선)

---

## 🎯 예방 체크리스트

### 개발 환경 설정 시

- [ ] **가상환경 생성 및 활성화**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

- [ ] **Python 경로 확인**
  ```bash
  which python  # 가상환경 경로여야 함
  # 올바른 예: /path/to/project/.venv/bin/python
  # 잘못된 예: /usr/local/bin/python3
  ```

- [ ] **의존성 설치**
  ```bash
  pip install -r requirements.txt
  ```

### 앱 실행 시

- [ ] **가상환경 활성화 확인**
  ```bash
  # 터미널 프롬프트에 (.venv) 표시 확인
  (.venv) user@machine project %
  ```

- [ ] **올바른 Python 사용**
  ```bash
  # 올바른 방법
  source .venv/bin/activate && python src/main.py
  
  # 잘못된 방법
  python3 src/main.py  # 시스템 Python 사용
  ```

---

## 🔧 일반적인 Python 환경 문제들

### 1. 시스템 Python vs 가상환경 Python

#### **문제점**
- 시스템 Python 사용 시 패키지 충돌
- 권한 문제로 인한 설치 실패
- 프로젝트별 의존성 분리 불가

#### **해결책**
```bash
# 항상 가상환경 사용
source .venv/bin/activate

# Python 경로 확인
which python
```

### 2. 패키지 버전 충돌

#### **문제점**
- 서로 다른 패키지들이 요구하는 의존성 버전 충돌
- 특히 urllib3, requests, six 등 기본 패키지

#### **해결책**
```bash
# 문제가 있는 패키지 재설치
pip uninstall urllib3 six requests
pip install urllib3 six requests

# 또는 전체 의존성 재설치
pip install --upgrade --force-reinstall -r requirements.txt
```

### 3. PyTorch/AI 라이브러리 설치 문제

#### **문제점**
- Apple Silicon Mac에서 호환성 문제
- CUDA vs CPU 버전 충돌
- 메모리 부족

#### **해결책**
```bash
# Apple Silicon Mac
pip install torch torchvision torchaudio

# CUDA GPU
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# CPU only
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

---

## 📝 패키지 관리 모범 사례

### 1. requirements.txt 관리

```bash
# 현재 환경의 패키지 저장
pip freeze > requirements.txt

# 특정 버전 고정 (문제 발생 시)
echo "urllib3==2.5.0" >> requirements.txt
echo "six==1.17.0" >> requirements.txt
```

### 2. 정기적인 의존성 업데이트

```bash
# 월 1회 정도 실행
pip list --outdated  # 업데이트 가능한 패키지 확인
pip install --upgrade package_name
```

### 3. 가상환경 재생성

```bash
# 문제가 심각할 경우
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 🚀 권장 개발 워크플로우

### 1. 프로젝트 시작 시

```bash
# 1. 가상환경 생성
python3 -m venv .venv

# 2. 가상환경 활성화
source .venv/bin/activate

# 3. 의존성 설치
pip install -r requirements.txt

# 4. 개발 시작
python src/main.py
```

### 2. 매일 개발 시작 시

```bash
# 1. 가상환경 활성화 확인
source .venv/bin/activate

# 2. Python 경로 확인 (선택적)
which python

# 3. 앱 실행
python src/main.py
```

### 3. 새로운 패키지 설치 시

```bash
# 1. 가상환경에서 설치
source .venv/bin/activate
pip install new_package

# 2. requirements.txt 업데이트
pip freeze > requirements.txt

# 3. 테스트
python src/main.py
```

---

## 🔍 문제 진단 도구

### 환경 확인 스크립트

```bash
#!/bin/bash
echo "=== Python 환경 진단 ==="
echo "현재 Python: $(which python)"
echo "Python 버전: $(python --version)"
echo "가상환경 활성화: $VIRTUAL_ENV"
echo ""
echo "=== 주요 패키지 버전 ==="
pip list | grep -E "(torch|diffusers|urllib3|requests|six|customtkinter)"
```

### 빠른 테스트 명령어

```bash
# 임포트 테스트
python -c "import torch; import diffusers; import customtkinter; print('✅ 모든 패키지 임포트 성공')"

# 디바이스 확인
python -c "import torch; print(f'✅ PyTorch 디바이스: {torch.device(\"mps\" if torch.backends.mps.is_available() else \"cpu\")}')"
```

---

## 📞 추가 도움말

### 자주 묻는 질문

**Q: 가상환경을 활성화했는데도 시스템 Python을 사용하는 것 같아요.**
A: `which python` 명령어로 확인하세요. `/usr/local/bin/python3`가 나오면 가상환경이 제대로 활성화되지 않은 것입니다.

**Q: requirements.txt로 설치했는데도 에러가 나요.**
A: 패키지 버전 충돌일 가능성이 높습니다. 가상환경을 삭제하고 재생성해보세요.

**Q: Apple Silicon Mac에서 PyTorch가 느려요.**
A: MPS 활성화를 확인하세요: `torch.backends.mps.is_available()`

---

## 📅 마지막 업데이트

- **생성일**: 2024년 9월 4일
- **마지막 수정**: 2024년 9월 4일
- **다음 검토 예정**: 2024년 10월 4일

---

*이 문서는 프로젝트 진행 중 발생하는 새로운 이슈들을 기반으로 지속적으로 업데이트됩니다.*
