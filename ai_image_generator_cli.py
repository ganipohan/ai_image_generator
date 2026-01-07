#!/usr/bin/env python3
"""
CLI AI Image Generator - PORTABLE VERSION
==========================================
Generate gambar tanpa UI web - Langsung di terminal
Model disimpan di folder project (portable)
"""

import torch
from diffusers import StableDiffusionPipeline
from datetime import datetime
import os
import sys

# ===== PORTABLE SETUP =====
# Set path untuk menyimpan model di folder project
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(PROJECT_DIR, "models", "huggingface")
OUTPUT_DIR = os.path.join(PROJECT_DIR, "generated_images")

# Set environment variables untuk HuggingFace cache
os.environ['HF_HOME'] = MODELS_DIR
os.environ['TRANSFORMERS_CACHE'] = MODELS_DIR
os.environ['HF_DATASETS_CACHE'] = MODELS_DIR

# Create directories
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

print("\n" + "="*60)
print("  🎨 AI IMAGE GENERATOR - CLI MODE (PORTABLE)")
print("="*60)
print(f"📂 Project: {PROJECT_DIR}")
print(f"📂 Models:  {MODELS_DIR}")
print(f"📂 Output:  {OUTPUT_DIR}")
print("="*60 + "\n")

# Device detection
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"🎮 Device: {device.upper()}")
if device == "cuda":
    print(f"   GPU: {torch.cuda.get_device_name(0)}")
elif torch.backends.mps.is_available():
    device = "mps"  # Apple Silicon
    print(f"   Apple Silicon MPS detected")
print()

# Load model
print("📥 Loading Stable Diffusion v1.5...")
print(f"   Cache location: {MODELS_DIR}")
print("   (Download ~4GB jika pertama kali)")
print("   Tunggu 5-10 menit...\n")

try:
    pipe = StableDiffusionPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        cache_dir=MODELS_DIR,  # ⭐ PENTING: Cache di folder project
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        safety_checker=None
    )
    pipe = pipe.to(device)
    
    if device == "cpu":
        pipe.enable_attention_slicing()
    
    print("✅ Model loaded successfully!")
    print(f"   Model location: {MODELS_DIR}\n")
    print("="*60)
    print("  READY TO GENERATE!")
    print("="*60 + "\n")
    
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("\n💡 Tips:")
    print("   1. Cek koneksi internet (untuk download pertama)")
    print("   2. Cek ruang disk >5GB")
    print("   3. Pastikan dependencies terinstall")
    sys.exit(1)

# Interactive generation loop
print("💡 Tips:")
print("   - Gunakan deskripsi detail (bahasa Inggris lebih baik)")
print("   - Ketik 'quit' atau 'exit' untuk keluar")
print("   - Ketik 'help' untuk bantuan\n")

image_count = 0

while True:
    print("-" * 60)
    prompt = input("\n🎨 Prompt: ").strip()
    
    # Commands
    if prompt.lower() in ['quit', 'exit', 'q']:
        print("\n👋 Bye! Total generated: {} images\n".format(image_count))
        break
    
    if prompt.lower() == 'help':
        print("\n📚 HELP:")
        print("   Commands:")
        print("     help   - Show this help")
        print("     quit   - Exit program")
        print("     stats  - Show statistics")
        print("     path   - Show file paths")
        print("\n   Good prompt examples:")
        print("     • a majestic dragon flying over mountains, detailed")
        print("     • portrait of a woman, soft lighting, 8k")
        print("     • cyberpunk city at night, neon lights, cinematic")
        print("     • cute cat, anime style, colorful")
        print("     • mountain landscape, sunset, golden hour, photorealistic")
        continue
    
    if prompt.lower() == 'stats':
        print(f"\n📊 Statistics:")
        print(f"   Images generated: {image_count}")
        print(f"   Device: {device.upper()}")
        print(f"   Output folder: {OUTPUT_DIR}")
        print(f"   Model location: {MODELS_DIR}")
        
        # Check model size
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(MODELS_DIR):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    if os.path.exists(fp):
                        total_size += os.path.getsize(fp)
            size_gb = total_size / (1024**3)
            print(f"   Model size: {size_gb:.2f} GB")
        except:
            pass
        
        continue
    
    if prompt.lower() == 'path':
        print(f"\n📂 File Paths:")
        print(f"   Project:  {PROJECT_DIR}")
        print(f"   Models:   {MODELS_DIR}")
        print(f"   Output:   {OUTPUT_DIR}")
        print(f"\n💡 Portable: Folder ini bisa dipindah ke komputer lain!")
        continue
    
    if not prompt:
        print("⚠️  Prompt tidak boleh kosong!")
        continue
    
    # Optional: negative prompt
    negative = input("🚫 Negative prompt (enter untuk default): ").strip()
    if not negative:
        negative = "blur, low quality, distorted, deformed, ugly"
    
    # Optional: steps
    try:
        steps_input = input("🔢 Steps (10-50, enter=30): ").strip()
        steps = int(steps_input) if steps_input else 30
        steps = max(10, min(50, steps))
    except:
        steps = 30
    
    # Generate
    print(f"\n⏳ Generating image...")
    print(f"   Prompt: {prompt[:50]}...")
    print(f"   Steps: {steps}")
    print(f"   Negative: {negative[:40]}...")
    if device == "cuda":
        print(f"   Estimated time: 5-15 seconds (GPU)")
    elif device == "mps":
        print(f"   Estimated time: 20-40 seconds (Apple Silicon)")
    else:
        print(f"   Estimated time: 2-5 minutes (CPU)")
    print()
    
    try:
        with torch.no_grad():
            result = pipe(
                prompt=prompt,
                negative_prompt=negative,
                num_inference_steps=steps,
                guidance_scale=7.5,
                height=512,
                width=512
            )
        
        image = result.images[0]
        
        # Save
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(OUTPUT_DIR, f"img_{timestamp}.png")
        image.save(filename)
        
        image_count += 1
        
        print(f"✅ SUCCESS!")
        print(f"   File: {filename}")
        print(f"   Size: 512x512px")
        print(f"   Total generated: {image_count}")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Generation cancelled (Ctrl+C)\n")
        continue
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        print("   Try again or type 'help' for assistance\n")
        continue

print()
print("="*60)
print(f"  Session complete! Generated {image_count} images")
print(f"  Output: {OUTPUT_DIR}")
print("="*60)
print()