import sys
import sqlite3
import requests
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QTextEdit, QPushButton, QTabWidget, QTextBrowser, QDesktopWidget, QLineEdit)

from PyQt5.QtGui import QColor
from PyQt5.QtCore import QThread,pyqtSignal


api_key="AIzaSyA6fVKD14A_83W7GQjhIyaThMRyUquxSSM"
api_url=f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"

def init_db():
    conn=sqlite3.connect("history.db")
    c=conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS history 
                (type TEXT, input TEXT, result TEXT, timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)''')

    conn.commit()
    conn.close()


class GeminiThread(QThread):
    result = pyqtSignal(str, str)

    def __init__(self, prompt, mode):
        super().__init__()
        self.prompt = prompt
        self.mode = mode

    def run(self):
        headers = {
            'Content-Type': 'application/json'
        }
        data = {
            "contents": [{
                "parts": [{"text": self.prompt}]
            }],
            "generationConfig": {"maxOutputTokens": 150}
        }

        try:
            response = requests.post(api_url, json=data, headers=headers)
            response.raise_for_status()
            result_text = response.json()['candidates'][0]['content']['parts'][0]['text']
            self.result.emit(result_text, "")
        except requests.exceptions.RequestException as e:
            self.result.emit("", f"Hata oluştu: {e}")


class Dream(QMainWindow):
    def __init__(self):
        super().__init__()
        init_db()
        self.history = self.load_history()
        self.init_ui()
        self.apply_styles()

    def init_ui(self):
        self.setWindowTitle("DreamInterpreter")
        screen = QApplication.primaryScreen()
        screen_size = screen.size()
        self.resize(screen_size.width() // 2, screen_size.height() // 2)


        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)

        self.tab1 = QWidget()
        self.tabs.addTab(self.tab1, "Rüya Gir")
        layout1=QVBoxLayout()

        self.ruya_input = QTextEdit()
        self.ruya_input.setPlaceholderText("Rüyanı buraya yaz")
        layout1.addWidget(self.ruya_input)

        self.ruya_button = QPushButton("Yorumla")
        self.ruya_button.clicked.connect(self.ruya_yorumla)
        layout1.addWidget(self.ruya_button)

        self.ruya_result = QTextBrowser()
        self.ruya_result.setHtml("<b>Rüyanın yorumu burada görünecek<b>")
        layout1.addWidget(self.ruya_result)


        self.tab1.setLayout(layout1)



        self.tab2 = QWidget()
        self.tabs.addTab(self.tab2,"Gelecek Tahmini")
        layout2=QVBoxLayout()
        self.tahmin_input = QTextEdit()
        self.tahmin_input.setPlaceholderText("Gelecekle ilgili bir soru sor")
        layout2.addWidget(self.tahmin_input)

        self.tahmin_button = QPushButton("Tahmin Et")
        self.tahmin_button.clicked.connect(self.tahmin_et)
        layout2.addWidget(self.tahmin_button)

        self.tahmin_result = QTextBrowser()
        self.tahmin_result.setHtml("<b>Tahmin burada görünecek<b>")
        layout2.addWidget(self.tahmin_result)

        self.tab2.setLayout(layout2)


        self.tab3 = QWidget()
        self.tabs.addTab(self.tab3,"Geçmiş")
        layout3=QVBoxLayout()

        self.history_browser = QTextBrowser()
        layout3.addWidget(self.history_browser)

        self.clear_button=QPushButton("Geçmişi sil")
        self.clear_button.clicked.connect(self.clear_history)
        layout3.addWidget(self.clear_button)
        self.tab3.setLayout(layout3)
        self.update_history()

    def apply_styles(self):
        # Modern tasarım için stil sayfası
        style = """
               QMainWindow {
                   background-color: #F0F4F8;
               }
               QTabWidget::pane {
                   border: 1px solid #D3DCE6;
                   background: #FFFFFF;
                   border-radius: 8px;
               }
               QTabBar::tab {
                   background: #E1E8ED;
                   border: 1px solid #D3DCE6;
                   padding: 8px 16px;
                   margin-right: 2px;
                   border-top-left-radius: 6px;
                   border-top-right-radius: 6px;
               }
               QTabBar::tab:selected {
                   background: #4A90E2;
                   color: #FFFFFF;
                   border-bottom: 1px solid #4A90E2;
               }
               QTextEdit, QTextBrowser {
                   border: 1px solid #D3DCE6;
                   border-radius: 6px;
                   padding: 8px;
                   background: #FFFFFF;
                   box-shadow: 0 2px 4px rgba(0,0,0,0.1);
               }
               QPushButton {
                   background-color: #4A90E2;
                   color: #FFFFFF;
                   border: none;
                   padding: 8px 16px;
                   border-radius: 6px;
                   font-weight: bold;
                   box-shadow: 0 2px 4px rgba(0,0,0,0.2);
               }
               QPushButton:hover {
                   background-color: #357ABD;
               }
               QPushButton:disabled {
                   background-color: #A0B4CC;
               }
           """
        self.setStyleSheet(style)

    def ruya_yorumla(self):
        ruya=self.ruya_input.toPlainText().strip()
        if not ruya:
            self.ruya_result.setHtml("<b>Lütfen bir rüya yaz<b>")
            return
        self.ruya_button.setEnabled(False)
        self.ruya_result.setHtml("<b>Yükleniyor..<b>")
        prompt=f"Kullanıcı şu rüyayı gördü '{ruya}'. Bu rüyanın anlamını eülencelii yaratıcı ve olumlu bir şekilde yorumla. Kısa ve ilgi çekici olsun."
        self.thread=GeminiThread(prompt,"ruya")
        self.thread.result.connect(self.ruya_sonuc_goster)
        self.thread.start()

    def tahmin_et(self):
        tahmin = self.tahmin_input.toPlainText().strip()
        if not tahmin:
            self.tahmin_result.setHtml("<b>Lütfen bir rüya yaz<b>")
            return
        self.tahmin_button.setEnabled(False)
        self.tahmin_result.setHtml("<b>Yükleniyor..<b>")
        prompt = f"Kullanıcı şu soruyu sordu '{tahmin}'. Bu soruya  eğlencelii yaratıcı ve olumlu bir şekilde yorumla. Kısa ve ilgi çekici olsun."
        self.thread = GeminiThread(prompt, "tahmin")
        self.thread.result.connect(self.tahmin_sonuc_goster)
        self.thread.start()

    def clear_history(self):
        conn = sqlite3.connect("history.db")
        c = conn.cursor()
        c.execute("DELETE FROM history")
        conn.commit()
        conn.close()
        self.history = []
        self.update_history()

    def ruya_sonuc_goster(self,result,error):
        self.ruya_button.setEnabled(True)
        if error:
            self.ruya_result.setHtml(f"<b>{error}</b>")
            return
        ruya=self.ruya_input.toPlainText().strip()
        self.save_history("Rüya",ruya,result)
        self.history.insert(0, ("Rüya", ruya, result))
        self.update_history()
        self.ruya_result.setHtml(f"<h3>Rüya yorumu</h3><p>{result}</p>")

    def tahmin_sonuc_goster(self,result,error):
        self.tahmin_button.setEnabled(True)
        if error:
            self.tahmin_result.setHtml(f"<b>{error}</b>")
            return
        tahmin=self.tahmin_input.toPlainText().strip()
        self.save_history("Tahmin",tahmin,result)
        self.history.insert(0,("Tahmin",tahmin,result))
        self.update_history()
        self.tahmin_result.setHtml(f"<h3>Gelecek Yorumu</h3><p>{result}</p>")

    def save_history(self,type_,input_,result):
        conn=sqlite3.connect("history.db")
        c=conn.cursor()
        c.execute("INSERT INTO history (type, input, result) VALUES (?,?,?)",(type_,input_,result))
        conn.commit()
        conn.close()

    def load_history(self):
        conn=sqlite3.connect("history.db")
        c=conn.cursor()
        c.execute("SELECT type, input, result FROM history ORDER BY timestamp DESC")
        history=c.fetchall()
        conn.close()
        return history

    def update_history(self):
        html="<h2>Geçmiş</h2>"
        if not self.history:
            html+="<p>Henüz kayıt yok</p>"

        for tip,giris,sonuc in self.history:
            html+=f"<b>{tip}:</b>{giris}<br><b>Sonuç:</b>{sonuc}<br><hr>"
        self.history_browser.setHtml(html)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = Dream()
    window.show()
    sys.exit(app.exec_())
