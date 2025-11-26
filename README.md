# TMY Replicator

Belirtilen bir dizindeki, belirli bir tarih ve saatten sonra oluşturulan dosyaları başka bir dizine kopyalayan Python aracı.

## Özellikler

- 📁 Kaynak dizin ve alt dizinlerdeki tüm dosyaları tarar
- 📅 Belirtilen tarih/saatten sonra oluşturulan dosyaları filtreler
- 🔄 Alt dizin yapısını koruyarak kopyalama yapar
- 🧹 İsteğe bağlı hedef dizin temizleme (`--clean-dest`)
- 📊 Detaylı işlem raporu gösterir

## Kurulum

Python 3.6 veya üzeri gereklidir. Ek bir bağımlılık yoktur.

```bash
git clone https://github.com/kullanici/Replicator.git
cd Replicator
```

## Kullanım

```bash
python tmy-replicator.py <kaynak_dizin> <tarih_saat> <hedef_dizin> [--clean-dest]
```

### Parametreler

| Parametre | Açıklama |
|-----------|----------|
| `kaynak_dizin` | Dosyaların alınacağı kaynak dizin |
| `tarih_saat` | Filtreleme tarihi ve saati |
| `hedef_dizin` | Dosyaların kopyalanacağı hedef dizin |
| `--clean-dest` | Kopyalama öncesi hedef dizin içeriğini temizle |

### Desteklenen Tarih Formatları

- `YYYY-MM-DD HH:MM:SS` (örn: `2024-01-15 14:30:00`)
- `YYYY-MM-DD HH:MM` (örn: `2024-01-15 14:30`)
- `YYYY-MM-DD` (örn: `2024-01-15`)
- `DD-MM-YYYY HH:MM:SS` (örn: `15-01-2024 14:30:00`)
- `DD-MM-YYYY HH:MM` (örn: `15-01-2024 14:30`)
- `DD-MM-YYYY` (örn: `15-01-2024`)

### Örnekler

```bash
# Temel kullanım
python tmy-replicator.py /kaynak/dizin "2024-01-15 14:30:00" /hedef/dizin

# Sadece tarih ile (saat 00:00:00 olarak kabul edilir)
python tmy-replicator.py /kaynak/dizin "2024-01-15" /hedef/dizin

# Hedef dizini temizleyerek kopyala
python tmy-replicator.py /kaynak/dizin "2024-01-15" /hedef/dizin --clean-dest
```

## Çıktı Örneği

```
Kaynak dizin: /kaynak/dizin
Hedef dizin: /hedef/dizin
Filtreleme tarihi: 2024-01-15 14:30:00
------------------------------------------------------------
✓ Kopyalandı: dosya1.txt (Oluşturulma: 2024-01-16 10:00:00)
✓ Kopyalandı: alt_dizin/dosya2.txt (Oluşturulma: 2024-01-17 15:30:00)
⊘ Atlanıldı: eski_dosya.txt (Oluşturulma: 2024-01-10 08:00:00)
------------------------------------------------------------
Toplam kopyalanan: 2
Toplam atlanan: 1

İşlem tamamlandı!
```

## Lisans

MIT License

