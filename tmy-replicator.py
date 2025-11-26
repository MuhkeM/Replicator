#!/usr/bin/env python3
"""
Dosya Kopyalama Programı
Belirtilen bir dizindeki, belirtilen tarih ve saatten sonra oluşturulan dosyaları
başka bir dizine kopyalar.
"""

import os
import sys
import shutil
from datetime import datetime
from pathlib import Path
import argparse


def parse_datetime(date_time_str):
    """
    Tarih ve saat string'ini datetime objesine çevirir.
    Format: YYYY-MM-DD HH:MM:SS veya YYYY-MM-DD HH:MM
    """
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d",
        "%d-%m-%Y %H:%M:%S",
        "%d-%m-%Y %H:%M",
        "%d-%m-%Y",
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_time_str, fmt)
        except ValueError:
            continue
    
    raise ValueError(
        f"Geçersiz tarih formatı: {date_time_str}\n"
        f"Desteklenen formatlar: YYYY-MM-DD HH:MM:SS, YYYY-MM-DD HH:MM, YYYY-MM-DD"
    )


def get_file_creation_time(file_path):
    """
    Dosyanın oluşturulma zamanını döndürür.
    Linux'ta mtime (modification time) kullanılır.
    """
    return datetime.fromtimestamp(os.path.getmtime(file_path))


def clean_directory(directory_path):
    """
    Belirtilen dizinin içeriğini (dosya ve alt dizinler) siler.
    Dizin kendisi silinmez, sadece içeriği temizlenir.
    
    Args:
        directory_path: Temizlenecek dizin yolu (Path objesi)
    """
    if not directory_path.exists():
        return
    
    if not directory_path.is_dir():
        raise NotADirectoryError(f"Yol bir dizin değil: {directory_path}")
    
    print(f"Hedef dizin temizleniyor: {directory_path}")
    
    # Dizindeki tüm öğeleri sil
    for item in directory_path.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                item.unlink()
                print(f"  Silindi: {item.name}")
            elif item.is_dir():
                shutil.rmtree(item)
                print(f"  Silindi (dizin): {item.name}")
        except Exception as e:
            print(f"  UYARI: {item.name} silinirken hata: {e}")
    
    print("Hedef dizin temizlendi.")
    print("-" * 60)


def copy_files_by_date(source_dir, target_datetime, dest_dir, clean_dest=False):
    """
    Kaynak dizindeki (alt dizinler dahil), belirtilen tarihten sonra oluşturulan dosyaları
    hedef dizine kopyalar. Alt dizin yapısı korunur.
    
    Args:
        source_dir: Kaynak dizin yolu
        target_datetime: Filtreleme için tarih/saat (datetime objesi)
        dest_dir: Hedef dizin yolu
        clean_dest: True ise, kopyalama öncesi hedef dizin içeriği silinir
    
    Returns:
        Kopyalanan dosya sayısı
    """
    source_path = Path(source_dir).resolve()
    dest_path = Path(dest_dir).resolve()
    
    # Dizinlerin varlığını kontrol et
    if not source_path.exists():
        raise FileNotFoundError(f"Kaynak dizin bulunamadı: {source_dir}")
    
    if not source_path.is_dir():
        raise NotADirectoryError(f"Kaynak yol bir dizin değil: {source_dir}")
    
    # Hedef dizini oluştur (yoksa)
    dest_path.mkdir(parents=True, exist_ok=True)
    
    # Eğer clean_dest True ise, hedef dizin içeriğini temizle
    if clean_dest:
        clean_directory(dest_path)
    
    copied_count = 0
    skipped_count = 0
    
    print(f"Kaynak dizin: {source_dir}")
    print(f"Hedef dizin: {dest_dir}")
    print(f"Filtreleme tarihi: {target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 60)
    
    # Kaynak dizindeki tüm dosyaları recursive olarak tara (alt dizinler dahil)
    for item in source_path.rglob('*'):
        if item.is_file():
            try:
                file_time = get_file_creation_time(item)
                
                # Dosya tarihi hedef tarihten sonra mı?
                if file_time > target_datetime:
                    # Kaynak dizine göre relative path'i hesapla
                    relative_path = item.relative_to(source_path)
                    
                    # Hedef dosya yolu (alt dizin yapısını koru)
                    dest_file = dest_path / relative_path
                    
                    # Hedef dizini oluştur (yoksa)
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Aynı isimde dosya varsa uyarı ver
                    if dest_file.exists():
                        print(f"UYARI: {relative_path} zaten hedef dizinde mevcut, üzerine yazılıyor...")
                    
                    shutil.copy2(item, dest_file)
                    print(f"✓ Kopyalandı: {relative_path} (Oluşturulma: {file_time.strftime('%Y-%m-%d %H:%M:%S')})")
                    copied_count += 1
                else:
                    skipped_count += 1
                    relative_path = item.relative_to(source_path)
                    print(f"⊘ Atlanıldı: {relative_path} (Oluşturulma: {file_time.strftime('%Y-%m-%d %H:%M:%S')})")
                    
            except Exception as e:
                relative_path = item.relative_to(source_path) if item.is_relative_to(source_path) else item.name
                print(f"✗ Hata ({relative_path}): {e}")
    
    print("-" * 60)
    print(f"Toplam kopyalanan: {copied_count}")
    print(f"Toplam atlanan: {skipped_count}")
    
    return copied_count


def main():
    """Ana fonksiyon - komut satırı argümanlarını işler."""
    parser = argparse.ArgumentParser(
        description="Belirtilen tarih ve saatten sonra oluşturulan dosyaları kopyalar.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnek kullanım:
  python tmy_replicator.py /kaynak/dizin "2024-01-15 14:30:00" /hedef/dizin
  python tmy_replicator.py /kaynak/dizin "2024-01-15 14:30" /hedef/dizin
  python tmy_replicator.py /kaynak/dizin "2024-01-15" /hedef/dizin
  python tmy_replicator.py /kaynak/dizin "2024-01-15" /hedef/dizin --clean-dest
        """
    )
    
    parser.add_argument(
        "source_dir",
        help="Dosyaların alınacağı kaynak dizin"
    )
    
    parser.add_argument(
        "target_datetime",
        help="Filtreleme tarihi ve saati (format: YYYY-MM-DD HH:MM:SS veya YYYY-MM-DD HH:MM veya YYYY-MM-DD)"
    )
    
    parser.add_argument(
        "dest_dir",
        help="Dosyaların kopyalanacağı hedef dizin"
    )
    
    parser.add_argument(
        "--clean-dest",
        action="store_true",
        help="Kopyalama öncesi hedef dizin içeriğini temizle (dosya ve dizinler silinir)"
    )
    
    args = parser.parse_args()
    
    try:
        # Tarih string'ini datetime'a çevir
        target_dt = parse_datetime(args.target_datetime)
        
        # Dosyaları kopyala
        copy_files_by_date(args.source_dir, target_dt, args.dest_dir, clean_dest=args.clean_dest)
        
        print("\nİşlem tamamlandı!")
        return 0
        
    except KeyboardInterrupt:
        print("\n\nİşlem kullanıcı tarafından iptal edildi.")
        return 1
    except Exception as e:
        print(f"\nHata: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

