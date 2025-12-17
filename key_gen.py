from cryptography.fernet import Fernet

# Anahtar üret
key = Fernet.generate_key()

# Dosyaya kaydet
with open("secret.key", "wb") as key_file:
    key_file.write(key)

print("Anahtar oluşturuldu! 'secret.key' dosyasını arkadaşlarına gönder.")