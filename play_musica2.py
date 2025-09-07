import tkinter as tk
import os
import pygame
from PIL import Image, ImageTk
from mutagen.id3 import ID3
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# --- CONFIGURAÇÕES ---
# O tema 'superhero' tem um visual escuro e moderno.
# Você pode experimentar outros, como 'cosmo', 'solar' ou 'cyborg'.
THEME = "superhero"
MUSIC_FOLDER = "musicas"  # Pasta onde você coloca seus arquivos MP3

# Inicializar pygame mixer
pygame.mixer.init()

# Carregar músicas da pasta
musicas = [f for f in os.listdir(MUSIC_FOLDER) if f.endswith(".mp3")]
indice_atual = 0
tocando = False
capa_img = None  # Para armazenar a imagem da capa


def carregar_musica():
    """Carrega a música atual no mixer do pygame e atualiza a interface."""
    global indice_atual, capa_img
    caminho = os.path.join(MUSIC_FOLDER, musicas[indice_atual])

    # Carregar música no pygame
    pygame.mixer.music.load(caminho)
    label_nome.config(text=musicas[indice_atual].replace(".mp3", ""))

    # --- Tentar extrair capa da música ---
    try:
        tags = ID3(caminho)
        for tag in tags.values():
            if tag.FrameID == "APIC":  # Capa do álbum
                capa_data = tag.data
                
                # Usar um arquivo temporário para a imagem
                with open("temp_cover.jpg", "wb") as img_out:
                    img_out.write(capa_data)

                # Redimensionar e exibir a imagem
                img = Image.open("temp_cover.jpg").resize((150, 150))
                capa_img = ImageTk.PhotoImage(img)
                canvas.delete("all")
                canvas.create_image(75, 75, image=capa_img)
                break
        else:
            mostrar_placeholder()
    except Exception as e:
        print(f"Erro ao carregar a capa: {e}")
        mostrar_placeholder()


def mostrar_placeholder():
    """Exibe o quadrado cinza caso a música não tenha capa."""
    global capa_img
    capa_img = None
    canvas.delete("all")
    canvas.create_rectangle(0, 0, 150, 150, fill="lightgray", outline="darkgray")
    canvas.create_text(75, 75, text="Sem Capa", fill="black", font=("Helvetica", 12))


def play_pause():
    """Alterna entre tocar e pausar a música."""
    global tocando
    if not tocando:
        pygame.mixer.music.unpause() if pygame.mixer.music.get_busy() else pygame.mixer.music.play()
        tocando = True
        btn_play.config(text="⏸")  # Botão de pausa
    else:
        pygame.mixer.music.pause()
        tocando = False
        btn_play.config(text="▶")  # Botão de play


def voltar():
    """Retorna à música anterior na lista."""
    global indice_atual, tocando
    tocando = False
    indice_atual = (indice_atual - 1) % len(musicas)
    carregar_musica()
    play_pause()


def avancar():
    """Avança para a próxima música na lista."""
    global indice_atual, tocando
    tocando = False
    indice_atual = (indice_atual + 1) % len(musicas)
    carregar_musica()
    play_pause()


# Criar a janela principal com o tema ttkbootstrap
root = ttk.Window(title="Player de Música", themename=THEME)
root.geometry("300x400")

# Frame principal para organizar os widgets
frame = ttk.Frame(root, padding=20)
frame.pack(fill=BOTH, expand=YES)

# ---- Área da capa (Canvas) ----
canvas = tk.Canvas(frame, width=150, height=150, highlightthickness=0)
canvas.pack(pady=10)

# ---- Nome da música (Label) ----
label_nome = ttk.Label(frame, text="Nenhuma música carregada", font=("Arial", 12))
label_nome.pack(pady=10)

# ---- Botões de controle (Frame) ----
controls_frame = ttk.Frame(frame)
controls_frame.pack(pady=10)

# O texto "Voltar" e "Avançar" foi removido para deixar apenas os símbolos
btn_voltar = ttk.Button(controls_frame, text="⏮", command=voltar, bootstyle="info", width=3)
btn_voltar.grid(row=0, column=0, padx=5)

# O texto foi alterado para ser apenas o símbolo para um visual mais limpo
btn_play = ttk.Button(controls_frame, text="▶", command=play_pause, bootstyle="success-rgb", width=3)
btn_play.grid(row=0, column=1, padx=5)

# O texto "Avançar" foi removido para deixar apenas os símbolos
btn_avancar = ttk.Button(controls_frame, text="⏭", command=avancar, bootstyle="info", width=3)
btn_avancar.grid(row=0, column=2, padx=5)


# Carregar a primeira música ao iniciar
if musicas:
    carregar_musica()
else:
    mostrar_placeholder()
    label_nome.config(text="Nenhuma música encontrada")

root.mainloop()
