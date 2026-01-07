import os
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
print(f"📂 Output: {OUTPUT_DIR}\n")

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
            print("   Download pertama kali: ~4GB\n")
            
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
            
            print("✅ Model loaded!\n")
        
        return self.pipe
    
    def get_dimensions(self, aspect_ratio):
        ratios = {
            "1:1 (Square)": (512, 512),
            "16:9 (Landscape)": (768, 432),
            "9:16 (Portrait)": (432, 768),
            "21:9 (Ultra Wide)": (896, 384),
            "4:3 (Classic)": (640, 480),
            "3:4 (Portrait)": (480, 640),
            "5:4 (Standard)": (640, 512),
            "4:5 (Portrait)": (512, 640)
        }
        return ratios.get(aspect_ratio, (512, 512))
    
    def generate_image(self, prompt, negative_prompt="", num_steps=30, guidance_scale=7.5, aspect_ratio="1:1 (Square)", num_images=1):
        try:
            if self.pipe is None:
                self.load_model()
            
            width, height = self.get_dimensions(aspect_ratio)
            print(f"🎨 Generating {num_images}x images: {prompt[:50]}...")
            print(f"   Size: {width}x{height} ({aspect_ratio})\n")
            
            images = []
            filenames = []
            
            for i in range(num_images):
                print(f"   [{i+1}/{num_images}] Generating...")
                
                with torch.no_grad():
                    result = self.pipe(
                        prompt=prompt,
                        negative_prompt=negative_prompt,
                        num_inference_steps=num_steps,
                        guidance_scale=guidance_scale,
                        height=height,
                        width=width
                    )
                
                image = result.images[0]
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(OUTPUT_DIR, f"img_{timestamp}_{i+1}.png")
                image.save(filename)
                
                images.append(image)
                filenames.append(filename)
                print(f"   ✅ Saved: {filename}")
            
            status = f"✅ Berhasil generate {num_images} gambar!\n" + "\n".join([f"• {f}" for f in filenames])
            print()
            
            return images if num_images > 1 else images[0], status
            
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
        "aspect_label": "Aspect Ratio",
        "num_images_label": "Jumlah Gambar",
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
        "aspect_label": "Aspect Ratio",
        "num_images_label": "Number of Images",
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
    
    aspect_ratios = [
        "1:1 (Square)",
        "16:9 (Landscape)",
        "9:16 (Portrait)",
        "21:9 (Ultra Wide)",
        "4:3 (Classic)",
        "3:4 (Portrait)",
        "5:4 (Standard)",
        "4:5 (Portrait)"
    ]
    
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
                    aspect_ratio = gr.Dropdown(
                        choices=aspect_ratios,
                        value="1:1 (Square)",
                        label=t['aspect_label']
                    )
                    num_images = gr.Slider(
                        1, 4, 1, 1,
                        label=t['num_images_label']
                    )
                
                with gr.Row():
                    steps = gr.Slider(10, 50, 30, 5, label=t['steps_label'])
                    guidance = gr.Slider(1, 15, 7.5, 0.5, label=t['guidance_label'])
                
                btn = gr.Button(t['generate_btn'], variant="primary", size="lg")
                status = gr.Textbox(label="Status", interactive=False, lines=4)
                
                gr.Examples(examples=[[ex] for ex in t['examples']], inputs=prompt)
            
            with gr.Column(scale=1):
                output = gr.Gallery(
                    label="Generated Images",
                    columns=2,
                    rows=2,
                    height="auto"
                )
        
        btn.click(
            fn=generator.generate_image,
            inputs=[prompt, negative, steps, guidance, aspect_ratio, num_images],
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
    print("=" * 60 + "\n")
    
    demo = create_ui(lang="id")
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        inbrowser=True,
        quiet=False
    )