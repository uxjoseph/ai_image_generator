#!/usr/bin/env python3
"""
Apple Silicon MPS 호환성 테스트 스크립트
"""
import torch
import os

def test_mps_availability():
    """MPS 사용 가능성 테스트"""
    print("=== Apple Silicon MPS 테스트 ===")
    
    # PyTorch 버전 확인
    print(f"PyTorch 버전: {torch.__version__}")
    
    # MPS 사용 가능 여부
    if hasattr(torch.backends, 'mps'):
        mps_available = torch.backends.mps.is_available()
        print(f"MPS 사용 가능: {mps_available}")
        
        if mps_available:
            print("✅ Apple Silicon Metal 가속 지원됨")
            
            # 간단한 텐서 테스트
            try:
                device = torch.device("mps")
                x = torch.randn(3, 3, device=device)
                y = torch.randn(3, 3, device=device)
                z = torch.mm(x, y)
                print(f"✅ MPS 텐서 연산 테스트 성공: {z.shape}")
            except Exception as e:
                print(f"❌ MPS 텐서 연산 테스트 실패: {e}")
                
            # float16 vs float32 테스트
            try:
                x_f16 = torch.randn(10, 10, device=device, dtype=torch.float16)
                x_f32 = torch.randn(10, 10, device=device, dtype=torch.float32)
                print(f"✅ float16 지원: {x_f16.dtype}")
                print(f"✅ float32 지원: {x_f32.dtype}")
            except Exception as e:
                print(f"❌ 데이터 타입 테스트 실패: {e}")
                
        else:
            print("❌ MPS 사용 불가능 - CPU 모드 권장")
    else:
        print("❌ 이 PyTorch 버전은 MPS를 지원하지 않습니다")

def show_recommendations():
    """추천 설정 출력"""
    print("\n=== 추천 설정 ===")
    print("1. MPS에서 이미지가 검은색으로 나올 경우:")
    print("   export FORCE_CPU=true")
    print("   python src/main.py")
    print()
    print("2. 메모리 부족 시:")
    print("   - 해상도를 512x512로 낮추기")
    print("   - 다른 앱들 종료하기")
    print()
    print("3. 느린 생성 속도:")
    print("   - inference_steps를 15-20으로 설정")
    print("   - guidance_scale을 6.0-7.0으로 설정")

if __name__ == "__main__":
    test_mps_availability()
    show_recommendations()

