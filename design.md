# AI Image Studio - 웹 디자인 레퍼런스

이 파일은 CustomTkinter로 구현할 AI 이미지 생성 앱의 디자인 레퍼런스입니다.

```html
<!DOCTYPE html>
<html lang="ko" class="light">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Image Studio - 로컬 무제한 이미지 생성</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            darkMode: 'class',
            theme: {
                extend: {
                    colors: {
                        background: 'var(--background)',
                        foreground: 'var(--foreground)',
                        card: 'var(--card)',
                        'card-foreground': 'var(--card-foreground)',
                        popover: 'var(--popover)',
                        'popover-foreground': 'var(--popover-foreground)',
                        primary: 'var(--primary)',
                        'primary-foreground': 'var(--primary-foreground)',
                        secondary: 'var(--secondary)',
                        'secondary-foreground': 'var(--secondary-foreground)',
                        muted: 'var(--muted)',
                        'muted-foreground': 'var(--muted-foreground)',
                        accent: 'var(--accent)',
                        'accent-foreground': 'var(--accent-foreground)',
                        destructive: 'var(--destructive)',
                        'destructive-foreground': 'var(--destructive-foreground)',
                        border: 'var(--border)',
                        input: 'var(--input)',
                        ring: 'var(--ring)',
                    },
                    borderRadius: {
                        lg: 'var(--radius)',
                        md: 'calc(var(--radius) - 2px)',
                        sm: 'calc(var(--radius) - 4px)',
                    },
                }
            }
        }
    </script>
    <style>
        :root {
            --font-size: 14px;
            --background: #ffffff;
            --foreground: oklch(0.145 0 0);
            --card: #ffffff;
            --card-foreground: oklch(0.145 0 0);
            --popover: oklch(1 0 0);
            --popover-foreground: oklch(0.145 0 0);
            --primary: #030213;
            --primary-foreground: oklch(1 0 0);
            --secondary: oklch(0.95 0.0058 264.53);
            --secondary-foreground: #030213;
            --muted: #ececf0;
            --muted-foreground: #717182;
            --accent: #e9ebef;
            --accent-foreground: #030213;
            --destructive: #d4183d;
            --destructive-foreground: #ffffff;
            --border: rgba(0, 0, 0, 0.1);
            --input: transparent;
            --input-background: #f3f3f5;
            --switch-background: #cbced4;
            --font-weight-medium: 500;
            --font-weight-normal: 400;
            --ring: oklch(0.708 0 0);
            --radius: 0.625rem;
        }

        .dark {
            --background: oklch(0.145 0 0);
            --foreground: oklch(0.985 0 0);
            --card: oklch(0.145 0 0);
            --card-foreground: oklch(0.985 0 0);
            --popover: oklch(0.145 0 0);
            --popover-foreground: oklch(0.985 0 0);
            --primary: oklch(0.985 0 0);
            --primary-foreground: oklch(0.205 0 0);
            --secondary: oklch(0.269 0 0);
            --secondary-foreground: oklch(0.985 0 0);
            --muted: oklch(0.269 0 0);
            --muted-foreground: oklch(0.708 0 0);
            --accent: oklch(0.269 0 0);
            --accent-foreground: oklch(0.985 0 0);
            --destructive: oklch(0.396 0.141 25.723);
            --destructive-foreground: oklch(0.637 0.237 25.331);
            --border: oklch(0.269 0 0);
            --input: oklch(0.269 0 0);
            --ring: oklch(0.439 0 0);
        }

        html {
            font-size: var(--font-size);
        }

        body {
            background-color: var(--background);
            color: var(--foreground);
            font-weight: var(--font-weight-normal);
            line-height: 1.5;
        }

        h1 {
            font-size: 1.5rem;
            font-weight: var(--font-weight-medium);
            line-height: 1.5;
        }

        h2 {
            font-size: 1.25rem;
            font-weight: var(--font-weight-medium);
            line-height: 1.5;
        }

        h3 {
            font-size: 1.125rem;
            font-weight: var(--font-weight-medium);
            line-height: 1.5;
        }

        label {
            font-size: 1rem;
            font-weight: var(--font-weight-medium);
            line-height: 1.5;
        }

        button {
            font-size: 1rem;
            font-weight: var(--font-weight-medium);
            line-height: 1.5;
        }

        .card {
            background-color: var(--card);
            color: var(--card-foreground);
            border: 1px solid var(--border);
            border-radius: var(--radius);
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            border-radius: calc(var(--radius) - 2px);
            font-weight: var(--font-weight-medium);
            transition: all 0.2s ease;
            cursor: pointer;
            border: none;
            outline: none;
        }

        .btn-primary {
            background-color: var(--primary);
            color: var(--primary-foreground);
            padding: 0.5rem 1rem;
            height: 2.5rem;
        }

        .btn-primary:hover {
            opacity: 0.9;
        }

        .btn-primary:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .btn-outline {
            background-color: transparent;
            border: 1px solid var(--border);
            color: var(--foreground);
            padding: 0.375rem 0.75rem;
            height: 2rem;
        }

        .btn-outline:hover {
            background-color: var(--accent);
        }

        .btn-sm {
            padding: 0.25rem 0.75rem;
            height: 1.75rem;
            font-size: 0.875rem;
        }

        .input {
            width: 100%;
            border-radius: calc(var(--radius) - 2px);
            border: 1px solid var(--border);
            background-color: var(--input-background);
            padding: 0.5rem 0.75rem;
            font-size: 1rem;
            transition: all 0.2s ease;
            outline: none;
        }

        .input:focus {
            border-color: var(--ring);
            box-shadow: 0 0 0 2px var(--ring);
        }

        .textarea {
            resize: none;
            min-height: 6rem;
        }

        .select {
            width: 100%;
            border-radius: calc(var(--radius) - 2px);
            border: 1px solid var(--border);
            background-color: var(--input-background);
            padding: 0.5rem 0.75rem;
            font-size: 1rem;
            height: 2.5rem;
            outline: none;
        }

        .progress {
            width: 100%;
            height: 0.5rem;
            background-color: var(--muted);
            border-radius: var(--radius);
            overflow: hidden;
        }

        .progress-bar {
            height: 100%;
            background-color: var(--primary);
            transition: width 0.3s ease;
        }

        .badge {
            display: inline-flex;
            align-items: center;
            border-radius: calc(var(--radius) - 4px);
            border: 1px solid var(--border);
            padding: 0.125rem 0.5rem;
            font-size: 0.75rem;
            font-weight: var(--font-weight-medium);
            background-color: var(--secondary);
            color: var(--secondary-foreground);
        }

        .icon {
            width: 1rem;
            height: 1rem;
            stroke: currentColor;
            fill: none;
            stroke-width: 2;
            stroke-linecap: round;
            stroke-linejoin: round;
        }

        .icon-sm {
            width: 0.75rem;
            height: 0.75rem;
        }

        .spinner {
            animation: spin 1s linear infinite;
        }

        @keyframes spin {
            from { transform: rotate(0deg); }
            to { transform: rotate(360deg); }
        }

        .fade-in {
            animation: fadeIn 0.3s ease-in;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .line-clamp-2 {
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
        }

        .hover-scale:hover {
            transform: scale(1.05);
            transition: transform 0.2s ease;
        }
    </style>
</head>
<body class="min-h-screen">
    <!-- Header -->
    <header class="border-b" style="border-color: var(--border);">
        <div class="max-w-4xl mx-auto px-6 py-4">
            <div class="flex items-center justify-between">
                <div class="flex items-center space-x-3">
                    <div class="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-lg flex items-center justify-center">
                        <svg class="icon text-white" viewBox="0 0 24 24">
                            <path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.582a.5.5 0 0 1 0 .962L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/>
                        </svg>
                    </div>
                    <h1>AI Image Studio</h1>
                </div>
                <button class="btn btn-outline btn-sm" onclick="window.pywebview.api.download_app()">
                    <svg class="icon icon-sm mr-2" viewBox="0 0 24 24">
                        <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                        <polyline points="7,10 12,15 17,10"/>
                        <line x1="12" x2="12" y1="15" y2="3"/>
                    </svg>
                    Mac 다운로드
                </button>
            </div>
        </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-4xl mx-auto px-6 py-8">
        <div class="space-y-8">
            <!-- Generator Section -->
            <div class="card p-6">
                <div class="space-y-6">
                    <!-- Status -->
                    <div class="flex items-center justify-between">
                        <div class="flex items-center space-x-2">
                            <div class="w-2 h-2 bg-green-500 rounded-full"></div>
                            <span class="text-sm" style="color: var(--muted-foreground);">Apple M3 Max • 준비됨</span>
                        </div>
                        <div class="flex items-center space-x-4 text-sm" style="color: var(--muted-foreground);">
                            <span>생성된 이미지: <span id="image-count">0</span></span>
                            <span>평균 시간: 2.8초</span>
                        </div>
                    </div>

                    <!-- Main Input -->
                    <div class="space-y-4">
                        <textarea 
                            id="prompt-input" 
                            class="input textarea"
                            placeholder="생성하고 싶은 이미지를 설명해주세요..."
                            rows="4"
                        ></textarea>

                        <!-- Quick Prompts -->
                        <div class="space-y-2">
                            <label class="text-sm" style="color: var(--muted-foreground);">빠른 시작</label>
                            <div class="flex flex-wrap gap-2" id="quick-prompts">
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('A beautiful sunset over mountains, oil painting style')">
                                    Beautiful sunset mountains...
                                </button>
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('Portrait of a cat wearing a crown, digital art')">
                                    Cat portrait digital art...
                                </button>
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('Futuristic city skyline, cyberpunk aesthetic')">
                                    Futuristic cyberpunk city...
                                </button>
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('Watercolor painting of cherry blossoms')">
                                    Watercolor cherry blossoms...
                                </button>
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('Abstract geometric art, vibrant colors')">
                                    Abstract geometric art...
                                </button>
                                <button class="btn btn-outline btn-sm" onclick="setQuickPrompt('Vintage coffee shop interior, warm lighting')">
                                    Vintage coffee shop...
                                </button>
                            </div>
                        </div>
                    </div>

                    <!-- Settings -->
                    <div class="flex items-center space-x-4">
                        <div class="flex-1">
                            <select id="resolution-select" class="select">
                                <option value="512x512">512x512 (1:1)</option>
                                <option value="768x768">768x768 (1:1)</option>
                                <option value="1024x1024" selected>1024x1024 (1:1)</option>
                                <option value="768x1024">768x1024 (2:3)</option>
                                <option value="1024x768">1024x768 (3:2)</option>
                            </select>
                        </div>
                        
                        <button id="generate-btn" class="btn btn-primary" onclick="generateImage()" style="padding: 0 2rem;">
                            <svg class="icon mr-2" viewBox="0 0 24 24">
                                <path d="M15 4V2a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v2"/>
                                <path d="M3 9a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
                                <path d="M3 9h18"/>
                            </svg>
                            이미지 생성
                        </button>
                    </div>

                    <!-- Progress -->
                    <div id="progress-section" class="space-y-2" style="display: none;">
                        <div class="flex items-center justify-between text-sm">
                            <span>Stable Diffusion 3 Medium 처리 중...</span>
                            <span id="progress-text">0%</span>
                        </div>
                        <div class="progress">
                            <div id="progress-bar" class="progress-bar" style="width: 0%"></div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Results Section -->
            <div id="results-section" class="space-y-4" style="display: none;">
                <h2>생성된 이미지</h2>
                <div id="image-gallery" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    <!-- 생성된 이미지들이 여기에 추가됩니다 -->
                </div>
            </div>

            <!-- Empty State -->
            <div id="empty-state" class="text-center py-12">
                <div class="w-16 h-16 mx-auto mb-4 rounded-full flex items-center justify-center" style="background-color: var(--muted);">
                    <svg class="w-8 h-8" style="color: var(--muted-foreground);" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path d="M15 4V2a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v2"/>
                        <path d="M3 9a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
                        <path d="M3 9h18"/>
                    </svg>
                </div>
                <h3 class="mb-2">AI 이미지 생성을 시작해보세요</h3>
                <p class="text-sm max-w-md mx-auto" style="color: var(--muted-foreground);">
                    위의 입력창에 원하는 이미지를 설명하거나 빠른 시작 버튼을 클릭해보세요. 
                    크레딧 제한 없이 무제한으로 생성할 수 있습니다.
                </p>
            </div>
        </div>
    </main>

    <script>
        let generatedImages = [];
        let isGenerating = false;

        function setQuickPrompt(prompt) {
            if (isGenerating) return;
            document.getElementById('prompt-input').value = prompt;
        }

        function updateImageCount() {
            document.getElementById('image-count').textContent = generatedImages.length;
        }

        function formatTimestamp(date) {
            const now = new Date();
            const diff = now.getTime() - date.getTime();
            const minutes = Math.floor(diff / (1000 * 60));
            
            if (minutes < 1) return '방금 전';
            if (minutes < 60) return `${minutes}분 전`;
            if (minutes < 1440) return `${Math.floor(minutes / 60)}시간 전`;
            return date.toLocaleDateString('ko-KR');
        }

        function generateImage() {
            const prompt = document.getElementById('prompt-input').value.trim();
            const resolution = document.getElementById('resolution-select').value;
            
            if (!prompt || isGenerating) return;
            
            isGenerating = true;
            
            // UI 업데이트
            const generateBtn = document.getElementById('generate-btn');
            generateBtn.innerHTML = `
                <svg class="icon mr-2 spinner" viewBox="0 0 24 24">
                    <path d="M21 12a9 9 0 1 1-6.219-8.56"/>
                </svg>
                생성 중...
            `;
            generateBtn.disabled = true;
            
            // 프로그레스 표시
            const progressSection = document.getElementById('progress-section');
            progressSection.style.display = 'block';
            
            let progress = 0;
            const progressInterval = setInterval(() => {
                progress += Math.random() * 15;
                if (progress > 100) progress = 100;
                
                document.getElementById('progress-bar').style.width = progress + '%';
                document.getElementById('progress-text').textContent = Math.round(progress) + '%';
                
                if (progress >= 100) {
                    clearInterval(progressInterval);
                }
            }, 200);
            
            // 파이썬 백엔드 호출 시뮬레이션 (실제로는 pywebview.api.generate_image(prompt, resolution) 호출)
            setTimeout(() => {
                // 시뮬레이션용 이미지 URL (실제로는 파이썬에서 생성된 이미지 경로)
                const imageUrl = `https://picsum.photos/${resolution.split('x')[0]}/${resolution.split('x')[1]}?random=${Date.now()}`;
                
                const newImage = {
                    id: Date.now().toString(),
                    url: imageUrl,
                    prompt: prompt,
                    timestamp: new Date(),
                    resolution: resolution
                };
                
                generatedImages.unshift(newImage);
                updateImageCount();
                renderImageGallery();
                
                // UI 리셋
                isGenerating = false;
                generateBtn.innerHTML = `
                    <svg class="icon mr-2" viewBox="0 0 24 24">
                        <path d="M15 4V2a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2v2"/>
                        <path d="M3 9a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>
                        <path d="M3 9h18"/>
                    </svg>
                    이미지 생성
                `;
                generateBtn.disabled = false;
                progressSection.style.display = 'none';
                
                // 실제 파이썬 연동 시 사용할 코드:
                // if (window.pywebview && window.pywebview.api) {
                //     window.pywebview.api.generate_image(prompt, resolution).then((result) => {
                //         // result.image_path를 사용하여 이미지 표시
                //     });
                // }
                
            }, 3000);
        }

        function renderImageGallery() {
            const gallery = document.getElementById('image-gallery');
            const resultsSection = document.getElementById('results-section');
            const emptyState = document.getElementById('empty-state');
            
            if (generatedImages.length === 0) {
                resultsSection.style.display = 'none';
                emptyState.style.display = 'block';
                return;
            }
            
            resultsSection.style.display = 'block';
            emptyState.style.display = 'none';
            
            gallery.innerHTML = generatedImages.map(image => `
                <div class="card p-3 space-y-3 fade-in">
                    <div class="aspect-square rounded-lg overflow-hidden" style="background-color: var(--muted);">
                        <img 
                            src="${image.url}" 
                            alt="Generated: ${image.prompt.substring(0, 50)}..." 
                            class="w-full h-full object-cover hover-scale"
                            style="cursor: pointer;"
                            onclick="viewImage('${image.id}')"
                        />
                    </div>
                    
                    <div class="space-y-2">
                        <div class="flex items-center justify-between">
                            <div class="flex items-center space-x-2">
                                <span class="badge">${image.resolution}</span>
                            </div>
                            <div class="flex items-center text-xs" style="color: var(--muted-foreground);">
                                <svg class="icon-sm mr-1" viewBox="0 0 24 24">
                                    <circle cx="12" cy="12" r="10"/>
                                    <polyline points="12,6 12,12 16,14"/>
                                </svg>
                                ${formatTimestamp(image.timestamp)}
                            </div>
                        </div>
                        
                        <p class="text-sm line-clamp-2" style="color: var(--muted-foreground);">
                            ${image.prompt}
                        </p>

                        <div class="flex items-center space-x-1">
                            <button class="btn btn-outline btn-sm flex-1" onclick="downloadImage('${image.id}')">
                                <svg class="icon-sm mr-1" viewBox="0 0 24 24">
                                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                                    <polyline points="7,10 12,15 17,10"/>
                                    <line x1="12" x2="12" y1="15" y2="3"/>
                                </svg>
                                저장
                            </button>
                            <button class="btn btn-outline btn-sm" onclick="copyPrompt('${image.prompt}')">
                                <svg class="icon-sm" viewBox="0 0 24 24">
                                    <rect width="14" height="14" x="8" y="8" rx="2" ry="2"/>
                                    <path d="M4 16c-1.1 0-2-.9-2 2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>
                                </svg>
                            </button>
                        </div>
                    </div>
                </div>
            `).join('');
        }

        function downloadImage(imageId) {
            const image = generatedImages.find(img => img.id === imageId);
            if (!image) return;
            
            // 실제 파이썬 연동 시:
            // if (window.pywebview && window.pywebview.api) {
            //     window.pywebview.api.download_image(image.url, image.prompt);
            // } else {
                // 브라우저에서 테스트용
                const a = document.createElement('a');
                a.href = image.url;
                a.download = `ai-generated-${image.id}.png`;
                a.click();
            // }
        }

        function copyPrompt(prompt) {
            navigator.clipboard.writeText(prompt).then(() => {
                // 간단한 피드백 표시
                console.log('프롬프트가 복사되었습니다.');
            });
        }

        function viewImage(imageId) {
            const image = generatedImages.find(img => img.id === imageId);
            if (!image) return;
            
            // 새 창에서 이미지 보기
            window.open(image.url, '_blank');
        }

        // 키보드 단축키
        document.addEventListener('keydown', (e) => {
            if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
                generateImage();
            }
        });

        // 다크모드 토글 (선택사항)
        function toggleDarkMode() {
            document.documentElement.classList.toggle('dark');
        }

        // 초기화
        updateImageCount();
    </script>
</body>
</html>
```

## 주요 UI 구성 요소

1. **헤더**: 
   - AI Image Studio 제목
   - 다운로드 버튼

2. **메인 생성 영역**:
   - 시스템 상태 표시 (GPU 정보, 생성 통계)
   - 프롬프트 입력창 (텍스트 영역)
   - 빠른 시작 템플릿 버튼들
   - 해상도 선택 드롭다운
   - 이미지 생성 버튼
   - 진행률 표시

3. **결과 영역**:
   - 생성된 이미지 갤러리
   - 각 이미지별 저장/복사 기능

4. **빈 상태**:
   - 첫 사용자를 위한 안내 메시지

이 디자인을 CustomTkinter로 구현할 예정입니다.
