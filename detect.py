import mss
import numpy as np
import cv2
import time
import pygetwindow as gw

target = cv2.imread("target.png", cv2.IMREAD_UNCHANGED)
if target is None:
    raise FileNotFoundError("Imagem 'target.png' não encontrada ou inválida.")
if target.shape[2] == 4:
    target = cv2.cvtColor(target, cv2.COLOR_BGRA2BGR)

with mss.mss() as sct:
    monitores = sct.monitors
    fps = 15
    intervalo = 1 / fps

    videos = []
    for i in range(1, len(monitores)):
        largura = monitores[i]["width"]
        altura = monitores[i]["height"]
        fourcc = cv2.VideoWriter_fourcc(*"XVID")
        videos.append(cv2.VideoWriter(f"captura_monitor{i}.avi", fourcc, fps, (largura, altura)))

    tempo_inicio = time.time()
    duracao_segundos = 60
    tempo_log = tempo_inicio

    with open("janela_ativa.txt", "w", encoding="utf-8") as log:
        while True:
            frame_time = tempo_inicio + ((time.time() - tempo_inicio) // intervalo + 1) * intervalo
            for i in range(1, len(monitores)):
                screenshot = sct.grab(monitores[i])
                img = np.array(screenshot)
                img_bgr = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

                result = cv2.matchTemplate(img_bgr, target, cv2.TM_CCOEFF_NORMED)
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

                if max_val > 0.8:
                    h, w = target.shape[:2]
                    cv2.rectangle(img_bgr, max_loc, (max_loc[0] + w, max_loc[1] + h), (0, 255, 0), 2)

                videos[i-1].write(img_bgr)

            if time.time() - tempo_log >= 1:
                janela = gw.getActiveWindow()
                if janela:
                    log.write(f"{time.strftime('%H:%M:%S')} - {janela.title}\n")
                else:
                    log.write(f"{time.strftime('%H:%M:%S')} - Nenhuma janela ativa\n")
                tempo_log = time.time()

            if time.time() - tempo_inicio > duracao_segundos:
                break

            # Espera até o próximo frame
            sleep_time = frame_time - time.time()
            if sleep_time > 0:
                time.sleep(sleep_time)

    for video in videos:
        video.release()