import os
import subprocess
import threading
import chardet
from tkinter import Tk, Listbox, Scrollbar, END, SINGLE, Label
from tkinterdnd2 import DND_FILES, TkinterDnD

from babelfish import Language
from subliminal import download_best_subtitles, scan_video, save_subtitles

# ---------------------------------------------------------
# PODEŠAVANJA
# ---------------------------------------------------------
JEZICI_DOMACI = [Language('srp'), Language('hrv'), Language('bos')]
JEZIK_ENGLESKI = Language('eng')

VIDEO_EKSTENZIJE = ('.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv')
# ---------------------------------------------------------


def popravi_enkoding(srt_putanja):
    """
    Sređuje enkoding u UTF-8 sa BOM oznakom radi tačnog prikaza naših slova.
    """
    if not os.path.exists(srt_putanja):
        return

    try:
        with open(srt_putanja, 'rb') as f:
            sirovi_podaci = f.read()

        detekcija = chardet.detect(sirovi_podaci)
        korisceni_enkoding = detekcija['encoding'] or 'cp1250'

        if korisceni_enkoding.lower() in ['utf-8-sig', 'utf-8']:
            return

        try:
            tekst = sirovi_podaci.decode(korisceni_enkoding)
        except Exception:
            tekst = sirovi_podaci.decode('cp1250', errors='replace')

        with open(srt_putanja, 'w', encoding='utf-8-sig') as f:
            f.write(tekst)

    except Exception:
        pass


def sinhronizuj_preko_alass(srpski_srt, engleski_srt, log_func):
    """
    Sinhronizuje srpski titl spram engleskog koristeći ALASS motor.
    Sintaksa: alass reference.srt incorrect.srt output.srt
    """
    log_func("   -> Pokrećem ALASS hiruršku sinhronizaciju...")
    temp_srt = srpski_srt + ".synced.srt"

    komanda = [
        "alass",
        engleski_srt,
        srpski_srt,
        temp_srt
    ]

    try:
        result = subprocess.run(komanda, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

        if result.returncode == 0 and os.path.exists(temp_srt):
            os.replace(temp_srt, srpski_srt)
            popravi_enkoding(srpski_srt)
            log_func("   [✔] ALASS: Titl je savršeno sinhronizovan u milisekundu!")
            return True
        else:
            err_msg = result.stderr.strip() if result.stderr else "Neuspešna obrada"
            log_func(f"   [!] ALASS greška: {err_msg}")
            if os.path.exists(temp_srt):
                os.remove(temp_srt)
            return False

    except FileNotFoundError:
        log_func("   [!] Greška: 'alass.exe' nije pronađen! Ubaci alass.exe u folder sa skriptom.")
        return False
    except Exception as e:
        log_func(f"   [!] Izuzetak pri sinhronizaciji: {e}")
        if os.path.exists(temp_srt):
            os.remove(temp_srt)
        return False


def obradi_video_fajl(video_putanja, log_func):
    naziv_fajla = os.path.basename(video_putanja)
    log_func(f"Pretražujem baze za: {naziv_fajla}...")

    try:
        video = scan_video(video_putanja)
        osnovna_putanja = os.path.splitext(video_putanja)[0]
        srpski_srt_putanja = osnovna_putanja + ".srt"

        # 1. FAZA: Skidanje domaćeg titla
        domaci_nadjen = False
        for jezik in JEZICI_DOMACI:
            log_func(f" Tražim domaći [{jezik.name.upper()}] prevod...")
            titlovi = download_best_subtitles({video}, {jezik})

            if titlovi[video]:
                sub = titlovi[video][0]
                save_subtitles(video, [sub])

                generisane_putanje = [
                    osnovna_putanja + f".{jezik.alpha2}.srt", 
                    osnovna_putanja + f".{jezik.alpha3}.srt"
                ]
                for p in generisane_putanje:
                    if os.path.exists(p) and p != srpski_srt_putanja:
                        if os.path.exists(srpski_srt_putanja):
                            os.remove(srpski_srt_putanja)
                        os.rename(p, srpski_srt_putanja)

                log_func(f" [✔] Skinut [{jezik.name.capitalize()}] titl.")
                domaci_nadjen = True
                break

        if not domaci_nadjen or not os.path.exists(srpski_srt_putanja):
            log_func(f" [X] Nije pronađen nijedan domaći prevod za: {naziv_fajla}")
            return

        popravi_enkoding(srpski_srt_putanja)

        # 2. FAZA: Skidanje engleskog titla kao tajming reference
        log_func(" Tražim [ENGLISH] titl za tačan tajming...")
        titlovi_eng = download_best_subtitles({video}, {JEZIK_ENGLESKI})

        if titlovi_eng[video]:
            sub_eng = titlovi_eng[video][0]
            save_subtitles(video, [sub_eng])

            moguci_eng_fajlovi = [
                osnovna_putanja + ".en.srt",
                osnovna_putanja + ".eng.srt"
            ]

            proucen_eng_fajl = None
            for eng_p in moguci_eng_fajlovi:
                if os.path.exists(eng_p) and eng_p != srpski_srt_putanja:
                    proucen_eng_fajl = eng_p
                    break

            if proucen_eng_fajl:
                popravi_enkoding(proucen_eng_fajl)
                log_func(" [✔] Engleski titl je spreman. Pokrećem ALASS poravnanje...")

                # 3. FAZA: ALASS sinhronizacija
                sinhronizuj_preko_alass(srpski_srt_putanja, proucen_eng_fajl, log_func)

                # Brisanje engleskog titla
                if os.path.exists(proucen_eng_fajl):
                    os.remove(proucen_eng_fajl)
            else:
                log_func("   [!] Nije lociran fajl engleskog titla na disku.")
        else:
            log_func("   [!] Engleski titl nije pronađen za referencu.")

    except Exception as e:
        log_func(f" [X] Greška pri obradi {naziv_fajla}: {e}")


class DragAndDropApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()

        self.title("Multi-Site Skidač & Auto-Sync Titlova v6.0 (ALASS Engine)")
        self.geometry("720x520")

        self.label = Label(
            self, 
            text="Prevuci video fajlove ovde:\n(SR/HR/BS titl + ALASS milisekundni tajming match)", 
            font=("Arial", 10, "bold")
        )
        self.label.pack(pady=10)

        self.listbox = Listbox(self, selectmode=SINGLE, font=("Consolas", 9))
        self.listbox.pack(fill="both", expand=True, padx=10, pady=5)

        self.scrollbar = Scrollbar(self.listbox)
        self.scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.listbox.yview)

        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.obradi_drop)

    def log(self, poruka):
        self.listbox.insert(END, poruka)
        self.listbox.see(END)

    def obradi_drop(self, event):
        raw_paths = self.splitlist(event.data)
        fajlovi_za_obradu = []

        for p in raw_paths:
            p = p.strip('{}')
            if os.path.isfile(p) and p.lower().endswith(VIDEO_EKSTENZIJE):
                fajlovi_za_obradu.append(p)
            elif os.path.isdir(p):
                for root, _, files in os.walk(p):
                    for f in files:
                        if f.lower().endswith(VIDEO_EKSTENZIJE):
                            fajlovi_za_obradu.append(os.path.join(root, f))

        if not fajlovi_za_obradu:
            self.log("Nije pronađen nijedan podržani video fajl.")
            return

        threading.Thread(target=self.pokreni_skidanje, args=(fajlovi_za_obradu,), daemon=True).start()

    def pokreni_skidanje(self, fajlovi):
        self.log(f"--- Započinjem obradu {len(fajlovi)} video fajla/ova ---")
        for f in fajlovi:
            obradi_video_fajl(f, self.log)
        self.log("--- Sve je završeno! ---")


if __name__ == "__main__":
    app = DragAndDropApp()
    app.mainloop()