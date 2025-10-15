from pynput.keyboard import Controller, Key
import time
import pygetwindow as gw
import threading
import pyautogui
from PIL import ImageGrab, ImageOps
import pytesseract
import keyboard
import random
import re
import os
import cv2
import numpy as np
import mss

# Inicjalizacja kontrolera klawiatury
keyboard_controller = Controller()

# Flaga do zatrzymywania i pauzowania wątków
stop_threads = False
pause_threads = False  # Flaga do wstrzymywania wątków
# Zmienna globalna do śledzenia liczby śmierci
death_count = 0

x1_hp, y1_hp, x2_hp, y2_hp = 1203, 1005, 1233, 1036
x1_pe, y1_pe, x2_pe, y2_pe = 1234, 1007, 1265, 1037
x1_eq, y1_eq, x2_eq, y2_eq = 2402, 679, 2559, 975
X_slot_hp, y_slot_hp = 1215, 1019
X_slot_pe, y_slot_pe = 1246, 1021

# Folder, z którego chcesz pobrać wszystkie obrazy
folder_path_hp = 'X'
folder_path_pe = 'X'

# Tworzymy listę, aby przechowywać wszystkie inne obrazy
hp_templates = []
pe_templates = []

# Przeglądamy wszystkie pliki w folderze
def make_list(list, folder_path):
    for filename in os.listdir(folder_path):
        # Jeśli plik ma rozszerzenie .png lub .bmp i nie znajduje się na liście wykluczonych
        if filename.endswith('.bmp'):
            # Wczytujemy obraz i dodajemy go do listy other_templates
            image_path = os.path.join(folder_path, filename)
            template = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
            if template is not None:
                list.append(template)
                print(f"Wczytano obraz: {filename}")

    print(f"Załadowano {len(list)} szablonów do listy.")
    return list



def grab_screenshot(x1, y1, x2, y2):
    with mss.mss() as sct:
        monitor = {"top": y1, "left": x1, "width": x2 - x1, "height": y2 - y1}
        screenshot = sct.grab(monitor)
        img = np.array(screenshot)
        img_np = img[:, :, :3]
        img_bgr = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)
        return img_np, img_bgr


def template_matching_with_color(img, templates, color_threshold=20):
    img_bgr = cv2.cvtColor(img, cv2.COLOR_RGBA2BGR)  # Konwertuje obraz RGBA na BGR
    best_match = None
    best_position = None
    best_img_with_template = None
    best_score = 0

    for template in templates:
        template_bgr = cv2.cvtColor(template, cv2.COLOR_RGBA2BGR)  # Konwertuje szablon RGBA na BGR

        # Dopasowanie szablonu
        result = cv2.matchTemplate(img_bgr, template_bgr, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)

        threshold = 0.9
        if max_val >= threshold:
            top_left = max_loc
            h, w, _ = template_bgr.shape
            bottom_right = (top_left[0] + w, top_left[1] + h)
            img_with_template = img_bgr.copy()

            # Pobranie regionu z dopasowanego obrazu
            matched_region = img_bgr[top_left[1]:bottom_right[1], top_left[0]:bottom_right[0]]

            # Wyliczenie średniego koloru dla regionu obrazu i szablonu
            avg_color_img = np.mean(matched_region, axis=(0, 1))
            avg_color_template = np.mean(template_bgr, axis=(0, 1))

            # Obliczenie różnicy między średnimi kolorami (Euclidean distance)
            color_diff = np.linalg.norm(avg_color_img - avg_color_template)

            # Jeżeli różnica kolorów jest mniejsza niż threshold, akceptuj dopasowanie
            if color_diff < color_threshold:
                cv2.rectangle(img_with_template, top_left, bottom_right, (0, 255, 0), 2)  # Zielony kontur

                # Sprawdź, czy znalezione dopasowanie jest najlepsze
                if max_val > best_score:
                    best_match = (top_left, bottom_right)
                    best_position = top_left
                    best_img_with_template = img_with_template
                    best_score = max_val

    if best_match:
        return True, best_position, best_img_with_template
    return False, None, img_bgr


def click_and_drag(X_pot, y_pot, X_slot, y_slot):
    
    # Kliknięcie w środek i przeciągnięcie w lewo z prawym przyciskiem myszy
    pyautogui.moveTo(X_pot, y_pot)
    pyautogui.click()
    pyautogui.moveTo(X_slot, y_slot, duration=0.5)
    pyautogui.click()
    
def is_potion_on_pot(x1, y1, x2, y2, templates, X_slot, y_slot):
    
    while True:

        _, img = grab_screenshot(x1, y1, x2, y2)
        template_found, template_position, _ = template_matching_with_color(img, templates)

        if template_found is False:
            _, img_eq = grab_screenshot(x1_eq, y1_eq, x2_eq, y2_eq)
            template_found, template_position, _ = template_matching_with_color(img_eq, templates)
            if template_found is False:
                break
            else:
                print(f"Szablon znaleziony na pozycji: {template_position}")
                X_pot = template_position[0] + x1_eq+52
                y_pot = template_position[1] + y1_eq+5
                click_and_drag(X_pot, y_pot, X_slot, y_slot)
                pyautogui.moveTo(X_slot+100, y_slot-100, duration=0.5)
        else:
            break

# Funkcja do zamknięcia gry
def close_game():
    global death_count, stop_threads, pause_threads
    stop_threads = True
    pause_threads = True
    print("Zamykam grę...")
    
    # Używając pygetwindow
    window = gw.getWindowsWithTitle("GRA")
    if window:
        window[0].close()
    else:
        print("Nie znaleziono okna GRA. Zamknięcie nie powiodło się.")
            
    # Wyłącz skrypt
    os._exit(0)

# Funkcja do aktywacji okna
def activate_window(window_title):
    window = gw.getWindowsWithTitle(window_title)
    if window:
        window[0].activate()
        time.sleep(1)
    else:
        print(f"Nie znaleziono okna o nazwie: {window_title}")

# Funkcja do wstępnego naciśnięcia klawiszy
def press_initial_keys():
    time.sleep(1)
    keyboard_controller.press('k')
    time.sleep(0.5)
    keyboard_controller.release('k')

    time.sleep(0.5)
    random_duration = random.uniform(0.3, 1.5)
    pyautogui.click(1378, 629, clicks=1, interval=0.5, duration=random_duration, tween=pyautogui.easeInOutQuad)

    time.sleep(2)
    keyboard_controller.press('c')
    time.sleep(0.5)
    keyboard_controller.release('c')

    time.sleep(2)
    print('Klikam f1')
    keyboard_controller.press(Key.f1)
    time.sleep(0.5)
    keyboard_controller.release(Key.f1)

    time.sleep(2)
    print('Klikam 3')
    keyboard_controller.press('3')
    time.sleep(0.5)
    keyboard_controller.release('3')

    time.sleep(2)
    print('Klikam 4')
    keyboard_controller.press('4')
    time.sleep(0.5)
    keyboard_controller.release('4')
    time.sleep(2)
    print('Klikam f4')
    keyboard_controller.press(Key.f4)
    time.sleep(0.5)
    keyboard_controller.release(Key.f4)

    time.sleep(1)
    pyautogui.click(1292, 757, clicks=2, interval=0.5, duration=random_duration, tween=pyautogui.easeInElastic)

    time.sleep(1)
    keyboard_controller.press('k')
    time.sleep(0.5)
    keyboard_controller.release('k')

# Funkcja do odczytu poziomu zdrowia z ekranu
def read_health():
    bbox = (183, 488, 267, 504)  # Współrzędne obszaru do odczytu (musisz dostosować)
    screen = ImageGrab.grab(bbox)
    gray = ImageOps.grayscale(screen)

    custom_config = r'--psm 7 -c tessedit_char_whitelist=0123456789/'
    text = pytesseract.image_to_string(gray, config=custom_config)
    return text.strip()

# Funkcja do obsługi wskrzeszenia, jeśli zdrowie spadnie do 0
def handle_revive():
    global death_count, stop_threads, pause_threads
    pause_threads = True  # Zatrzymaj inne funkcje

    print("Zdrowie spadło do 0, klikam wskrześ...")
    
    # Kliknij przycisk "Wskrześ" 5 razy z odstępem 1 sekundy
    for _ in range(7):
        pyautogui.click(160, 109)  # Współrzędne przycisku wskrześ (musisz dostosować)
        time.sleep(1)
    death_count += 1

    print(f"Wskrzeszono, kontynuacja... Liczba śmierci {death_count}")

    if death_count >= 3:
        print("Postać umarła 3 razy. Wyłączam skrypt i zamykam grę.")
        close_game()  # Zamknij grę i wyłącz skrypt
    else:
        # Przytrzymanie klawisza 'w' przez 4 sekundy
        print("Przytrzymuję klawisz 'w' przez 4 sekundy...")
        keyboard_controller.press('w')
        time.sleep(4)
        keyboard_controller.release('w')

        time.sleep(20)
        print('Klikam f1')
        keyboard_controller.press(Key.f1)
        time.sleep(0.5)
        keyboard_controller.release(Key.f1)

        time.sleep(2)
        print('Klikam 3')
        keyboard_controller.press('3')
        time.sleep(0.5)
        keyboard_controller.release('3')

        time.sleep(2)
        print('Klikam 4')
        keyboard_controller.press('4')
        time.sleep(0.5)
        keyboard_controller.release('4')

    
        time.sleep(2)
        print('Klikam f4')
        keyboard_controller.press(Key.f4)
        time.sleep(0.5)
        keyboard_controller.release(Key.f4)

        # Odczekaj 5 sekund przed wznowieniem funkcji
        print("Wznawiam funkcje...")
        time.sleep(5)
        pause_threads = False  # Wznów inne funkcje

        # Ponowne kliknięcie klawisza 'k' jak w funkcji press_initial_keys
        time.sleep(1.5)
        keyboard_controller.press('k')
        time.sleep(0.5)
        keyboard_controller.release('k')

        time.sleep(0.5)
        random_duration = random.uniform(0.3, 1.5)
        pyautogui.click(1378, 629, clicks=1, interval=0.5, duration=random_duration, tween=pyautogui.easeInOutQuad)

        time.sleep(1.5)
        keyboard_controller.press('k')
        time.sleep(0.5)
        keyboard_controller.release('k')


# Funkcja do sprawdzania zdrowia i wskrzeszenia
def monitor_health():
    global stop_threads, pause_threads
    while not stop_threads:
        if pause_threads:
            continue  # Pomiń pętlę, jeśli funkcje są wstrzymane
        
        health_text = read_health()
        try:
            cleaned_text = re.sub("[,.]", '', health_text).replace(' ', '').strip()

            if '/' in cleaned_text:
                current_health, max_health = map(int, cleaned_text.split('/'))
            else:
        
                max_health = cleaned_text[-4:]
                current_health = cleaned_text[:-4]

            health_percentage = int(current_health) / int(max_health)
            
            if current_health == 0:
                handle_revive()  # Jeśli zdrowie spadło do 0, wykonaj wskrzeszenie
            elif health_percentage < 0.65:
                is_potion_on_pot(x1_hp, y1_hp, x2_hp, y2_hp, hp_templates, X_slot_hp, y_slot_hp)
                print(current_health, max_health, health_percentage)
                for _ in range(10):
                    keyboard_controller.press('1')
                    time.sleep(0.2)
                    keyboard_controller.release('1')
                    time.sleep(0.2)
                    
        except ValueError:
            print(f"Nie udało się odczytać poziomu zdrowia: {health_text}")
        
        time.sleep(1)  # Sprawdzaj zdrowie co 1 sekundę

def auto_login():
    global pause_threads
    pause_threads = True  # Zatrzymaj inne funkcje
    
    print("Rozpoczynam procedurę logowania...")

    # Kliknięcie w przycisk "Połącz"
    pyautogui.click(x=1417, y=934, clicks=2, interval=0.5)
    time.sleep(10)  # Czekamy dłużej na załadowanie ekranu

    # Kliknięcie w przycisk "Wejdź do gry"
    pyautogui.click(x=1243, y=933, clicks=2, interval=0.5)
    time.sleep(12)

    # Sprawdzenie, czy pojawił się komunikat z pytaniem "Nie pokazuj tego więcej"
    pyautogui.click(x=925, y=816)
    time.sleep(1)

    # Kliknięcie w przycisk zamykający komunikat
    pyautogui.click(x=1651, y=254, clicks=2, interval=0.5)
    time.sleep(1)

    print("Zalogowano ponownie do gry.")

    # Odczekaj 5 sekund przed wznowieniem funkcji
    print("Wznawiam funkcje...")
    time.sleep(3)
    pause_threads = False  # Wznów inne funkcje
    press_initial_keys()


# Funkcja do odczytu poziomu many z ekranu
def read_mana():
    bbox = (182, 519, 269, 536)  # Współrzędne obszaru do odczytu (musisz dostosować)
    screen = ImageGrab.grab(bbox)
    gray = ImageOps.grayscale(screen)

    custom_config = r'--psm 7 -c tessedit_char_whitelist=0123456789/'
    text = pytesseract.image_to_string(gray, config=custom_config)
    return text.strip()

# Funkcja do sprawdzania many i wciśnięcia klawisza, gdy mana spadnie poniżej 30%
def monitor_mana():
    global stop_threads
    failure_count = 0  # Licznik nieudanych odczytów

    while not stop_threads:
        mana_text = read_mana()
        try:
            # Usuń przecinki, spacje i inne niechciane znaki
            cleaned_text = re.sub("[,.]", '', mana_text).replace(' ', '').strip()
            
            # Podziel tekst na aktualną manę i maksymalną manę
            if '/' in cleaned_text:
                current_mana, max_mana = map(int, cleaned_text.split('/'))
            else:
               
                # max_mana = cleaned_text[-4:]
                # current_mana = cleaned_text[:-4]
                
                max_mana = cleaned_text[-3:]
                current_mana = cleaned_text[:-3]

            mana_percentage = int(current_mana) / int(max_mana)
            
            if mana_percentage < 0.3:
                is_potion_on_pot(x1_pe, y1_pe, x2_pe, y2_pe, pe_templates, X_slot_pe, y_slot_pe)
                print (current_mana, max_mana, mana_percentage)
                for _ in range(2):
                    keyboard_controller.press('2')
                    time.sleep(0.2)
                    keyboard_controller.release('2')
                    time.sleep(0.2)
            
            # Reset licznika po udanym odczycie
            failure_count = 0

        except ValueError:
            print(f"Nie udało się odczytać poziomu many: {mana_text}")
            failure_count += 1  # Zwiększ licznik nieudanych prób
            
            # Sprawdź, czy licznik osiągnął 5
            if failure_count >= 5:
                print("Nie udało się odczytać poziomu many 5 razy z rzędu. Rozpoczynam procedurę ponownego logowania.")
                auto_login()  # Wywołanie funkcji automatycznego logowania
                failure_count = 0  # Resetowanie licznika po logowaniu
                
        time.sleep(5)  # Sprawdzaj poziom many co 5 sekund

# Funkcja do regularnego naciskania klawiszy w określonych odstępach czasu
def press_keys_periodically():
    global stop_threads, pause_threads
    
    # Ustal harmonogram 
    intervals = {
        'f1': 101,  # Co 105 sekund naciśnij 'f1'
        'f3': 17,  # Co 20 sekund naciśnij 'f3'
        'f4': 15,  # Co 15 sekund naciśnij 'f4'
        '3': 76,    # Co 46 sekund naciśnij '3'
        '4': 106    # Co 105 sekundy naciśnij '4'
    }

    # Ustal harmonogram
    # intervals = {
    #     'f4': 108 # Co 20 sekund naciśnij 'f3'
    #     ,'f3': 25 # Co 20 sekund naciśnij 'f3'
    # }
    
    last_press = {key: time.time() for key in intervals}
    
    while not stop_threads:
        if pause_threads:
            continue  # Pomiń pętlę, jeśli funkcje są wstrzymane
        current_time = time.time()
        
        for key, interval in intervals.items():
            if current_time - last_press[key] >= interval:
                last_press[key] = current_time
                if key == 'f1':
                    print(f'Klikam {key}')
                    time.sleep(2)
                    keyboard_controller.press(Key.f1)  
                    time.sleep(0.5)
                    keyboard_controller.release(Key.f1)  
                elif key == 'f3':
                    print(f'Klikam {key}')
                    time.sleep(2)
                    keyboard_controller.press(Key.f3)  
                    time.sleep(0.5)
                    keyboard_controller.release(Key.f3)  
                elif key == 'f4':
                    print(f'Klikam {key}')
                    time.sleep(2)
                    keyboard_controller.press(Key.f4)  
                    time.sleep(0.5)
                    keyboard_controller.release(Key.f4)     
                else:
                    print(f'Klikam {key}')
                    time.sleep(2)
                    keyboard_controller.press(key)  # Użyj stringów dla innych klawiszy, np. '3' lub '4'
                    time.sleep(0.5)
                    keyboard_controller.release(key)
                
        time.sleep(0.2)  # Opóźnienie przed kolejnym sprawdzeniem

# Funkcja do wielokrotnego naciskania klawisza 'z' przez określony czas
def press_z_for_duration():
    global stop_threads, pause_threads
    while not stop_threads:
        if pause_threads:
            continue  # Pomiń pętlę, jeśli funkcje są wstrzymane

        keyboard_controller.press('z')
        time.sleep(0.2)
        keyboard_controller.release('z')
        time.sleep(0.2)

# Główna funkcja do uruchomienia wszystkich wątków
def main():
    global stop_threads
    window_title = "GRA"
    activate_window(window_title)
    make_list(hp_templates, folder_path_hp)
    make_list(pe_templates, folder_path_pe)
    press_initial_keys()  # Uruchomienie początkowych klawiszy na starcie

    # Uruchom wątki
    periodic_thread = threading.Thread(target=press_keys_periodically)
    z_thread = threading.Thread(target=press_z_for_duration)
    health_thread = threading.Thread(target=monitor_health)
    mana_thread = threading.Thread(target=monitor_mana)
    
    periodic_thread.start()
    z_thread.start()
    health_thread.start()
    mana_thread.start()

    # Nasłuchiwanie klawisza 'q' do zatrzymania skryptu
    keyboard.wait('q')
    stop_threads = True  # Ustaw flagę zatrzymania wątków

    periodic_thread.join()
    z_thread.join()
    health_thread.join()
    mana_thread.join()

if __name__ == "__main__":
    main()
