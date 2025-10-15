# EXP Bot Automation Script

A Python-based automation script demonstrating process automation, image recognition, and keyboard control in a desktop application environment.  
The project was created for educational purposes — to explore multi-threaded automation, computer vision, and OCR techniques.

---

## 🚀 Features

- Automated detection of visual elements using **OpenCV** and **template matching**  
- Text recognition from screen regions using **Tesseract OCR (pytesseract)**  
- Simulation of keyboard and mouse actions via **pyautogui** and **pynput**  
- Multi-threaded execution to monitor health/mana levels and trigger actions  
- Automatic recovery routines and event-driven responses  
- Window focus and control using **pygetwindow**

---

## 🧠 Technologies

- **Python 3.x**
- `OpenCV`
- `PIL / ImageGrab`
- `mss`
- `pytesseract`
- `pyautogui`
- `pynput`
- `keyboard`
- `threading`, `re`, `numpy`, `time`, `os`

---

## ⚙️ How It Works

1. The script continuously captures defined screen regions to analyze visual data.  
2. Uses template matching and color comparison to detect specific elements.  
3. Reads numeric values (like HP/MP indicators) using OCR.  
4. Automatically triggers key or mouse actions when certain thresholds are met.  
5. Runs multiple monitoring and control threads simultaneously.  

> 🧩 **Note:** The project is intended for educational and research purposes related to computer vision and process automation.

---

## 📂 Structure
EXP_BOT_GIT.py # Main automation script
/assets/hp_templates # Folder with HP templates
/assets/pe_templates # Folder with MP templates

---

## 🧑‍💻 Author

Developed by **Kamil Drzewiecki**  
Focus areas: Data Science, Automation, Machine Learning  
📧 [[LinkedIn](https://www.linkedin.com/in/kamil-drzewiecki-ds/) / [GitHub](https://github.com/Drzewkam)]
