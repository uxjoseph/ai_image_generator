import customtkinter
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import time
from datetime import datetime
import platform
import os
import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import logging

# 시스템 외관 모드 설정
customtkinter.set_appearance_mode("light")
customtkinter.set_default_color_theme("blue")

# 모노톤 색상 팔레트 정의
class ColorPalette:
    """미니멀하고 전문적인 모노톤 색상 팔레트"""
    # Primary Colors (단일 포인트 컬러)
    PRIMARY = "#2d3748"      # 다크 그레이 - 메인 액센트
    PRIMARY_DARK = "#1a202c"  # 더 진한 그레이
    PRIMARY_LIGHT = "#4a5568" # 밝은 그레이
    
    # Accent Color (최소한의 포인트)
    ACCENT = "#4299e1"       # 차분한 블루 - 필요시에만 사용
    ACCENT_DARK = "#3182ce"
    ACCENT_LIGHT = "#63b3ed"
    
    # Status Colors (더 절제된 색상)
    SUCCESS = "#48bb78"      # 차분한 그린
    WARNING = "#ed8936"      # 차분한 오렌지  
    ERROR = "#e53e3e"        # 차분한 레드
    
    # Monochrome Grays (메인 색상 체계)
    WHITE = "#ffffff"
    GRAY_50 = "#f7fafc"      # 가장 밝은 배경
    GRAY_100 = "#edf2f7"     # 밝은 배경
    GRAY_200 = "#e2e8f0"     # 테두리
    GRAY_300 = "#cbd5e0"     # 비활성 요소
    GRAY_400 = "#a0aec0"     # 비활성 텍스트
    GRAY_500 = "#718096"     # 보조 텍스트
    GRAY_600 = "#4a5568"     # 일반 텍스트
    GRAY_700 = "#2d3748"     # 제목 텍스트
    GRAY_800 = "#1a202c"     # 강조 텍스트
    GRAY_900 = "#171923"     # 최고 대비 텍스트

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Apple Silicon 메모리 최적화 설정 (macOS에서만 적용)
if platform.system() == "Darwin":  # macOS
    os.environ["PYTORCH_MPS_HIGH_WATERMARK_RATIO"] = "0.0"
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

class StableDiffusionEngine:
    """Stable Diffusion 1.5 엔진 관리 클래스"""
    
    def __init__(self):
        self.pipeline = None
        self.device = self.detect_device()
        self.model_loaded = False
        self.model_loading = False
        logger.info(f"Stable Diffusion Engine initialized with device: {self.device}")
        
    def detect_device(self):
        """최적의 디바이스 감지"""
        # 환경 변수로 CPU 강제 설정 가능 (문제 발생 시 사용)
        force_cpu = os.getenv("FORCE_CPU", "false").lower() == "true"
        if force_cpu:
            logger.info("FORCE_CPU environment variable set, using CPU")
            return "cpu"
            
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            return "mps"  # Apple Silicon Metal
        else:
            return "cpu"
    
    def load_model(self, progress_callback=None):
        """Stable Diffusion 1.5 모델 로드"""
        if self.model_loaded or self.model_loading:
            return True
            
        self.model_loading = True
        try:
            logger.info(f"Loading Stable Diffusion 1.5 on {self.device}")
            
            if progress_callback:
                progress_callback(0.1, "모델 다운로드 중...")
            
            # Stable Diffusion 1.5 모델 로드 (안정적이고 검증된 모델)
            # MPS에서는 float16 호환성 문제로 float32 사용
            if self.device == "mps":
                torch_dtype = torch.float32  # Apple Silicon에서 안정적
            elif self.device == "cuda":
                torch_dtype = torch.float16  # CUDA에서 메모리 효율적
            else:
                torch_dtype = torch.float32  # CPU에서 기본값
                
            self.pipeline = StableDiffusionPipeline.from_pretrained(
                "runwayml/stable-diffusion-v1-5",
                torch_dtype=torch_dtype,
                safety_checker=None,  # 빠른 실행을 위해 안전 검사 비활성화
                requires_safety_checker=False
            )
            
            if progress_callback:
                progress_callback(0.7, "GPU로 모델 이동 중...")
            
            # 디바이스로 이동
            self.pipeline = self.pipeline.to(self.device)
            
            # 🚀 고성능 최적화 적용
            optimizations = []
            
            # 모든 디바이스에 적용 가능한 최적화
            try:
                self.pipeline.enable_attention_slicing()
                optimizations.append("attention_slicing")
            except Exception as e:
                logger.warning(f"Attention slicing failed: {e}")
            
            try:
                self.pipeline.enable_vae_slicing()
                optimizations.append("vae_slicing")
            except Exception as e:
                logger.warning(f"VAE slicing failed: {e}")
                
            try:
                self.pipeline.enable_vae_tiling()
                optimizations.append("vae_tiling") 
            except Exception as e:
                logger.warning(f"VAE tiling failed: {e}")
            
            # 디바이스별 추가 최적화
            if self.device == "mps":
                # Apple Silicon 전용 최적화
                try:
                    # MPS는 memory efficient attention 일부 지원
                    self.pipeline.enable_memory_efficient_attention()
                    optimizations.append("memory_efficient_attention")
                except Exception as e:
                    logger.debug(f"MPS memory efficient attention: {e}")
                    
                logger.info(f"🍎 Apple Silicon 최적화 완료: {', '.join(optimizations)}")
                
            elif self.device == "cuda":
                # NVIDIA CUDA 최적화
                try:
                    self.pipeline.enable_memory_efficient_attention()
                    optimizations.append("memory_efficient_attention")
                    
                    if hasattr(self.pipeline, 'enable_model_cpu_offload'):
                        self.pipeline.enable_model_cpu_offload()
                        optimizations.append("cpu_offload")
                        
                    # xFormers 가속 (설치되어 있다면)
                    try:
                        self.pipeline.enable_xformers_memory_efficient_attention()
                        optimizations.append("xformers")
                    except Exception:
                        pass  # xFormers 미설치 시 무시
                        
                except Exception as e:
                    logger.warning(f"일부 CUDA 최적화 실패: {e}")
                    
                logger.info(f"⚡ CUDA 최적화 완료: {', '.join(optimizations)}")
                
            else:
                # CPU 최적화
                logger.info(f"💻 CPU 최적화 완료: {', '.join(optimizations)}")
            
            if progress_callback:
                progress_callback(1.0, "모델 로드 완료!")
            
            self.model_loaded = True
            logger.info("Stable Diffusion 1.5 loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            if progress_callback:
                progress_callback(0, f"모델 로드 실패: {str(e)}")
            return False
        finally:
            self.model_loading = False
    
    def generate_image(self, prompt, width=512, height=512, num_inference_steps=20, guidance_scale=7.5, progress_callback=None):
        """이미지 생성"""
        if not self.model_loaded:
            if not self.load_model(progress_callback):
                return None
        
        try:
            logger.info(f"Generating image with prompt: {prompt[:50]}...")
            
            if progress_callback:
                progress_callback(0.1, "이미지 생성 시작...")
            
            # 🎨 이미지 생성 - 실시간 진행률과 함께
            with torch.inference_mode():
                # MPS에서 generator를 안전하게 설정
                if self.device == "mps":
                    # Apple Silicon에서는 generator를 None으로 설정하거나 CPU에서 생성
                    generator = torch.Generator().manual_seed(int(time.time()))
                else:
                    generator = torch.Generator(device=self.device).manual_seed(int(time.time()))
                
                # 실시간 진행률 콜백 함수
                def diffusion_progress_callback(step, timestep, latents):
                    if progress_callback and num_inference_steps > 0:
                        # 0.1 ~ 0.9 범위에서 진행률 표시 (전체 단계의 80%)
                        progress = 0.1 + (step / num_inference_steps) * 0.8
                        message = f"생성 중... ({step+1}/{num_inference_steps} 스텝)"
                        progress_callback(progress, message)
                
                result = self.pipeline(
                    prompt=prompt,
                    width=width,
                    height=height,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    generator=generator,
                    callback=diffusion_progress_callback,
                    callback_steps=1  # 매 스텝마다 콜백 호출
                )
            
            if progress_callback:
                progress_callback(1.0, "이미지 생성 완료!")
            
            # 🧹 적극적인 메모리 정리 (성능 향상)
            if progress_callback:
                progress_callback(0.95, "메모리 정리 중...")
                
            if self.device == "mps":
                # Apple Silicon 메모리 정리
                torch.mps.empty_cache()
                torch.mps.synchronize()  # 동기화로 완전 정리
            elif self.device == "cuda":
                # NVIDIA GPU 메모리 정리  
                torch.cuda.empty_cache()
                torch.cuda.synchronize()
            
            # 가비지 컬렉션 수동 실행
            import gc
            gc.collect()
            
            return result.images[0]
            
        except Exception as e:
            logger.error(f"Failed to generate image: {str(e)}")
            # 에러 발생 시에도 메모리 정리
            if self.device == "mps":
                torch.mps.empty_cache()
            elif self.device == "cuda":
                torch.cuda.empty_cache()
            if progress_callback:
                progress_callback(0, f"이미지 생성 실패: {str(e)}")
            return None
    
    def save_image(self, image, filename):
        """이미지 저장"""
        try:
            # 저장 디렉토리 생성
            save_dir = os.path.expanduser("~/Desktop/AI_Generated_Images")
            os.makedirs(save_dir, exist_ok=True)
            
            # 파일 경로 생성
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if not filename.endswith('.png'):
                filename = f"{filename}_{timestamp}.png"
            else:
                filename = f"{filename.replace('.png', '')}_{timestamp}.png"
            
            filepath = os.path.join(save_dir, filename)
            
            # 이미지 저장
            image.save(filepath, "PNG")
            logger.info(f"Image saved to: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Failed to save image: {str(e)}")
            return None

# CustomTkinter 버전 호환성 체크
def validate_customtkinter_params():
    """CustomTkinter 파라미터 검증 및 호환성 체크"""
    try:
        # CustomTkinter 버전 정보 출력 (디버깅용)
        print(f"CustomTkinter 버전: {customtkinter.__version__}")
        return True
    except Exception as e:
        print(f"CustomTkinter 호환성 경고: {e}")
        return False

# 초기 호환성 체크
validate_customtkinter_params()

class SafeWidgetCreator:
    """CustomTkinter 위젯 안전 생성 헬퍼 클래스"""
    
    @staticmethod
    def create_textbox(parent, **kwargs):
        """안전한 CTkTextbox 생성"""
        # 지원되지 않는 파라미터 제거
        safe_kwargs = kwargs.copy()
        safe_kwargs.pop('placeholder_text', None)  # placeholder_text 제거
        
        try:
            return customtkinter.CTkTextbox(parent, **safe_kwargs)
        except Exception as e:
            print(f"CTkTextbox 생성 오류: {e}")
            # 기본 파라미터로 재시도
            return customtkinter.CTkTextbox(parent, height=100)
    
    @staticmethod
    def create_button(parent, **kwargs):
        """안전한 CTkButton 생성"""
        try:
            return customtkinter.CTkButton(parent, **kwargs)
        except Exception as e:
            print(f"CTkButton 생성 오류: {e}")
            # 기본 파라미터로 재시도
            return customtkinter.CTkButton(parent, text=kwargs.get('text', 'Button'))
    
    @staticmethod
    def create_label(parent, **kwargs):
        """안전한 CTkLabel 생성"""
        try:
            return customtkinter.CTkLabel(parent, **kwargs)
        except Exception as e:
            print(f"CTkLabel 생성 오류: {e}")
            # 기본 파라미터로 재시도
            return customtkinter.CTkLabel(parent, text=kwargs.get('text', 'Label'))

class AIImageStudio(customtkinter.CTk):
    """
    AI Image Studio 메인 애플리케이션 클래스
    
    CustomTkinter 위젯 사용 가이드라인:
    1. 새로운 위젯 추가 시 항상 공식 문서 확인
    2. placeholder_text는 CTkTextbox에서 지원되지 않음
    3. 복잡한 위젯은 SafeWidgetCreator 클래스 사용 권장
    4. 버전 호환성 문제 발생 시 requirements.txt 확인
    """
    
    def __init__(self):
        super().__init__()
        
        # 윈도우 설정
        self.title("AI Image Studio - 로컬 무제한 이미지 생성")
        self.geometry("1200x800")
        self.minsize(900, 600)
        
        # 변수 초기화
        self.generated_images = []
        self.is_generating = False
        self.image_count = 0
        
        # Stable Diffusion 엔진 초기화
        self.sd_engine = StableDiffusionEngine()
        
        # 빠른 시작 프롬프트 템플릿
        self.quick_prompts = [
            "산 위의 아름다운 일몰, 유화 스타일",
            "왕관을 쓴 고양이 초상화, 디지털 아트", 
            "미래형 도시 스카이라인, 사이버펑크",
            "벚꽃의 수채화",
            "추상적 기하학적 예술, 생생한 색상",
            "빈티지 커피숍 인테리어, 따뜻한 조명"
        ]
        
        # 시스템 정보 감지
        self.system_info = self.detect_system_info()
        
        # UI 구성
        self.setup_ui()
        
    def detect_system_info(self):
        """시스템 정보 감지"""
        try:
            device = self.sd_engine.device
            processor = platform.processor()
            
            if device == "mps":
                # Apple Silicon 최적화 정보 표시
                gpu_info = "🍎 Apple Silicon • MPS 가속"
            elif device == "cuda":
                try:
                    import torch
                    if torch.cuda.is_available():
                        gpu_name = torch.cuda.get_device_name(0)[:15]  # 이름 제한
                        gpu_info = f"⚡ {gpu_name} • CUDA 가속"
                    else:
                        gpu_info = "⚡ NVIDIA GPU • CUDA 가속"
                except:
                    gpu_info = "⚡ NVIDIA GPU • CUDA 가속"
            else:
                gpu_info = "💻 CPU 모드"
                
            # 모델 로드 상태에 따른 상태 표시
            if self.sd_engine.model_loaded:
                if device == "mps":
                    status = "🚀 고속 생성 모드"
                elif device == "cuda":
                    status = "⚡ 초고속 생성 모드"
                else:
                    status = "💻 생성 모드"
            elif self.sd_engine.model_loading:
                status = "모델 로딩 중..."
            else:
                status = "모델 대기 중"
                
            return {"gpu_info": gpu_info, "status": status, "avg_time": "계산 중"}
        except:
            return {"gpu_info": "시스템 감지 중...", "status": "대기 중", "avg_time": "계산 중"}
    
    def setup_ui(self):
        """UI 구성 - 현대적인 디자인"""
        # 배경 설정
        self.configure(fg_color=ColorPalette.GRAY_50)
        
        # 메인 스크롤 영역 (개선된 스타일)
        self.main_scrollable = customtkinter.CTkScrollableFrame(
            self,
            fg_color=ColorPalette.GRAY_50,
            corner_radius=0
        )
        self.main_scrollable.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.create_header()
        self.create_generator_section()
        self.create_results_section()
        self.create_empty_state()
        self.update_ui_state()
    
    def create_header(self):
        """헤더 생성 - 미니멀 모노톤 디자인"""
        header_frame = customtkinter.CTkFrame(
            self.main_scrollable,
            fg_color=ColorPalette.WHITE,
            corner_radius=8,
            height=70,
            border_width=1,
            border_color=ColorPalette.GRAY_200
        )
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # 제목 영역 (심플하게)
        title_container = customtkinter.CTkFrame(header_frame, fg_color="transparent")
        title_container.pack(side="left", fill="y", padx=20, pady=16)
        
        # 제목 (아이콘 제거하고 텍스트만)
        title_label = customtkinter.CTkLabel(
            title_container,
            text="AI Image Studio", 
            font=customtkinter.CTkFont(size=20, weight="bold"),
            text_color=ColorPalette.GRAY_800,
            anchor="w"
        )
        title_label.pack(anchor="w")
        
        subtitle_label = customtkinter.CTkLabel(
            title_container,
            text="로컬 무제한 이미지 생성",
            font=customtkinter.CTkFont(size=11),
            text_color=ColorPalette.GRAY_500,
            anchor="w"
        )
        subtitle_label.pack(anchor="w")
        
        # 우측 버튼 영역 (심플한 버튼)
        button_container = customtkinter.CTkFrame(header_frame, fg_color="transparent")
        button_container.pack(side="right", fill="y", padx=20, pady=16)
        
        # 미니멀한 다운로드 버튼
        build_btn = customtkinter.CTkButton(
            button_container,
            text="Mac 빌드",
            width=100,
            height=30,
            font=customtkinter.CTkFont(size=12),
            fg_color=ColorPalette.GRAY_100,
            text_color=ColorPalette.GRAY_700,
            hover_color=ColorPalette.GRAY_200,
            corner_radius=6,
            border_width=1,
            border_color=ColorPalette.GRAY_300,
            command=self.show_build_info
        )
        build_btn.pack(anchor="center")
    
    def create_generator_section(self):
        """생성 섹션 생성 - 현대적인 디자인"""
        self.generator_frame = customtkinter.CTkFrame(
            self.main_scrollable,
            fg_color=ColorPalette.WHITE,
            corner_radius=20,
            border_width=1,
            border_color=ColorPalette.GRAY_200
        )
        self.generator_frame.pack(fill="x", pady=(0, 30))
        
        # 상태 정보 (심플한 텍스트로 변경)
        status_container = customtkinter.CTkFrame(self.generator_frame, fg_color="transparent")
        status_container.pack(fill="x", padx=20, pady=(20, 0))
        
        # 시스템 상태 (간단한 텍스트)
        self.status_indicator = customtkinter.CTkLabel(
            status_container,
            text=f"• {self.system_info['gpu_info']} • {self.system_info['status']}",
            font=customtkinter.CTkFont(size=12),
            text_color=ColorPalette.GRAY_600,
            anchor="w"
        )
        self.status_indicator.pack(side="left")
        
        # 통계 (간단한 텍스트)
        self.stats_label = customtkinter.CTkLabel(
            status_container,
            text=f"생성된 이미지: {self.image_count}개 | 평균 시간: {self.system_info['avg_time']}",
            font=customtkinter.CTkFont(size=12),
            text_color=ColorPalette.GRAY_600,
            anchor="e"
        )
        self.stats_label.pack(side="right")
        
        # 프롬프트 입력 영역
        input_section = customtkinter.CTkFrame(self.generator_frame, fg_color="transparent")
        input_section.pack(fill="x", padx=20, pady=(15, 0))
        
        # 프롬프트 라벨 (아이콘 제거)
        prompt_label = customtkinter.CTkLabel(
            input_section,
            text="프롬프트 입력",
            font=customtkinter.CTkFont(size=14, weight="bold"),
            text_color=ColorPalette.GRAY_700,
            anchor="w"
        )
        prompt_label.pack(fill="x", pady=(0, 8))
        
        # 프롬프트 입력창 (심플한 디자인)
        self.prompt_textbox = customtkinter.CTkTextbox(
            input_section,
            height=80,
            font=customtkinter.CTkFont(size=13),
            fg_color=ColorPalette.WHITE,
            border_width=1,
            border_color=ColorPalette.GRAY_300,
            corner_radius=6
        )
        self.prompt_textbox.pack(fill="x", pady=(0, 15))
        
        # Placeholder 효과 구현
        self.placeholder_text = "생성하고 싶은 이미지를 설명해주세요..."
        self.setup_placeholder()
        
        # 빠른 시작 섹션
        quick_section = customtkinter.CTkFrame(input_section, fg_color="transparent")
        quick_section.pack(fill="x", pady=(0, 15))
        
        quick_label = customtkinter.CTkLabel(
            quick_section,
            text="빠른 시작",
            font=customtkinter.CTkFont(size=12, weight="bold"),
            text_color=ColorPalette.GRAY_700,
            anchor="w"
        )
        quick_label.pack(fill="x", pady=(0, 8))
        
        # 빠른 시작 버튼들
        self.create_quick_buttons(quick_section)
        
        # 설정 및 생성 버튼 영역
        controls_container = customtkinter.CTkFrame(self.generator_frame, fg_color="transparent")
        controls_container.pack(fill="x", padx=20, pady=(0, 20))
        
        # 해상도 선택 섹션
        resolution_section = customtkinter.CTkFrame(controls_container, fg_color="transparent")
        resolution_section.pack(side="left", fill="y")
        
        resolution_label = customtkinter.CTkLabel(
            resolution_section,
            text="해상도",
            font=customtkinter.CTkFont(size=12, weight="bold"),
            text_color=ColorPalette.GRAY_700
        )
        resolution_label.pack(anchor="w", pady=(0, 4))
        
        self.resolution_var = customtkinter.StringVar(value="768x768 (권장)")
        self.resolution_combo = customtkinter.CTkComboBox(
            resolution_section,
            values=["512x512 (빠름)", "768x768 (권장)", "1024x1024 (고품질)", 
                   "768x1024 (세로)", "1024x768 (가로)"],
            variable=self.resolution_var,
            width=150,
            height=32,
            font=customtkinter.CTkFont(size=11),
            fg_color=ColorPalette.WHITE,
            border_color=ColorPalette.GRAY_300,
            border_width=1,
            button_color=ColorPalette.GRAY_200,
            button_hover_color=ColorPalette.GRAY_300,
            dropdown_fg_color=ColorPalette.WHITE,
            corner_radius=6
        )
        self.resolution_combo.pack(anchor="w")
        
        # 인퍼런스 단계 조절 섹션
        inference_section = customtkinter.CTkFrame(controls_container, fg_color="transparent")
        inference_section.pack(side="left", fill="y", padx=(20, 0))
        
        inference_label = customtkinter.CTkLabel(
            inference_section,
            text="인퍼런스 단계",
            font=customtkinter.CTkFont(size=12, weight="bold"),
            text_color=ColorPalette.GRAY_700
        )
        inference_label.pack(anchor="w", pady=(0, 4))
        
        # 인퍼런스 단계 조절 프레임
        inference_control = customtkinter.CTkFrame(inference_section, fg_color="transparent")
        inference_control.pack(fill="x")
        
        # 슬라이더
        self.inference_steps_var = customtkinter.IntVar(value=20)  # 기본값 20
        self.inference_slider = customtkinter.CTkSlider(
            inference_control,
            from_=10,
            to=50,
            number_of_steps=40,
            variable=self.inference_steps_var,
            width=120,
            height=16,
            button_color=ColorPalette.GRAY_800,
            button_hover_color=ColorPalette.GRAY_700,
            progress_color=ColorPalette.GRAY_600
        )
        self.inference_slider.pack(side="top", anchor="w")
        
        # 값 표시 라벨
        self.inference_label = customtkinter.CTkLabel(
            inference_control,
            text="20 단계",
            font=customtkinter.CTkFont(size=10),
            text_color=ColorPalette.GRAY_600,
            width=60
        )
        self.inference_label.pack(side="top", anchor="w", pady=(2, 0))
        
        # 슬라이더 값 변경 콜백
        self.inference_slider.configure(command=self.on_inference_steps_change)
        
        # 생성 버튼 (심플한 디자인)
        self.generate_btn = customtkinter.CTkButton(
            controls_container,
            text="이미지 생성",
            command=self.generate_image,
            width=120,
            height=36,
            font=customtkinter.CTkFont(size=13, weight="bold"),
            fg_color=ColorPalette.GRAY_800,
            hover_color=ColorPalette.GRAY_700,
            corner_radius=6,
            border_width=0,
            text_color=ColorPalette.WHITE
        )
        self.generate_btn.pack(side="right")
        
        # 진행률 표시 (심플한 디자인)
        self.progress_frame = customtkinter.CTkFrame(
            self.generator_frame,
            fg_color=ColorPalette.WHITE,
            corner_radius=6,
            border_width=1,
            border_color=ColorPalette.GRAY_200
        )
        
        progress_content = customtkinter.CTkFrame(self.progress_frame, fg_color="transparent")
        progress_content.pack(fill="both", expand=True, padx=16, pady=12)
        
        # 프로그레스 헤더
        progress_header = customtkinter.CTkFrame(progress_content, fg_color="transparent")
        progress_header.pack(fill="x", pady=(0, 6))
        
        self.progress_label = customtkinter.CTkLabel(
            progress_header,
            text="처리 중...",
            font=customtkinter.CTkFont(size=12),
            text_color=ColorPalette.GRAY_600
        )
        self.progress_label.pack(side="left")
        
        self.progress_percent = customtkinter.CTkLabel(
            progress_header,
            text="0%",
            font=customtkinter.CTkFont(size=12),
            text_color=ColorPalette.GRAY_600
        )
        self.progress_percent.pack(side="right")
        
        # 프로그레스 바 (심플한 스타일)
        self.progress_bar = customtkinter.CTkProgressBar(
            progress_content,
            height=6,
            corner_radius=3,
            fg_color=ColorPalette.GRAY_200,
            progress_color=ColorPalette.GRAY_600
        )
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)
    
    def create_quick_buttons(self, parent):
        """빠른 시작 버튼들 생성 - 모노톤 디자인"""
        buttons_grid = customtkinter.CTkFrame(parent, fg_color="transparent")
        buttons_grid.pack(fill="x")
        
        # 3x2 그리드로 배치
        for i, prompt in enumerate(self.quick_prompts):
            row = i // 3
            col = i % 3
            
            # 행별 프레임 생성
            if col == 0:
                row_frame = customtkinter.CTkFrame(buttons_grid, fg_color="transparent")
                row_frame.pack(fill="x", pady=(0, 6) if row == 0 else (0, 0))
            
            # 현재 행의 프레임 가져오기
            current_row_frame = buttons_grid.winfo_children()[row]
            
            # 모노톤 스타일로 통일
            btn = customtkinter.CTkButton(
                current_row_frame,
                text=prompt[:20] + "..." if len(prompt) > 20 else prompt,
                command=lambda p=prompt: self.set_quick_prompt(p),
                width=160,
                height=32,
                font=customtkinter.CTkFont(size=11),
                fg_color=ColorPalette.GRAY_100,
                hover_color=ColorPalette.GRAY_200,
                corner_radius=6,
                border_width=1,
                border_color=ColorPalette.GRAY_300,
                text_color=ColorPalette.GRAY_700
            )
            btn.pack(side="left", fill="x", expand=True, padx=(0, 6) if col < 2 else (0, 0))
    
    def create_results_section(self):
        """결과 섹션 생성"""
        self.results_section = customtkinter.CTkFrame(self.main_scrollable)
        
        # 제목
        results_title = customtkinter.CTkLabel(
            self.results_section,
            text="생성된 이미지",
            font=customtkinter.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        results_title.pack(fill="x", padx=20, pady=(20, 10))
        
        # 갤러리
        self.gallery_frame = customtkinter.CTkScrollableFrame(
            self.results_section,
            height=300,
            orientation="horizontal"
        )
        self.gallery_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    
    def create_empty_state(self):
        """빈 상태 섹션 생성 - 미니멀 모노톤 디자인"""
        self.empty_state_frame = customtkinter.CTkFrame(
            self.main_scrollable,
            fg_color=ColorPalette.WHITE,
            corner_radius=8,
            border_width=1,
            border_color=ColorPalette.GRAY_200
        )
        self.empty_state_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # 컨테이너
        empty_container = customtkinter.CTkFrame(self.empty_state_frame, fg_color="transparent")
        empty_container.pack(expand=True, fill="both", padx=30, pady=50)
        
        # 심플한 아이콘
        icon_label = customtkinter.CTkLabel(
            empty_container,
            text="○",
            font=customtkinter.CTkFont(size=64),
            text_color=ColorPalette.GRAY_300
        )
        icon_label.pack(pady=(0, 20))
        
        # 제목 (심플한 크기)
        title_label = customtkinter.CTkLabel(
            empty_container,
            text="AI 이미지 생성",
            font=customtkinter.CTkFont(size=18, weight="bold"),
            text_color=ColorPalette.GRAY_700
        )
        title_label.pack(pady=(0, 12))
        
        # 설명 (간결하게)
        desc_label = customtkinter.CTkLabel(
            empty_container,
            text="위의 입력창에 원하는 이미지를 설명하거나\n빠른 시작 버튼을 클릭하세요",
            font=customtkinter.CTkFont(size=13),
            text_color=ColorPalette.GRAY_500,
            justify="center"
        )
        desc_label.pack(pady=(0, 10))
        
        # 서브 텍스트 (아이콘 제거)
        sub_desc_label = customtkinter.CTkLabel(
            empty_container,
            text="크레딧 제한 없이 무제한 사용",
            font=customtkinter.CTkFont(size=11),
            text_color=ColorPalette.GRAY_400,
            justify="center"
        )
        sub_desc_label.pack()
    
    def setup_placeholder(self):
        """Placeholder 효과 설정"""
        self.is_placeholder_active = True
        self.prompt_textbox.insert("1.0", self.placeholder_text)
        self.prompt_textbox.configure(text_color="gray")
        
        # 이벤트 바인딩
        self.prompt_textbox.bind("<FocusIn>", self.on_textbox_focus_in)
        self.prompt_textbox.bind("<FocusOut>", self.on_textbox_focus_out)
        self.prompt_textbox.bind("<Key>", self.on_textbox_key)
    
    def on_textbox_focus_in(self, event):
        """텍스트박스 포커스 인 이벤트"""
        if self.is_placeholder_active:
            self.prompt_textbox.delete("1.0", "end")
            self.prompt_textbox.configure(text_color=("black", "white"))
            self.is_placeholder_active = False
    
    def on_textbox_focus_out(self, event):
        """텍스트박스 포커스 아웃 이벤트"""
        content = self.prompt_textbox.get("1.0", "end-1c").strip()
        if not content:
            self.is_placeholder_active = True
            self.prompt_textbox.insert("1.0", self.placeholder_text)
            self.prompt_textbox.configure(text_color="gray")
    
    def on_textbox_key(self, event):
        """키 입력 이벤트"""
        if self.is_placeholder_active:
            self.prompt_textbox.delete("1.0", "end")
            self.prompt_textbox.configure(text_color=("black", "white"))
            self.is_placeholder_active = False
    
    def get_prompt_text(self):
        """프롬프트 텍스트 가져오기 (placeholder 제외)"""
        if self.is_placeholder_active:
            return ""
        return self.prompt_textbox.get("1.0", "end-1c").strip()
    
    def set_quick_prompt(self, prompt):
        """빠른 시작 프롬프트 설정"""
        if self.is_generating:
            return
        
        # Placeholder 상태 초기화
        self.prompt_textbox.delete("1.0", "end")
        self.prompt_textbox.insert("1.0", prompt)
        self.prompt_textbox.configure(text_color=("black", "white"))
        self.is_placeholder_active = False
    
    def on_inference_steps_change(self, value):
        """인퍼런스 단계 슬라이더 변경 콜백"""
        steps = int(value)
        
        # 성능 힌트 표시
        if steps <= 15:
            hint = " (빠름)"
            color = ColorPalette.GRAY_600
        elif steps <= 25:
            hint = " (권장)"  
            color = ColorPalette.GRAY_700
        else:
            hint = " (고품질)"
            color = ColorPalette.GRAY_800
            
        self.inference_label.configure(text=f"{steps} 단계{hint}", text_color=color)
    
    def generate_image(self):
        """실제 이미지 생성"""
        prompt = self.get_prompt_text()
        if not prompt or self.is_generating:
            return
        
        self.is_generating = True
        self.update_ui_state()
        
        # 해상도 파싱
        resolution_str = self.resolution_var.get()
        width, height = self.parse_resolution(resolution_str)
        
        # 백그라운드에서 실제 이미지 생성 실행
        threading.Thread(target=self.generate_image_async, args=(prompt, width, height), daemon=True).start()
    
    def parse_resolution(self, resolution_str):
        """해상도 문자열 파싱 (속도 최적화)"""
        try:
            # "768x768 (권장)" 또는 "512x512 (빠름)" -> (768, 768) 또는 (512, 512)
            resolution_part = resolution_str.split(' ')[0]
            width, height = map(int, resolution_part.split('x'))
            return width, height
        except:
            # 기본값: 빠른 속도를 위해 768x768
            logger.warning(f"해상도 파싱 실패: {resolution_str}, 기본값 768x768 사용")
            return 768, 768  # 속도 우선
    
    def generate_image_async(self, prompt, width, height):
        """비동기 이미지 생성"""
        def progress_callback(progress, message):
            """진행률 콜백"""
            percent_text = f"{int(progress * 100)}%"
            self.after(0, lambda: self.update_progress(progress, percent_text, message))
        
        try:
            # 실제 이미지 생성 (MPS 호환성을 위해 파라미터 최적화)
            # 사용자 설정값 사용 (기본값 20단계)
            steps = self.inference_steps_var.get()
            
            # 디바이스별 guidance scale 최적화
            if self.sd_engine.device == "mps":
                guidance = 5.5  # Apple Silicon에서 안정적
            elif self.sd_engine.device == "cuda":
                guidance = 7.0  # NVIDIA GPU에서 균형
            else:
                guidance = 7.5  # CPU에서 품질 우선
                
            generated_image = self.sd_engine.generate_image(
                prompt=prompt,
                width=width,
                height=height,
                num_inference_steps=steps,
                guidance_scale=guidance,
                progress_callback=progress_callback
            )
            
            if generated_image:
                # 이미지 저장
                saved_path = self.sd_engine.save_image(generated_image, f"generated_{int(time.time())}")
                
                # UI 업데이트를 메인 스레드에서 실행
                self.after(0, lambda: self.on_generation_complete(prompt, generated_image, saved_path))
            else:
                self.after(0, lambda: self.on_generation_failed("이미지 생성에 실패했습니다."))
                
        except Exception as e:
            logger.error(f"Image generation failed: {str(e)}")
            self.after(0, lambda: self.on_generation_failed(f"오류: {str(e)}"))
    
    def update_progress(self, progress, percent_text, message=None):
        """프로그레스 바와 퍼센트, 메시지 동시 업데이트"""
        self.progress_bar.set(progress)
        self.progress_percent.configure(text=percent_text)
        if message:
            self.progress_label.configure(text=message)
    
    def on_generation_complete(self, prompt, generated_image, saved_path):
        """생성 완료 처리"""
        # 새 이미지 데이터 추가
        new_image = {
            "id": f"img_{len(self.generated_images) + 1}",
            "prompt": prompt,
            "resolution": self.resolution_var.get(),
            "timestamp": datetime.now(),
            "path": saved_path,
            "pil_image": generated_image  # PIL 이미지 객체 저장
        }
        
        self.generated_images.insert(0, new_image)
        self.image_count += 1
        
        # UI 업데이트
        self.is_generating = False
        self.update_ui_state()
        self.update_gallery()
        
        # 성공 메시지
        if saved_path:
            messagebox.showinfo("생성 완료", f"이미지가 성공적으로 생성되었습니다!\n저장 위치: {saved_path}\n프롬프트: {prompt[:50]}...")
        else:
            messagebox.showinfo("생성 완료", f"이미지가 성공적으로 생성되었습니다!\n프롬프트: {prompt[:50]}...")
    
    def on_generation_failed(self, error_message):
        """생성 실패 처리"""
        self.is_generating = False
        self.update_ui_state()
        messagebox.showerror("생성 실패", error_message)
    
    def update_ui_state(self):
        """UI 상태 업데이트 - 모노톤 디자인 반영"""
        if self.is_generating:
            self.generate_btn.configure(
                text="생성 중...", 
                state="disabled",
                fg_color=ColorPalette.GRAY_400
            )
            self.progress_frame.pack(fill="x", padx=20, pady=(15, 20))
        else:
            self.generate_btn.configure(
                text="이미지 생성", 
                state="normal",
                fg_color=ColorPalette.GRAY_800
            )
            self.progress_frame.pack_forget()
            
        # 통계 업데이트 (심플한 포맷)
        self.stats_label.configure(
            text=f"생성된 이미지: {self.image_count}개 | 평균 시간: {self.system_info['avg_time']}"
        )
        
        # 결과 섹션 표시/숨김
        if self.generated_images:
            if not self.results_section.winfo_viewable():
                self.results_section.pack(fill="x", pady=(0, 20), before=self.empty_state_frame)
            self.empty_state_frame.pack_forget()
        else:
            self.results_section.pack_forget()
            self.empty_state_frame.pack(fill="both", expand=True, pady=(0, 20))
    
    def update_gallery(self):
        """갤러리 업데이트"""
        # 기존 갤러리 항목 제거
        for widget in self.gallery_frame.winfo_children():
            widget.destroy()
        
        # 새 이미지들 추가
        for i, image_data in enumerate(self.generated_images):
            self.create_image_card(image_data, i)
    
    def create_image_card(self, image_data, index):
        """이미지 카드 생성 - 실제 이미지 표시"""
        card_frame = customtkinter.CTkFrame(self.gallery_frame, width=250, height=320)
        card_frame.pack(side="left", padx=(0, 15), pady=10)
        card_frame.pack_propagate(False)
        
        # 이미지 영역
        image_frame = customtkinter.CTkFrame(card_frame, width=220, height=220)
        image_frame.pack(padx=15, pady=(15, 10))
        image_frame.pack_propagate(False)
        
        # 실제 이미지 표시
        if "pil_image" in image_data and image_data["pil_image"]:
            try:
                # PIL 이미지를 CustomTkinter에서 표시 가능한 형태로 변환
                pil_image = image_data["pil_image"]
                
                # 썸네일 생성 (220x220에 맞게 리사이즈)
                pil_image.thumbnail((220, 220), Image.Resampling.LANCZOS)
                
                # CustomTkinter 이미지로 변환
                ctk_image = customtkinter.CTkImage(
                    light_image=pil_image,
                    dark_image=pil_image,
                    size=(220, 220)
                )
                
                image_label = customtkinter.CTkLabel(
                    image_frame,
                    image=ctk_image,
                    text=""
                )
                image_label.pack(expand=True)
                
            except Exception as e:
                logger.error(f"Failed to display image: {str(e)}")
                # 오류 시 플레이스홀더
                placeholder_label = customtkinter.CTkLabel(
                    image_frame,
                    text=f"이미지 표시 오류\n{str(e)[:30]}...",
                    font=customtkinter.CTkFont(size=10),
                    justify="center"
                )
                placeholder_label.pack(expand=True)
        else:
            # 플레이스홀더
            placeholder_label = customtkinter.CTkLabel(
                image_frame,
                text=f"이미지 #{index + 1}",
                font=customtkinter.CTkFont(size=12),
                justify="center"
            )
            placeholder_label.pack(expand=True)
        
        # 정보 영역
        info_frame = customtkinter.CTkFrame(card_frame, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=(0, 10))
        
        # 해상도 배지
        resolution_label = customtkinter.CTkLabel(
            info_frame,
            text=image_data["resolution"],
            font=customtkinter.CTkFont(size=10),
            fg_color=("gray80", "gray20"),
            corner_radius=6,
            width=80,
            height=20
        )
        resolution_label.pack(anchor="w", pady=(0, 5))
        
        # 프롬프트
        prompt_text = image_data["prompt"][:40] + "..." if len(image_data["prompt"]) > 40 else image_data["prompt"]
        prompt_label = customtkinter.CTkLabel(
            info_frame,
            text=prompt_text,
            font=customtkinter.CTkFont(size=10),
            anchor="w",
            justify="left"
        )
        prompt_label.pack(fill="x", pady=(0, 10))
        
        # 버튼들
        button_frame = customtkinter.CTkFrame(info_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        save_btn = customtkinter.CTkButton(
            button_frame,
            text="저장",
            command=lambda img=image_data: self.save_image_to_custom_location(img),
            width=70,
            height=22,
            font=customtkinter.CTkFont(size=9),
            fg_color=ColorPalette.GRAY_100,
            text_color=ColorPalette.GRAY_700,
            hover_color=ColorPalette.GRAY_200,
            corner_radius=4
        )
        save_btn.pack(side="left", padx=(0, 5))
        
        copy_btn = customtkinter.CTkButton(
            button_frame,
            text="복사",
            command=lambda img=image_data: self.copy_prompt(img),
            width=70,
            height=22,
            font=customtkinter.CTkFont(size=9),
            fg_color=ColorPalette.GRAY_100,
            text_color=ColorPalette.GRAY_700,
            hover_color=ColorPalette.GRAY_200,
            corner_radius=4
        )
        copy_btn.pack(side="right")
    
    def save_image_to_custom_location(self, image_data):
        """사용자 지정 위치에 이미지 저장"""
        if "pil_image" not in image_data or not image_data["pil_image"]:
            messagebox.showerror("오류", "저장할 이미지가 없습니다.")
            return
            
        filename = f"ai_generated_{image_data['id']}.png"
        filepath = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
            initialname=filename
        )
        
        if filepath:
            try:
                image_data["pil_image"].save(filepath, "PNG")
                messagebox.showinfo("저장 완료", f"이미지가 저장되었습니다:\n{filepath}")
            except Exception as e:
                messagebox.showerror("저장 실패", f"이미지 저장에 실패했습니다:\n{str(e)}")
    
    def copy_prompt(self, image_data):
        """프롬프트 복사"""
        self.clipboard_clear()
        self.clipboard_append(image_data["prompt"])
        messagebox.showinfo("복사 완료", "프롬프트가 클립보드에 복사되었습니다.")
    
    def show_build_info(self):
        """빌드 정보 표시"""
        messagebox.showinfo(
            "Mac 빌드",
            "PyInstaller를 사용하여 독립 실행 파일을 생성합니다.\n\n"
            "터미널에서 다음 명령어를 실행하세요:\n"
            "pyinstaller --onefile --windowed --collect-all customtkinter src/main.py"
        )

if __name__ == "__main__":
    app = AIImageStudio()
    app.mainloop()
