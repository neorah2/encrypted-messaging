# 🔐 Gizli Ağ Mesajlaşma Uygulaması  
**Secure LAN / VPN Messenger**

Bu proje, WhatsApp, Telegram gibi üçüncü parti sunuculara güvenmek zorunda kalmadan;  
**ZeroTier veya Yerel Ağ (LAN)** üzerinden, sadece **secret.key** dosyasına sahip tanıdık kişiler arasında  
**şifreli ve güvenli mesajlaşma** sağlamayı amaçlayan bir Python uygulamasıdır.

---

## 🚀 Amaç
- Merkezi bulut servislerine bağımlı olmadan haberleşmek  
- Ağ trafiği dinlense bile mesajların okunamamasını sağlamak  
- Küçük gruplar için güvenli, hızlı ve sade bir sohbet sistemi sunmak  

---

## 🧠 Teknik Mimari

- **Programlama Dili:** Python 3  
- **Ağ Protokolü:** TCP/IP (socket)  
- **Şifreleme:** `cryptography` (Fernet / AES – simetrik şifreleme)  
- **Arayüz:** CustomTkinter (Modern, Dark Mode destekli)  
- **Altyapı:** ZeroTier veya Yerel Ağ (LAN)

---

## 📁 Proje Dosyaları

### 🔑 `key_gen.py` — Anahtar Üretici
- Tek seferlik çalıştırılır  
- Güçlü bir şifreleme anahtarı (**secret.key**) üretir  
- Bu dosya olmadan mesajlar çözülemez  
- **Güvenlik için:** `secret.key` sadece güvenilen kişilere fiziksel olarak verilmelidir (USB vb.)

---

### 🖥️ `server.py` — Merkez Sunucu
- Client bağlantılarını kabul eder  
- Gelen şifreli mesajları tüm bağlı kullanıcılara dağıtır (Broadcast)  
- Online kullanıcı listesini yönetir  
- Giriş / çıkış bilgilerini client’lara **INFO protokolü** ile bildirir  
- Arka planda çalışır, GUI içermez

---

### 💬 `client.py` — Kullanıcı Arayüzü
- Kullanıcının sohbet ettiği ana program  
- Mesajları göndermeden önce şifreler  
- Gelen mesajları sadece `secret.key` varsa çözer  

**Arayüz Özellikleri:**
- Sol panel: Sohbet geçmişi ve sistem logları  
- Sağ panel: Canlı online kullanıcı listesi  
- Sunucu ile yapılan teknik haberleşmeler (NICK, LIST, INFO) kullanıcıya gösterilmez  

---

## ✨ Öne Çıkan Özellikler

- 🔒 **Uçtan Uca Şifreleme**  
  Ağ trafiği dinlense bile sadece anlamsız şifreli veriler görülür.

- 👥 **Canlı Kullanıcı Takibi**  
  Kim girdi, kim çıktı, kimler online anlık olarak listelenir.

- 🤫 **Sessiz Protokol**  
  Teknik mesajlar sohbet ekranına yansımaz.

- 🌙 **Modern Arayüz**  
  Dark Mode destekli, sade ve profesyonel tasarım.

---

## ⚙️ Kurulum

### 1️⃣ Gerekli Kütüphaneler
```bash
pip install cryptography customtkinter
