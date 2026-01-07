import os
import sys
import subprocess
import platform

def print_box(text, char="="):
    width = 60
    print("\n" + char * width)
    print(f"  {text}")
    print(char * width + "\n")

def check_python():
    print_box("CEK PYTHON")
    version = sys.version_info
    print(f"📌 Python {version.major}.{version.minor}.{version.micro}")
    print(f"📍 Lokasi: {sys.executable}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("\n❌ Error: Butuh Python 3.8+")
        return False
    
    print("✅ Versi Python OK\n")
    return True

def check_internet():
    print_box("CEK KONEKSI INTERNET")
    print("🌐 Checking internet connection...")
    try:
        import urllib.request
        urllib.request.urlopen('https://www.google.com', timeout=5)
        print("✅ Koneksi internet OK\n")
        return True
    except:
        print("❌ Tidak ada koneksi internet\n")
        return False

def check_disk_space():
    print_box("CEK RUANG DISK")
    try:
        if platform.system() == "Windows":
            import ctypes
            free_bytes = ctypes.c_ulonglong(0)
            ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                ctypes.c_wchar_p(os.getcwd()), 
                None, None, 
                ctypes.pointer(free_bytes)
            )
            free_gb = free_bytes.value / (1024**3)
        else:
            stat = os.statvfs(os.getcwd())
            free_gb = (stat.f_bavail * stat.f_frsize) / (1024**3)
        
        print(f"💾 Ruang tersedia: {free_gb:.2f} GB")
        
        if free_gb < 10:
            print("⚠️  Peringatan: Ruang disk kurang dari 10GB\n")
            return False
        else:
            print("✅ Ruang disk cukup\n")
            return True
    except:
        print("⚠️  Tidak bisa cek ruang disk, melanjutkan...\n")
        return True

def check_ram():
    print_box("CEK RAM")
    try:
        if platform.system() == "Windows":
            import ctypes
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(stat)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))
            total_gb = stat.ullTotalPhys / (1024**3)
        else:
            with open('/proc/meminfo', 'r') as mem:
                total_kb = int(mem.readline().split()[1])
                total_gb = total_kb / (1024**2)
        
        print(f"🧠 Total RAM: {total_gb:.2f} GB")
        
        if total_gb < 8:
            print("⚠️  Peringatan: RAM kurang dari 8GB\n")
        else:
            print("✅ RAM cukup\n")
        
        return True
    except:
        print("⚠️  Tidak bisa cek RAM, melanjutkan...\n")
        return True

def create_venv():
    print_box("BUAT VIRTUAL ENVIRONMENT")
    venv_path = os.path.join(os.getcwd(), "venv")
    
    if os.path.exists(venv_path):
        print("✅ Virtual environment sudah ada\n")
        return True
    
    print("🔨 Membuat virtual environment...")
    try:
        subprocess.check_call([sys.executable, "-m", "venv", "venv"])
        print(f"✅ Virtual environment berhasil dibuat!\n")
        return True
    except Exception as e:
        print(f"❌ Gagal: {e}\n")
        return False

def get_venv_python():
    if platform.system() == "Windows":
        return os.path.join("venv", "Scripts", "python.exe")
    return os.path.join("venv", "bin", "python")

def get_venv_pip():
    if platform.system() == "Windows":
        return os.path.join("venv", "Scripts", "pip.exe")
    return os.path.join("venv", "bin", "pip")

def detect_gpu():
    print_box("DETEKSI GPU")
    try:
        if platform.system() == "Windows":
            result = subprocess.run(
                ['wmic', 'path', 'win32_VideoController', 'get', 'name'],
                capture_output=True, text=True, timeout=5
            )
            gpu_info = result.stdout
        else:
            result = subprocess.run(
                ['lspci'], capture_output=True, text=True, timeout=5
            )
            gpu_info = result.stdout
        
        has_nvidia = 'nvidia' in gpu_info.lower() or 'geforce' in gpu_info.lower()
        has_amd = 'amd' in gpu_info.lower() or 'radeon' in gpu_info.lower()
        
        if has_nvidia:
            print("🎮 NVIDIA GPU terdeteksi!\n")
            return 'nvidia'
        elif has_amd and platform.system() != "Windows":
            print("🎮 AMD GPU terdeteksi!\n")
            return 'amd'
        else:
            print("💻 Menggunakan CPU\n")
            return 'cpu'
    except:
        print("💻 GPU tidak terdeteksi, menggunakan CPU\n")
        return 'cpu'

def install_pytorch(gpu_type):
    print_box("INSTALL PYTORCH")
    venv_pip = get_venv_pip()
    
    print("📦 Installing PyTorch...")
    
    try:
        subprocess.check_call(
            [venv_pip, "install", "--upgrade", "pip"],
            stdout=subprocess.DEVNULL
        )
        
        if gpu_type == 'nvidia':
            print("🚀 Installing PyTorch with CUDA 12.1...")
            subprocess.check_call([
                venv_pip, "install", "torch", "torchvision",
                "--index-url", "https://download.pytorch.org/whl/cu121"
            ])
        elif gpu_type == 'amd':
            print("🚀 Installing PyTorch with ROCm...")
            subprocess.check_call([
                venv_pip, "install", "torch", "torchvision",
                "--index-url", "https://download.pytorch.org/whl/rocm6.0"
            ])
        else:
            print("💻 Installing PyTorch (CPU version)...")
            subprocess.check_call([
                venv_pip, "install", "torch", "torchvision",
                "--index-url", "https://download.pytorch.org/whl/cpu"
            ])
        
        print("\n✅ PyTorch berhasil diinstall!\n")
        return True
    except Exception as e:
        print(f"\n❌ Gagal install PyTorch: {e}\n")
        return False

def install_packages():
    print_box("INSTALL DEPENDENCIES")
    venv_pip = get_venv_pip()
    
    if not os.path.exists(venv_pip):
        print("❌ Pip tidak ditemukan")
        return False
    
    print("📦 Installing AI packages...")
    
    packages = [
        "diffusers>=0.21.0",
        "transformers>=4.30.0",
        "accelerate>=0.20.0",
        "gradio==4.16.0",
        "pillow>=10.0.0",
        "numpy>=1.24.0",
        "safetensors>=0.3.0"
    ]
    
    try:
        for pkg in packages:
            print(f"   Installing {pkg.split('>=')[0]}...")
            subprocess.check_call(
                [venv_pip, "install", pkg],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        
        print("\n✅ Semua packages berhasil diinstall!\n")
        return True
    except Exception as e:
        print(f"\n❌ Gagal install packages: {e}\n")
        return False

def create_folders():
    print_box("SETUP FOLDERS")
    folders = {
        "generated_images": "Hasil gambar tersimpan di sini",
        "models": "Model AI disimpan di sini (portable)",
        "models/huggingface": "Cache HuggingFace models"
    }
    for folder, desc in folders.items():
        os.makedirs(folder, exist_ok=True)
        print(f"✅ {folder}/ - {desc}")
    print()

def create_main_script():
    print_box("BUAT FILE UTAMA")
    
    script = '''import os
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(PROJECT_DIR, "models", "huggingface")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "generated_images")

os.environ['HF_HOME'] = MODELS_DIR
os.environ['TRANSFORMERS_CACHE'] = MODELS_DIR
os.environ['HF_DATASETS_CACHE'] = MODELS_DIR
os.environ['HF_HUB_CACHE'] = MODELS_DIR
os.environ['HUGGINGFACE_HUB_CACHE'] = MODELS_DIR

import torch
from diffusers import StableDiffusionPipeline
from PIL import Image
import gradio as gr
from datetime import datetime

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

print(f"📂 Models: {MODELS_DIR}")
print(f"📂 Output: {OUTPUT_DIR}\\n")

class ImageGenerator:
    def __init__(self):
        self.pipe = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"🎮 Device: {self.device.upper()}")
        if self.device == "cuda":
            print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print()
        
    def load_model(self):
        if self.pipe is None:
            print("📥 Loading Stable Diffusion v1.5...")
            print(f"   Cache: {MODELS_DIR}")
            print("   Download pertama kali: ~4GB\\n")
            
            model_id = "runwayml/stable-diffusion-v1-5"
            
            self.pipe = StableDiffusionPipeline.from_pretrained(
                model_id,
                cache_dir=MODELS_DIR,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                safety_checker=None,
                local_files_only=False,
                resume_download=True
            )
            self.pipe = self.pipe.to(self.device)
            
            if self.device == "cpu":
                self.pipe.enable_attention_slicing()
            
            print("✅ Model loaded!\\n")
        
        return self.pipe
    
    def generate_image(self, prompt, negative_prompt="", num_steps=30, guidance_scale=7.5):
        try:
            if self.pipe is None:
                self.load_model()
            
            print(f"🎨 Generating: {prompt[:50]}...")
            
            with torch.no_grad():
                result = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    num_inference_steps=num_steps,
                    guidance_scale=guidance_scale,
                    height=512,
                    width=512
                )
            
            image = result.images[0]
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(OUTPUT_DIR, f"img_{timestamp}.png")
            image.save(filename)
            print(f"✅ Saved: {filename}\\n")
            
            return image, f"✅ Berhasil! Disimpan di: {filename}"
            
        except Exception as e:
            return None, f"❌ Error: {str(e)}"

generator = ImageGenerator()

translations = {
    "id": {
        "title": "🎨 Generator Gambar AI (Portable)",
        "description": "Buat gambar dari teks dengan Stable Diffusion",
        "prompt_label": "Deskripsi Gambar",
        "prompt_placeholder": "Contoh: seekor kucing oranye lucu bermain di taman",
        "negative_label": "Hal yang TIDAK diinginkan (opsional)",
        "negative_placeholder": "blur, low quality, distorted",
        "steps_label": "Steps (20-50)",
        "guidance_label": "Guidance (7-8)",
        "generate_btn": "🚀 Generate Gambar",
        "examples": [
            "seekor naga merah terbang di atas gunung berapi",
            "robot futuristik di kota cyberpunk malam hari",
            "lukisan cat air pemandangan pantai sunset",
            "astronot bermain gitar di bulan"
        ]
    },
    "en": {
        "title": "🎨 AI Image Generator (Portable)",
        "description": "Create images from text with Stable Diffusion",
        "prompt_label": "Image Description",
        "prompt_placeholder": "Example: a cute orange cat playing in a garden",
        "negative_label": "What you DON'T want (optional)",
        "negative_placeholder": "blur, low quality, distorted",
        "steps_label": "Steps (20-50)",
        "guidance_label": "Guidance (7-8)",
        "generate_btn": "🚀 Generate Image",
        "examples": [
            "a red dragon flying over an erupting volcano",
            "futuristic robot in a cyberpunk city at night",
            "watercolor painting of a beach sunset",
            "astronaut playing guitar on the moon"
        ]
    }
}

def create_ui(lang="id"):
    t = translations[lang]
    
    with gr.Blocks(theme=gr.themes.Soft(), title=t["title"]) as demo:
        gr.Markdown(f"# {t['title']}")
        gr.Markdown(t['description'])
        gr.Markdown(f"**📂 Models: `{MODELS_DIR}`**")
        
        with gr.Row():
            with gr.Column(scale=1):
                prompt = gr.Textbox(
                    label=t['prompt_label'],
                    placeholder=t['prompt_placeholder'],
                    lines=3
                )
                
                negative = gr.Textbox(
                    label=t['negative_label'],
                    placeholder=t['negative_placeholder'],
                    lines=2,
                    value="blur, low quality, distorted, deformed"
                )
                
                with gr.Row():
                    steps = gr.Slider(10, 50, 30, 5, label=t['steps_label'])
                    guidance = gr.Slider(1, 15, 7.5, 0.5, label=t['guidance_label'])
                
                btn = gr.Button(t['generate_btn'], variant="primary", size="lg")
                status = gr.Textbox(label="Status", interactive=False)
                
                gr.Examples(examples=[[ex] for ex in t['examples']], inputs=prompt)
            
            with gr.Column(scale=1):
                output = gr.Image(label="Generated Image", type="pil")
        
        btn.click(
            fn=generator.generate_image,
            inputs=[prompt, negative, steps, guidance],
            outputs=[output, status]
        )
    
    return demo

if __name__ == "__main__":
    print("=" * 60)
    print("🎨 AI IMAGE GENERATOR - PORTABLE VERSION")
    print("=" * 60)
    print(f"📂 Project: {PROJECT_DIR}")
    print(f"📂 Models: {MODELS_DIR}")
    print(f"📂 Output: {OUTPUT_DIR}")
    print("=" * 60 + "\\n")
    
    demo = create_ui(lang="id")
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True,
        quiet=False
    )
'''
    
    with open("ai_image_generator.py", "w", encoding="utf-8") as f:
        f.write(script)
    
    print("✅ ai_image_generator.py dibuat\n")

def create_requirements():
    print_box("BUAT REQUIREMENTS.TXT")
    
    requirements = """torch>=2.0.0
torchvision>=0.15.0
diffusers>=0.21.0
transformers>=4.30.0
accelerate>=0.20.0
gradio==4.16.0
pillow>=10.0.0
numpy>=1.24.0
safetensors>=0.3.0
"""
    
    with open("requirements.txt", "w", encoding="utf-8") as f:
        f.write(requirements)
    
    print("✅ requirements.txt dibuat\n")

def create_run_script():
    print_box("BUAT RUN SCRIPT")
    
    if platform.system() == "Windows":
        script = """@echo off
echo ==========================================
echo   AI IMAGE GENERATOR
echo ==========================================
echo.

if not exist venv\\Scripts\\activate.bat (
    echo ERROR: Virtual environment tidak ditemukan!
    echo Jalankan: python setup_image_generator.py
    pause
    exit /b 1
)

call venv\\Scripts\\activate.bat
python ai_image_generator.py
deactivate
pause
"""
        with open("run.bat", "w") as f:
            f.write(script)
        print("✅ run.bat dibuat")
    else:
        script = """#!/bin/bash
echo "=========================================="
echo "  AI IMAGE GENERATOR"
echo "=========================================="
echo ""

if [ ! -f venv/bin/activate ]; then
    echo "ERROR: Virtual environment tidak ditemukan!"
    echo "Jalankan: python3 setup_image_generator.py"
    exit 1
fi

source venv/bin/activate
python ai_image_generator.py
deactivate
"""
        with open("run.sh", "w") as f:
            f.write(script)
        os.chmod("run.sh", 0o755)
        print("✅ run.sh dibuat")
    
    print()

def create_readme():
    print_box("BUAT README")
    
    readme = """# AI IMAGE GENERATOR - PORTABLE

Generate gambar dari teks dengan Stable Diffusion.

## Quick Start

### Mac/Linux:
```bash
./run.sh
```

### Windows:
```bash
run.bat
```

## Struktur Folder

```
ai-image-generator/
├── venv/                    # Virtual environment
├── models/huggingface/      # Model AI (~4GB)
├── generated_images/        # Hasil gambar
├── ai_image_generator.py    # File utama
├── setup_image_generator.py # Setup script
└── run.bat / run.sh         # Launch script
```

## Cara Pindah ke Komputer Lain

1. Copy seluruh folder
2. Install Python 3.8+ di komputer baru
3. Jalankan `run.bat` atau `./run.sh`
4. Jika venv error: `python setup_image_generator.py`

## Performa

| Hardware | Speed |
|----------|-------|
| RTX 3060 | 5-10 detik |
| GTX 1660 | 15-20 detik |
| CPU i7 | 2-5 menit |

## Troubleshooting

### Setup ulang (cepat, model tidak hilang):
```bash
rm -rf venv/
python3 setup_image_generator.py
```

### Out of Memory:
- Tutup aplikasi lain
- Kurangi steps (30 → 20)
- Restart komputer

## Tips Prompt

✅ Bagus:
```
a beautiful sunset over mountains, golden hour lighting, 
highly detailed, 8k, photorealistic
```

❌ Hindari:
- Terlalu pendek: "kucing"
- Tidak spesifik: "gambar bagus"
"""
    
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(readme)
    
    print("✅ README.md dibuat\n")

def show_summary(gpu_type):
    print_box("SETUP SELESAI! ✅", "=")
    print(f"📂 Lokasi: {os.getcwd()}\n")
    
    print("🎯 LANGKAH SELANJUTNYA:\n")
    print("1. Jalankan aplikasi:")
    if platform.system() == "Windows":
        print("   run.bat")
    else:
        print("   ./run.sh")
    print("\n2. Model akan auto-download (~4GB)")
    print("   Lokasi: models/huggingface/\n")
    
    print("⚡ PERFORMA:\n")
    if gpu_type == 'nvidia':
        print("   🎮 GPU: NVIDIA (CUDA)")
        print("   ⚡ Speed: 5-15 detik per gambar")
    elif gpu_type == 'amd':
        print("   🎮 GPU: AMD (ROCm)")
        print("   ⚡ Speed: 10-20 detik per gambar")
    else:
        print("   💻 CPU Mode")
        print("   ⚡ Speed: 2-5 menit per gambar")
    
    print("\n🚚 PORTABLE:")
    print("   • Copy folder ai-image-generator/")
    print("   • Paste di komputer baru")
    print("   • Jalankan run.bat / run.sh\n")
    
    print("="*60 + "\n")

def main():
    print("\n" + "="*60)
    print("  🎨 AI IMAGE GENERATOR - PORTABLE SETUP")
    print("="*60)
    
    if not check_python():
        return
    
    if not check_internet():
        print("⚠️  Setup membutuhkan internet\n")
        return
    
    check_disk_space()
    check_ram()
    
    if not create_venv():
        return
    
    gpu_type = detect_gpu()
    
    if not install_pytorch(gpu_type):
        return
    
    if not install_packages():
        return
    
    create_folders()
    create_main_script()
    create_requirements()
    create_run_script()
    create_readme()
    show_summary(gpu_type)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup dibatalkan\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)