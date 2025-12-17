import customtkinter as ctk
import socket
import threading
from cryptography.fernet import Fernet
import os
from tkinter import messagebox

# --- TEMA AYARLARI ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ClientGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Gizli Ağ Mesajlaşması")
        self.geometry("400x500")
        self.resizable(False, False)

        self.client = None
        self.running = True
        self.cipher = None
        self.nickname = ""

        # Anahtar Kontrolü
        if not self.load_key():
            return

        self.create_login_ui()

    def load_key(self):
        if not os.path.exists("secret.key"):
            messagebox.showerror("Hata", "'secret.key' dosyası bulunamadı!")
            self.destroy()
            return False
        with open("secret.key", "rb") as f:
            key = f.read()
        self.cipher = Fernet(key)
        return True

    # --- GİRİŞ EKRANI ---
    def create_login_ui(self):
        self.frame_login = ctk.CTkFrame(self)
        self.frame_login.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self.frame_login, text="GÜVENLİ GİRİŞ", font=("Arial", 20, "bold")).pack(pady=40)

        self.entry_nick = ctk.CTkEntry(self.frame_login, placeholder_text="Kullanıcı Adı")
        self.entry_nick.pack(pady=10, fill="x")

        self.entry_ip = ctk.CTkEntry(self.frame_login, placeholder_text="Sunucu IP Adresi")
        self.entry_ip.pack(pady=10, fill="x")
        self.entry_ip.insert(0, "localhost")

        ctk.CTkButton(self.frame_login, text="SOHBETE GİR", command=self.connect_to_server).pack(pady=30, fill="x")

    # --- SOHBET EKRANI (YENİ TASARIM) ---
    def create_chat_ui(self):
        self.frame_login.destroy()
        self.geometry("900x600") # Geniş ekran
        self.resizable(True, True)

        # -- ANA PANEL --
        # Grid sistemi kullanacağız: Sol taraf sohbet, Sağ taraf liste
        self.grid_columnconfigure(0, weight=3) # Sohbet alanı geniş
        self.grid_columnconfigure(1, weight=1) # Liste alanı dar
        self.grid_rowconfigure(0, weight=1)    # Üst kısım esnek
        self.grid_rowconfigure(1, weight=0)    # Alt kısım (input) sabit

        # 1. SOL TARA - SOHBET ALANI
        self.chat_box = ctk.CTkTextbox(self, state="disabled", font=("Consolas", 14))
        self.chat_box.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # 2. SAĞ TARAF - ONLİNE LİSTESİ
        self.list_frame = ctk.CTkFrame(self, fg_color="#2b2b2b")
        self.list_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")

        ctk.CTkLabel(self.list_frame, text="ONLINE KİŞİLER", font=("Arial", 12, "bold"), text_color="#2ecc71").pack(pady=10)
        
        self.online_box = ctk.CTkTextbox(self.list_frame, state="disabled", font=("Arial", 14))
        self.online_box.pack(fill="both", expand=True, padx=5, pady=5)

        # 3. ALT KISIM - MESAJ GİRİŞİ
        self.footer = ctk.CTkFrame(self, height=60, fg_color="transparent")
        self.footer.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="ew")

        self.entry_msg = ctk.CTkEntry(self.footer, placeholder_text="Mesajınızı yazın...")
        self.entry_msg.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_msg.bind("<Return>", self.send_message)

        self.btn_send = ctk.CTkButton(self.footer, text="GÖNDER", width=100, command=self.send_message)
        self.btn_send.pack(side="right")

        # Hoşgeldin mesajını yerel olarak yaz
        self.write_log(f"--- Bağlantı Başarılı ---\nGiriş Yapıldı. İsim: {self.nickname}\n", "yellow")

    # --- AĞ İŞLEMLERİ ---
    def connect_to_server(self):
        ip = self.entry_ip.get()
        port = 55555
        self.nickname = self.entry_nick.get()

        if not self.nickname or not ip:
            messagebox.showwarning("Uyarı", "Alanları doldurunuz.")
            return

        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((ip, port))

            # Arayüzü oluştur
            self.create_chat_ui()
            
            # Dinlemeyi başlat
            threading.Thread(target=self.receive_message, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Hata", f"Bağlanılamadı!\n{e}")

    def receive_message(self):
        while self.running:
            try:
                message = self.client.recv(1024)
                if not message: break
                
                # Şifre çözme
                decrypted = self.cipher.decrypt(message).decode('utf-8')

                # PROTOKOL AYRIŞTIRMA (NICK, MSG, INFO, LIST)
                
                if decrypted == 'NICK':
                    # Sunucu isim istedi, şifreleyip gönder ama EKRANA YAZMA
                    encrypted_nick = self.cipher.encrypt(self.nickname.encode('utf-8'))
                    self.client.send(encrypted_nick)
                
                elif decrypted.startswith("LIST:"):
                    # Online listesi geldi: "LIST:Ali,Veli,Ahmet"
                    users = decrypted[5:].split(",") # LIST: kısmını at
                    self.update_online_list(users)

                elif decrypted.startswith("INFO:"):
                    # Sistem mesajı: "INFO:Ahmet katıldı"
                    msg_content = decrypted[5:]
                    self.write_log(f"> {msg_content}", "cyan")

                elif decrypted.startswith("MSG:"):
                    # Normal mesaj: "MSG:Ahmet: Selam"
                    msg_content = decrypted[4:]
                    self.write_log(msg_content)

            except:
                self.write_log("--- Bağlantı Koptu ---", "red")
                self.client.close()
                break

    def send_message(self, event=None):
        msg = self.entry_msg.get()
        if not msg: return

        # Format: "Kullanıcı: Mesaj"
        full_msg = f"{self.nickname}: {msg}"
        
        try:
            encrypted_msg = self.cipher.encrypt(full_msg.encode('utf-8'))
            self.client.send(encrypted_msg)
            self.entry_msg.delete(0, "end")
        except:
            self.write_log("Mesaj gönderilemedi.", "red")

    def write_log(self, text, color=None):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", text + "\n")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")

    def update_online_list(self, users):
        """Sağ taraftaki kutuyu temizleyip yeni listeyi yazar"""
        self.online_box.configure(state="normal")
        self.online_box.delete("1.0", "end")
        
        for user in users:
            self.online_box.insert("end", f"• {user}\n")
            
        self.online_box.configure(state="disabled")

    def on_closing(self):
        self.running = False
        if self.client: self.client.close()
        self.destroy()

if __name__ == "__main__":
    app = ClientGUI()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()