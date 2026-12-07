from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from datetime import date, timedelta, datetime
import json
import os
import calendar

MONTHS_RU = ["Январь", "Февраль", "Март", "Апрель", "Май", "Июнь",
             "Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
DAYS_FULL_RU = ["Понедельник", "Вторник", "Среда", "Четверг",
                "Пятница", "Суббота", "Воскресенье"]


class MedApp(App):
    def build(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")

        self.meds = self.load_data()
        self.user_name = self.load_name()
        today = date.today()
        self.view_year = today.year
        self.view_month = today.month
        self.selected_date = today
        self.current_meal_time = "Завтрак"
        self.selected_med = None
        self.history_filter = "Все лекарства"

        root = BoxLayout(orientation='vertical', padding=10, spacing=6)

        # --- Приветствие по имени ---
        self.greeting_label = Label(
            text=f"Здравствуйте, {self.user_name}!" if self.user_name else "",
            size_hint_y=None, height=28, bold=True
        )
        root.add_widget(self.greeting_label)

        # --- Вкладки ---
        tabs = BoxLayout(size_hint_y=None, height=40, spacing=5)
        self.tab_cal_btn = Button(text="Календарь", background_color=(0.2, 0.6, 1, 1))
        self.tab_hist_btn = Button(text="История")
        self.tab_cal_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
