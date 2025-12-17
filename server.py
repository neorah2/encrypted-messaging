import socket
import threading
from cryptography.fernet import Fernet
import time

# Ayarlar
HOST = '0.0.0.0'
PORT = 55555

# Anahtarı Yükle
try:
    with open("secret.key", "rb") as f:
        key = f.read()
    cipher = Fernet(key)
    print("Anahtar yüklendi. Sunucu başlatılıyor...")
except FileNotFoundError:
    print("HATA: 'secret.key' bulunamadı! Önce key_gen.py çalıştır.")
    exit()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []
nicknames = []

def broadcast_list():
    """Online kullanıcı listesini tüm kullanıcılara gönderir"""
    # Liste formatı: "LIST:Ahmet,Mehmet,Ayşe"
    users_str = "LIST:" + ",".join(nicknames)
    encrypted_list = cipher.encrypt(users_str.encode('utf-8'))
    
    for client in clients:
        try:
            client.send(encrypted_list)
        except:
            pass

def broadcast(message, prefix="MSG"):
    """
    Mesajları belirli bir formatta şifreleyip herkese atar.
    MSG: Normal mesaj
    INFO: Sistem mesajı (katıldı/ayrıldı)
    """
    full_msg = f"{prefix}:{message}"
    encrypted_msg = cipher.encrypt(full_msg.encode('utf-8'))
    
    for client in clients:
        try:
            client.send(encrypted_msg)
        except:
            pass

def handle(client):
    while True:
        try:
            # Şifreli mesajı al
            encrypted_message = client.recv(1024)
            # Çöz ve dağıt (Prefix ekleyerek: "MSG:Ahmet: Merhaba")
            msg_content = cipher.decrypt(encrypted_message).decode('utf-8')
            broadcast(msg_content, prefix="MSG")
        except:
            if client in clients:
                index = clients.index(client)
                clients.remove(client)
                client.close()
                nickname = nicknames[index]
                nicknames.remove(nickname)
                
                # Ayrıldı bilgisini gönder
                broadcast(f"{nickname} sohbete veda etti.", prefix="INFO")
                # Listeyi güncelle
                broadcast_list()
                print(f"{nickname} ayrıldı.")
            break

def receive():
    print(f"Sunucu {PORT} portunda dinliyor...")
    while True:
        client, address = server.accept()
        print(f"Bağlantı: {str(address)}")

        # Kullanıcı adını al
        client.send(cipher.encrypt("NICK".encode('utf-8')))
        try:
            encrypted_nick = client.recv(1024)
            nickname = cipher.decrypt(encrypted_nick).decode('utf-8')
            
            nicknames.append(nickname)
            clients.append(client)

            print(f"Kullanıcı: {nickname}")

            # 1. Katıldı mesajı at
            broadcast(f"{nickname} aramıza katıldı!", prefix="INFO")
            
            # 2. Online listesini güncelle
            broadcast_list()

            thread = threading.Thread(target=handle, args=(client,))
            thread.start()
        except:
            print("Bağlantı sırasında hata.")
            client.close()

if __name__ == "__main__":
    receive()