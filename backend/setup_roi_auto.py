"""
Auto Setup ROI untuk LJK 60 soal (3 kolom x 20 soal)
Menggunakan deteksi otomatis untuk mencakup semua bubble
"""
import cv2
import json
import os
from pathlib import Path

def auto_setup_roi(image_path):
    """Setup ROI otomatis dengan estimasi area jawaban"""
    
    # Load image
    image = cv2.imread(image_path)
    if image is None:
        print(f"❌ Cannot read image: {image_path}")
        return None
    
    height, width = image.shape[:2]
    print(f"📐 Ukuran gambar: {width} x {height} pixels")
    
    # Untuk LJK standar, area jawaban biasanya:
    # - Mulai sekitar 35-40% dari tinggi (setelah header identitas)
    # - Berakhir sekitar 90-95% dari tinggi
    # - Lebar: 15-90% dari lebar (centered)
    
    # Estimasi ROI berdasarkan proporsi standar LJK
    x1 = int(width * 0.12)  # 12% dari kiri
    y1 = int(height * 0.25)  # 25% dari atas (dinaikkan untuk mencakup soal 1-3)
    x2 = int(width * 0.88)  # 88% dari kiri (12% margin kanan)
    y2 = int(height * 0.92)  # 92% dari atas (8% margin bawah)
    
    roi = {
        'x1': x1,
        'y1': y1,
        'x2': x2,
        'y2': y2,
        'width': x2 - x1,
        'height': y2 - y1
    }
    
    print(f"\n✅ ROI Otomatis:")
    print(f"   Top-Left: ({roi['x1']}, {roi['y1']})")
    print(f"   Bottom-Right: ({roi['x2']}, {roi['y2']})")
    print(f"   Size: {roi['width']} x {roi['height']} pixels")
    
    # Visualisasi ROI
    debug_image = image.copy()
    cv2.rectangle(debug_image, (x1, y1), (x2, y2), (0, 255, 0), 4)
    cv2.putText(debug_image, "ROI - Area JAWABAN (Auto)", (x1, y1-15),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    
    # Tambah grid lines untuk 3 kolom
    col_width = roi['width'] // 3
    for i in range(1, 3):
        x = x1 + (col_width * i)
        cv2.line(debug_image, (x, y1), (x, y2), (255, 0, 0), 2)
    
    # Save preview
    output_dir = "debug_output"
    os.makedirs(output_dir, exist_ok=True)
    preview_path = os.path.join(output_dir, "roi_preview_auto.jpg")
    
    # Resize untuk preview jika terlalu besar
    if height > 1500:
        scale = 1500 / height
        new_width = int(width * scale)
        preview_resized = cv2.resize(debug_image, (new_width, 1500))
        cv2.imwrite(preview_path, preview_resized)
    else:
        cv2.imwrite(preview_path, debug_image)
    
    print(f"\n📸 Preview disimpan: {preview_path}")
    print(f"   Silakan cek apakah ROI sudah mencakup semua soal (1-60)")
    
    return roi


def save_roi_config(roi, filename="data/images/templates/roi_config.json"):
    """Save ROI config to JSON"""
    # Create directory if not exists
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w') as f:
        json.dump(roi, f, indent=4)
    print(f"\n💾 ROI configuration saved to: {filename}")


def main():
    print("="*70)
    print("🔧 AUTO ROI SETUP TOOL - LJK 60 SOAL")
    print("="*70)
    print()
    
    # Gunakan template image
    image_path = r"temp_test_pdf\ljk_smp1darangdan_page_1.jpg"
    
    if not os.path.exists(image_path):
        print(f"❌ Image file not found: {image_path}")
        return
    
    print(f"📄 Using image: {image_path}\n")
    
    # Setup ROI otomatis
    roi = auto_setup_roi(image_path)
    
    if roi:
        # Save config
        config_path = "data/images/templates/roi_config.json"
        save_roi_config(roi, config_path)
        
        print("\n" + "="*70)
        print("🎉 AUTO SETUP COMPLETE!")
        print("="*70)
        print("\n📝 Next steps:")
        print("   1. Cek preview di: debug_output/roi_preview_auto.jpg")
        print("   2. Pastikan ROI mencakup semua 60 soal (20 soal x 3 kolom)")
        print("   3. Upload LJK dan test hasilnya")
        print("   4. Jika masih ada yang tidak terdeteksi, sesuaikan manual")
        print()


if __name__ == "__main__":
    main()
