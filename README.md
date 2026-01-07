# AI IMAGE GENERATOR - PORTABLE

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
