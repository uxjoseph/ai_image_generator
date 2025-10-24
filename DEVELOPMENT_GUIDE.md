# AI Image Studio 개발 가이드

## CustomTkinter 호환성 가이드

### 알려진 이슈 및 해결방법

#### 1. CTkTextbox placeholder_text 오류
**문제**: `CTkTextbox`에서 `placeholder_text` 파라미터가 지원되지 않음
```python
# ❌ 작동하지 않음
textbox = customtkinter.CTkTextbox(parent, placeholder_text="placeholder")

# ✅ 올바른 방법
textbox = customtkinter.CTkTextbox(parent)
# 별도 placeholder 구현 필요
```

**해결방법**: 
- `setup_placeholder()` 메서드 사용
- 포커스 이벤트 바인딩으로 placeholder 효과 구현

#### 2. 지원되는 파라미터 확인 방법
1. CustomTkinter 공식 문서 확인
2. `SafeWidgetCreator` 클래스 사용
3. 새 위젯 추가 전 테스트 필수

### 버전 호환성

#### CustomTkinter 5.2.2
- ✅ 기본 위젯들 (CTkButton, CTkLabel, CTkFrame)
- ❌ CTkTextbox placeholder_text
- ✅ CTkComboBox, CTkProgressBar

#### 새 버전 업데이트 시 체크리스트
1. [ ] 모든 위젯 파라미터 호환성 확인
2. [ ] 앱 전체 기능 테스트
3. [ ] requirements.txt 버전 업데이트
4. [ ] 개발 가이드 문서 업데이트

### 안전한 개발 패턴

#### 1. 위젯 생성 시
```python
# SafeWidgetCreator 클래스 사용 권장
textbox = SafeWidgetCreator.create_textbox(parent, height=100)
button = SafeWidgetCreator.create_button(parent, text="버튼")
```

#### 2. 새 기능 추가 시
```python
try:
    widget = customtkinter.CTkWidget(parent, **kwargs)
except Exception as e:
    print(f"위젯 생성 오류: {e}")
    # 폴백 처리
```

#### 3. 파라미터 검증
```python
def validate_widget_params(widget_class, **kwargs):
    """위젯 파라미터 사전 검증"""
    # 구현 필요
    pass
```

## 에러 방지 체크리스트

### 새 기능 개발 시
- [ ] CustomTkinter 공식 문서 확인
- [ ] 파라미터 호환성 테스트
- [ ] 에러 핸들링 추가
- [ ] 버전 호환성 체크

### 코드 리뷰 시
- [ ] 지원되지 않는 파라미터 사용 여부
- [ ] try-catch 블록 적절성
- [ ] 폴백 메커니즘 존재 여부

### 배포 전
- [ ] 전체 기능 테스트
- [ ] 다양한 환경에서 테스트
- [ ] 에러 로그 확인

## 문제 해결 가이드

### 위젯 파라미터 오류 발생 시
1. 공식 문서에서 지원 파라미터 확인
2. 해당 파라미터 제거 또는 대체 방법 구현
3. SafeWidgetCreator 클래스에 안전 로직 추가
4. 개발 가이드 문서 업데이트

### 새 CustomTkinter 버전 적용 시
1. 테스트 환경에서 먼저 적용
2. 모든 기능 정상 작동 확인
3. 문제 발견 시 버전 롤백 또는 코드 수정
4. requirements.txt 업데이트

## 연락처
개발 관련 문의사항이 있으시면 프로젝트 관리자에게 연락주세요.
