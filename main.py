from kivy.app import App
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image as KivyImage
from kivy.graphics import Color, Rectangle
from datetime import date, timedelta, datetime
import json
import os

# Клавиатура поднимает только нужное, а не ломает экран
try:
    Window.softinput_mode = 'below_target'
except Exception:
    pass

DAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
DAYS_FULL_RU = ["Понедельник", "Вторник", "Среда", "Четверг",
                "Пятница", "Суббота", "Воскресенье"]
MONTHS_RU = ["января", "февраля", "марта", "апреля", "мая", "июня",
             "июля", "августа", "сентября", "октября", "ноября", "декабря"]
MED_TIMES = ("Завтрак", "Обед", "Ужин")

# Палитра: сочная зелёная гамма
ACCENT = (0.36, 0.64, 0.24, 1)     # яркий травяной зелёный
GREEN = (0.24, 0.52, 0.22, 1)      # глубокий зелёный
LIGHT = (0.85, 0.92, 0.78, 1)      # светло-салатовый
MID = (0.62, 0.78, 0.48, 1)        # средний салатовый
DARK = (0.13, 0.20, 0.10, 1)       # тёмный зелёно-серый
WHITE = (1, 1, 1, 1)
PALE_MINT = (0.76, 0.88, 0.62, 1)  # дни с лекарствами
PALE_GREEN = (0.55, 0.76, 0.38, 1) # «сегодня»
BG = (0.94, 0.97, 0.90, 1)         # фон экрана


def colored_button(text, bg=ACCENT, fg=WHITE, size=16, bold=False, **kw):
    """Кнопка с ЧИСТЫМ цветом: убираем серую текстуру-подложку."""
    btn = Button(text=text, font_size=sp(size), bold=bold, **kw)
    btn.background_normal = ''
    btn.background_down = ''
    btn.background_color = bg
    btn.color = fg
    return btn


class MedApp(App):
    def build(self):
        self.title = "MedReminder"
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.data_file = os.path.join(self.user_data_dir, "meds_data.json")
        self.name_file = os.path.join(self.user_data_dir, "user_name.json")

        self.meds = self.load_data()
        self.user_name = self.load_name()
        self.selected_date = date.today()
        self.selected_med = None
        self.history_filter = "Все лекарства"
        self.week_start = self.selected_date - timedelta(days=self.selected_date.weekday())

        # Главное окно строим заранее, но показываем сначала заставку
        self.main_root = self.build_main_ui()

        splash = self.build_splash()
        Clock.schedule_once(self.show_main, 3.0)
        return splash

    # ---------- Заставка ----------
    def build_splash(self):
        lay = FloatLayout()

        with lay.canvas.before:
            lay._bg_col = Color(rgba=BG)
            lay._bg_rect = Rectangle()

        def sync_bg(inst, *a):
            lay._bg_rect.pos = inst.pos
            lay._bg_rect.size = inst.size
        lay.bind(pos=sync_bg, size=sync_bg)

        splash_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splash.png")
        if os.path.exists(splash_path):
            img = KivyImage(source=splash_path,
                            allow_stretch=True, keep_ratio=True)
            img.size_hint = (1, 1)
            lay.add_widget(img)

        card = FloatLayout(size_hint=(0.9, None), height=dp(170),
                           pos_hint={'center_x': 0.5, 'center_y': 0.60})
        with card.canvas.before:
            ccol = Color(rgba=(1, 1, 1, 0.88))
            crect = Rectangle()

        def sync_card(inst, *a):
            crect.pos = inst.pos
            crect.size = inst.size
        card.bind(pos=sync_card, size=sync_card)
        lay.add_widget(card)

        title = Label(
            text="[b]MedReminder[/b]",
            markup=True, font_size=sp(42), color=DARK,
            size_hint=(1, None), height=dp(62),
            pos_hint={'center_x': 0.5, 'top': 0.82}
        )
        card.add_widget(title)

        subtitle = Label(
            text="Среди пилюлек",
            font_size=sp(20), color=GREEN,
            size_hint=(1, None), height=dp(32),
            pos_hint={'center_x': 0.5, 'top': 0.56}
        )
        card.add_widget(subtitle)

        credits = Label(
            text="Сделал: artemkann112",
            font_size=sp(18), bold=True, color=DARK,
            size_hint=(1, None), height=dp(32),
            pos_hint={'center_x': 0.5, 'top': 0.20}
        )
        card.add_widget(credits)

        return lay

    def show_main(self, *a):
        self.root.clear_widgets()
        self.root.add_widget(self.main_root)
        if not self.user_name:
            self.ask_name()

    # ---------- Построение главного экрана ----------
    def build_main_ui(self):
        root = BoxLayout(orientation='vertical',
                         padding=dp(12), spacing=dp(8))

        with root.canvas.before:
            self._bg_col = Color(rgba=BG)
            self._bg_rect = Rectangle()
        root.bind(pos=self._sync_bg, size=self._sync_bg)

        # --- Приветствие ---
        self.greeting_label = Label(
            text=f"Здравствуйте, {self.user_name}!" if self.user_name else "",
            size_hint_y=None, height=dp(28),
            font_size=sp(17), bold=True, color=DARK
        )
        root.add_widget(self.greeting_label)

        # --- Вкладки ---
        tabs = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        self.tab_cal_btn = colored_button("Календарь", bg=ACCENT, size=18, bold=True)
        self.tab_hist_btn = colored_button("История", bg=LIGHT, fg=DARK, size=18, bold=True)
        self.tab_cal_btn.bind(on_press=lambda x: self.switch_tab("calendar"))
        self.tab_hist_btn.bind(on_press=lambda x: self.switch_tab("history"))
        tabs.add_widget(self.tab_cal_btn)
        tabs.add_widget(self.tab_hist_btn)
        root.add_widget(tabs)

        self.content = BoxLayout(orientation='vertical')
        root.add_widget(self.content)

        # ================= КАЛЕНДАРЬ (компактная неделя) =================
        self.cal_view = BoxLayout(orientation='vertical', spacing=dp(8))

        week_header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        prev_btn = colored_button("<", bg=MID, size=26, bold=True,
                                  size_hint_x=None, width=dp(56))
        prev_btn.bind(on_press=lambda x: self.change_week(-7))
        next_btn = colored_button(">", bg=MID, size=26, bold=True,
                                  size_hint_x=None, width=dp(56))
        next_btn.bind(on_press=lambda x: self.change_week(7))
        self.week_label = Label(text="", bold=True,
                                font_size=sp(16), color=DARK)
        today_btn = colored_button("Сегодня", bg=LIGHT, fg=DARK, size=14,
                                   size_hint_x=None, width=dp(100))
        today_btn.bind(on_press=lambda x: self.go_today())
        week_header.add_widget(prev_btn)
        week_header.add_widget(self.week_label)
        week_header.add_widget(next_btn)
        week_header.add_widget(today_btn)
        self.cal_view.add_widget(week_header)

        # Лента недели: 7 крупных ячеек
        self.week_row = BoxLayout(size_hint_y=None, height=dp(74), spacing=dp(4))
        self.cal_view.add_widget(self.week_row)

        self.selected_label = Label(text="", size_hint_y=None, height=dp(24),
                                    font_size=sp(14), bold=True, color=DARK)
        self.cal_view.add_widget(self.selected_label)

        self.list_title = Label(text="", size_hint_y=None, height=dp(24),
                                font_size=sp(14), bold=True, color=DARK)
        self.cal_view.add_widget(self.list_title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(8), size_hint_y=None)
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.cal_view.add_widget(self.scroll)

        # Кнопки действий
        action_row = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        add_btn = colored_button("＋ Добавить лекарство", bg=GREEN, size=19, bold=True)
        add_btn.bind(on_press=self.open_add_popup)
        dec_btn = colored_button("− Убавить", bg=MID, fg=DARK, size=14,
                                 size_hint_x=None, width=dp(110))
        dec_btn.bind(on_press=self.decrease_med)
        action_row.add_widget(add_btn)
        action_row.add_widget(dec_btn)
        self.cal_view.add_widget(action_row)

        # ================= ИСТОРИЯ =================
        self.hist_view = BoxLayout(orientation='vertical', spacing=dp(8))

        filter_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        filter_row.add_widget(Label(text="Лекарство:", size_hint_x=None,
                                    width=dp(100), font_size=sp(16), color=DARK))
        self.hist_filter_spinner = Spinner(text="Все лекарства",
                                           values=("Все лекарства",),
                                           font_size=sp(15))
        self.hist_filter_spinner.bind(text=self.on_filter_change)
        filter_row.add_widget(self.hist_filter_spinner)
        self.hist_view.add_widget(filter_row)

        self.hist_counter = Label(text="", size_hint_y=None, height=dp(28),
                                  font_size=sp(16), bold=True, color=DARK)
        self.hist_view.add_widget(self.hist_counter)

        export_btn = colored_button("Экспорт в файл", bg=ACCENT, size=16,
                                    size_hint_y=None, height=dp(50))
        export_btn.bind(on_press=self.export_history)
        self.hist_view.add_widget(export_btn)

        self.hist_scroll = ScrollView()
        self.hist_layout = GridLayout(cols=1, spacing=dp(10), size_hint_y=None)
        self.hist_layout.bind(minimum_height=self.hist_layout.setter('height'))
        self.hist_scroll.add_widget(self.hist_layout)
        self.hist_view.add_widget(self.hist_scroll)

        self.current_tab = "calendar"
        self.content.add_widget(self.cal_view)

        self.build_week()
        self.refresh_list()
        self.update_filter_values()

        return root

    def _sync_bg(self, inst, *a):
        self._bg_rect.pos = inst.pos
        self._bg_rect.size = inst.size

    # ---------- Имя пользователя ----------
    def load_name(self):
        if os.path.exists(self.name_file):
            try:
                with open(self.name_file, 'r', encoding='utf-8') as f:
                    return json.load(f).get("name", "")
            except Exception:
                return ""
        return ""

    def save_name(self, name):
        with open(self.name_file, 'w', encoding='utf-8') as f:
            json.dump({"name": name}, f, ensure_ascii=False)

    def ask_name(self):
        content = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(12))
        info = Label(
            text="Как вас зовут?\nИмя будет отображаться в приветствии.",
            font_size=sp(17), halign='center', valign='middle',
            size_hint_y=None, height=dp(70), color=DARK
        )
        info.bind(size=info.setter('text_size'))
        content.add_widget(info)
        name_input = TextInput(hint_text="Ваше имя",
                               size_hint_y=None, height=dp(54),
                               font_size=sp(17), padding=[dp(12), dp(15), dp(12), 0])
        content.add_widget(name_input)

        ok_btn = colored_button("Сохранить", bg=GREEN, size=18, bold=True,
                                size_hint_y=None, height=dp(54))
        content.add_widget(ok_btn)

        popup = Popup(title="Добро пожаловать!", title_size=sp(18), content=content,
                      size_hint=(0.92, 0.5), auto_dismiss=False)

        def on_save(instance):
            name = name_input.text.strip()
            if not name:
                name_input.hint_text = "Введите имя!"
                return
            self.user_name = name
            self.save_name(name)
            self.greeting_label.text = f"Здравствуйте, {name}!"
            popup.dismiss()

        ok_btn.bind(on_press=on_save)
        popup.open()

    # ---------- Вкладки ----------
    def switch_tab(self, tab):
        self.current_tab = tab
        self.content.clear_widgets()
        if tab == "calendar":
            self.content.add_widget(self.cal_view)
            self.tab_cal_btn.background_color = ACCENT
            self.tab_cal_btn.color = WHITE
            self.tab_hist_btn.background_color = LIGHT
            self.tab_hist_btn.color = DARK
        else:
            self.content.add_widget(self.hist_view)
            self.tab_cal_btn.background_color = LIGHT
            self.tab_cal_btn.color = DARK
            self.tab_hist_btn.background_color = ACCENT
            self.tab_hist_btn.color = WHITE
            self.update_filter_values()
            self.build_history()

    # ---------- Данные ----------
    def load_data(self):
        meds = []
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    meds = json.load(f)
            except Exception:
                meds = []
        for m in meds:
            if "meals" not in m:
                m["meals"] = [m.get("meal_time", "Завтрак")]
            m.setdefault("taken", [])
        return meds

    def save_data(self):
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.meds, f, ensure_ascii=False)

    def is_taken(self, med, d_iso):
        return d_iso in med.get("taken", [])

    def toggle_taken(self, med):
        d_iso = self.selected_date.isoformat()
        taken = med.setdefault("taken", [])
        if d_iso in taken:
            taken.remove(d_iso)
        else:
            taken.append(d_iso)
        self.save_data()
        self.refresh_list()

    # ---------- Неделя ----------
    def change_week(self, delta):
        self.week_start += timedelta(days=delta)
        self.build_week()

    def go_today(self):
        self.selected_date = date.today()
        self.week_start = self.selected_date - timedelta(days=self.selected_date.weekday())
        self.selected_med = None
        self.build_week()
        self.refresh_list()

    def build_week(self):
        self.week_row.clear_widgets()
        d0 = self.week_start
        d1 = d0 + timedelta(days=6)
        self.week_label.text = (
            f"{d0.day} {MONTHS_RU[d0.month - 1]} — {d1.day} {MONTHS_RU[d1.month - 1]}"
        )
        today = date.today()
        for i in range(7):
            d = d0 + timedelta(days=i)
            has_meds = self.day_has_meds(d)
            if d == self.selected_date:
                bg, fg = ACCENT, WHITE
            elif d == today:
                bg, fg = PALE_GREEN, DARK
            elif has_meds:
                bg, fg = PALE_MINT, DARK
            else:
                bg, fg = LIGHT, DARK
            text = f"{DAYS_RU[d.weekday()]}\n{d.day}•" if has_meds else f"{DAYS_RU[d.weekday()]}\n{d.day}"
            btn = colored_button(text, bg=bg, fg=fg, size=18, bold=True)
            btn.bind(on_press=lambda x, dd=d: self.select_date(dd))
            self.week_row.add_widget(btn)

    def day_has_meds(self, d):
        d_iso = d.isoformat()
        return any(m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99") for m in self.meds)

    def select_date(self, d):
        self.selected_date = d
        self.selected_med = None
        ws = d - timedelta(days=d.weekday())
        if ws != self.week_start:
            self.week_start = ws
        self.build_week()
        self.refresh_list()

    # ---------- Плашка добавления лекарства ----------
    def open_add_popup(self, *a):
        content = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(10))

        # Название
        name_input = TextInput(hint_text="Название лекарства",
                               size_hint_y=None, height=dp(52),
                               font_size=sp(17), padding=[dp(12), dp(14), dp(12), 0])
        content.add_widget(name_input)

        # Количество дней
        days_lbl = Label(text="Сколько дней пить:", size_hint_y=None,
                         height=dp(22), font_size=sp(15), bold=True,
                         color=DARK, halign='left')
        days_lbl.bind(size=days_lbl.setter('text_size'))
        content.add_widget(days_lbl)

        days_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        days_input = TextInput(text="7", input_filter='int',
                               font_size=sp(17))
        days_row.add_widget(days_input)
        b_min = colored_button("−", bg=MID, fg=DARK, size=24, bold=True,
                               size_hint_x=None, width=dp(64))
        b_plus = colored_button("+", bg=ACCENT, size=24, bold=True,
                                size_hint_x=None, width=dp(64))

        def bump(btn, delta):
            try:
                val = int(days_input.text.strip() or "0")
            except ValueError:
                val = 0
            days_input.text = str(max(1, val + delta))

        b_min.bind(on_press=lambda x: bump(x, -1))
        b_plus.bind(on_press=lambda x: bump(x, +1))
        days_row.add_widget(b_min)
        days_row.add_widget(b_plus)
        content.add_widget(days_row)

        # Когда пить — мультивыбор
        meals_lbl = Label(text="Когда пить (можно несколько):", size_hint_y=None,
                          height=dp(22), font_size=sp(15), bold=True,
                          color=DARK, halign='left')
        meals_lbl.bind(size=meals_lbl.setter('text_size'))
        content.add_widget(meals_lbl)

        meals_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        meal_btns = {}
        for mt in MED_TIMES:
            b = colored_button(mt, bg=LIGHT, fg=DARK, size=15, bold=True)
            meal_btns[mt] = b
            meals_row.add_widget(b)

        def toggle(btn, mt):
            btn.selected = not getattr(btn, 'selected', False)
            btn.background_color = ACCENT if btn.selected else LIGHT
            btn.color = WHITE if btn.selected else DARK

        for mt, b in meal_btns.items():
            b.bind(on_press=lambda x, m=mt: toggle(x, m))
        content.add_widget(meals_row)

        # До/во время/после еды
        spinner = Spinner(text='Во время еды',
                          values=('До еды', 'Во время еды', 'После еды'),
                          size_hint_y=None, height=dp(48), font_size=sp(16))
        content.add_widget(spinner)

        # Примечание
        note_input = TextInput(hint_text="Примечание (напр. за 30 минут до еды)",
                               size_hint_y=None, height=dp(52),
                               font_size=sp(16), padding=[dp(12), dp(14), dp(12), 0])
        content.add_widget(note_input)

        # Кнопки
        btns = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(10))
        cancel_btn = colored_button("Отмена", bg=LIGHT, fg=DARK, size=16)
        ok_btn = colored_button("Добавить", bg=GREEN, size=18, bold=True)
        btns.add_widget(cancel_btn)
        btns.add_widget(ok_btn)
        content.add_widget(btns)

        popup = Popup(title="Добавить лекарство", title_size=sp(18),
                      content=content, size_hint=(0.95, 0.82),
                      auto_dismiss=False)

        def on_ok(instance):
            name = name_input.text.strip()
            meals = [mt for mt, b in meal_btns.items() if getattr(b, 'selected', False)]
            if not name:
                name_input.hint_text = "Введите название!"
                return
            if not meals:
                meals_lbl.text = "Выберите хотя бы один приём пищи!"
                return
            try:
                days = int(days_input.text.strip())
                if days <= 0:
                    raise ValueError
            except ValueError:
                days_lbl.text = "Укажите дни (целое > 0):"
                return

            start = self.selected_date
            end = start + timedelta(days=days - 1)
            med = {
                "name": name,
                "meals": meals,
                "meal": spinner.text,
                "note": note_input.text.strip(),
                "start": start.isoformat(),
                "end": end.isoformat(),
                "taken": []
            }
            self.meds.append(med)
            self.save_data()
            self.build_week()
            self.refresh_list()
            self.update_filter_values()
            popup.dismiss()
            self.list_title.text = f"«{name}» добавлено: {', '.join(meals)}, {spinner.text.lower()}, до {end.strftime('%d.%m')}"

        def on_cancel(instance):
            popup.dismiss()

        ok_btn.bind(on_press=on_ok)
        cancel_btn.bind(on_press=on_cancel)
        popup.open()

    # ---------- Убавить ----------
    def decrease_med(self, instance):
        if not self.selected_med:
            self.list_title.text = "Сначала нажмите «Выбрать» у лекарства в списке"
            return
        med = self.selected_med
        start = date.fromisoformat(med["start"])
        end = date.fromisoformat(med["end"])
        if (end - start).days >= 1:
            med["end"] = (end - timedelta(days=1)).isoformat()
            self.save_data()
            self.build_week()
            self.refresh_list()
            self.list_title.text = f"«{med['name']}»: срок уменьшен до {med['end']}"
        else:
            self.confirm_delete(med)

    # ---------- Подтверждение удаления ----------
    def confirm_delete(self, med):
        content = BoxLayout(orientation='vertical', padding=dp(14), spacing=dp(12))
        lbl = Label(text=f"Удалить лекарство?\n\n[b]{med['name']}[/b]",
                    markup=True, halign='center', font_size=sp(17), color=DARK)
        lbl.bind(size=lbl.setter('text_size'))
        content.add_widget(lbl)
        btns = BoxLayout(size_hint_y=None, height=dp(54), spacing=dp(10))
        yes_btn = colored_button("Да, удалить", bg=(0.62, 0.30, 0.24, 1), size=16, bold=True)
        no_btn = colored_button("Отмена", bg=LIGHT, fg=DARK, size=16)
        btns.add_widget(yes_btn)
        btns.add_widget(no_btn)
        content.add_widget(btns)

        popup = Popup(title="Подтверждение", title_size=sp(17), content=content,
                      size_hint=(0.88, 0.42), auto_dismiss=False)

        def on_yes(instance):
            if med in self.meds:
                self.meds.remove(med)
                self.save_data()
            if self.selected_med is med:
                self.selected_med = None
            popup.dismiss()
            self.build_week()
            self.refresh_list()
            self.update_filter_values()
            self.list_title.text = f"«{med['name']}» удалено"

        def on_no(instance):
            popup.dismiss()

        yes_btn.bind(on_press=on_yes)
        no_btn.bind(on_press=on_no)
        popup.open()

    # ---------- Список на день ----------
    def refresh_list(self):
        self.list_layout.clear_widgets()
        d_iso = self.selected_date.isoformat()
        self.selected_label.text = f"Выбрано: {self.selected_date.strftime('%d.%m.%Y')}, {DAYS_FULL_RU[self.selected_date.weekday()]}"
        self.list_title.text = f"Лекарства на {self.selected_date.strftime('%d.%m')}:" if self.meds else ""

        filtered = [
            m for m in self.meds
            if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
        ]
        filtered.sort(key=lambda m: m["name"].lower())

        if not filtered:
            empty = Label(text="На этот день ничего не назначено",
                          size_hint_y=None, height=dp(60),
                          font_size=sp(15), color=(0.42, 0.50, 0.36, 1))
            self.list_layout.add_widget(empty)
            return

        for med in filtered:
            taken = self.is_taken(med, d_iso)
            end_fmt = date.fromisoformat(med["end"]).strftime("%d.%m")
            meals_str = ", ".join(med.get("meals", []))

            if taken:
                name_text = f"[s]{med['name']}[/s] ✓"
            else:
                name_text = f"[b]{med['name']}[/b]"

            text = f"{name_text}\n{meals_str} · {med['meal']} · до {end_fmt}"
            if med.get("note"):
                text += f" — {med['note']}"

            row = BoxLayout(orientation='horizontal', size_hint_y=None,
                            height=dp(92), spacing=dp(6))
            lbl = Label(text=text, markup=True, halign='left', valign='middle',
                        font_size=sp(15), color=DARK)
            lbl.bind(size=lbl.setter('text_size'))

            select_btn = colored_button(
                "Выбрать", bg=MID if med is self.selected_med else LIGHT,
                fg=DARK, size=13,
                size_hint_x=None, width=dp(84))
            select_btn.bind(on_press=lambda x, m=med: self.select_med(m))

            taken_btn = colored_button(
                "Снять ✓" if taken else "✓ Выпито",
                bg=GREEN if taken else PALE_GREEN,
                fg=WHITE if taken else DARK, size=13,
                size_hint_x=None, width=dp(84))
            taken_btn.bind(on_press=lambda x, m=med: self.toggle_taken(m))

            del_btn = colored_button("Удалить", bg=(0.62, 0.30, 0.24, 1), size=13,
                                     size_hint_x=None, width=dp(84))
            del_btn.bind(on_press=lambda x, m=med: self.confirm_delete(m))

            row.add_widget(lbl)
            row.add_widget(select_btn)
            row.add_widget(taken_btn)
            row.add_widget(del_btn)
            self.list_layout.add_widget(row)

    def select_med(self, med):
        self.selected_med = med
        self.refresh_list()
        self.list_title.text = f"Выбрано: {med['name']}. Жмите «− Убавить»"

    # ---------- Фильтр истории ----------
    def update_filter_values(self):
        names = sorted({m["name"] for m in self.meds})
        values = ["Все лекарства"] + names
        self.hist_filter_spinner.values = tuple(values)
        if self.history_filter not in values:
            self.history_filter = "Все лекарства"
            self.hist_filter_spinner.text = "Все лекарства"

    def on_filter_change(self, spinner, text):
        self.history_filter = text
        if self.current_tab == "history":
            self.build_history()

    # ---------- История ----------
    def build_history(self):
        self.hist_layout.clear_widgets()
        if not self.meds:
            self.hist_counter.text = ""
            self.hist_layout.add_widget(Label(
                text="Пока нет добавленных лекарств",
                size_hint_y=None, height=dp(60), font_size=sp(15),
                color=(0.42, 0.50, 0.36, 1)))
            return

        today = date.today()
        if self.history_filter == "Все лекарства":
            source_meds = self.meds
        else:
            source_meds = [m for m in self.meds if m["name"] == self.history_filter]

        total_days = 0
        taken_days = 0
        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = min(date.fromisoformat(m["end"]), today)
            d = start
            while d <= end:
                all_dates.add(d)
                total_days += 1
                if self.is_taken(m, d.isoformat()):
                    taken_days += 1
                d += timedelta(days=1)

        if total_days > 0:
            self.hist_counter.text = f"Принято {taken_days} из {total_days} дней"
        else:
            self.hist_counter.text = ""

        if not all_dates:
            self.hist_layout.add_widget(Label(
                text="Курсы ещё не начались",
                size_hint_y=None, height=dp(60), font_size=sp(15),
                color=(0.42, 0.50, 0.36, 1)))
            return

        for d in sorted(all_dates, reverse=True):
            d_iso = d.isoformat()
            day_meds = [
                m for m in source_meds
                if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
            ]
            if not day_meds:
                continue

            day_block = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(4))
            day_block.bind(minimum_height=day_block.setter('height'))

            header = Label(
                text=f"[b]{d.strftime('%d.%m.%Y')}[/b] — {DAYS_FULL_RU[d.weekday()]}",
                markup=True, halign='left', size_hint_y=None, height=dp(30),
                font_size=sp(16), color=DARK
            )
            header.bind(size=header.setter('text_size'))
            day_block.add_widget(header)

            for m in day_meds:
                taken = self.is_taken(m, d_iso)
                status = "✓ выпито" if taken else "✗ пропущено"
                status_color = "#2e7d32" if taken else "#c62828"
                meals_str = ", ".join(m.get("meals", []))
                line = Label(
                    text=f"  {m['name']} ({meals_str}, {m['meal']}) — [color={status_color}]{status}[/color]",
                    markup=True, halign='left', size_hint_y=None, height=dp(28),
                    font_size=sp(15), color=DARK
                )
                line.bind(size=line.setter('text_size'))
                day_block.add_widget(line)

            self.hist_layout.add_widget(day_block)

    # ---------- Экспорт истории ----------
    def export_history(self):
        if not self.meds:
            self.hist_counter.text = "Нечего экспортировать"
            return

        today = date.today()
        if self.history_filter == "Все лекарства":
            source_meds = self.meds
        else:
            source_meds = [m for m in self.meds if m["name"] == self.history_filter]

        if not source_meds:
            self.hist_counter.text = "Нет данных для экспорта"
            return

        lines = []
        lines.append("=" * 50)
        lines.append("ИСТОРИЯ ПРИЁМА ЛЕКАРСТВ")
        lines.append(f"Отчёт создан: {datetime.now().strftime('%d.%m.%Y %H:%M')}")
        lines.append(f"Фильтр: {self.history_filter}")
        lines.append("=" * 50)
        lines.append("")

        lines.append("--- СВОДКА ПО ЛЕКАРСТВАМ ---")
        total_all = 0
        taken_all = 0
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = date.fromisoformat(m["end"])
            past_end = min(end, today)
            days_total = max(0, (past_end - start).days + 1)
            days_taken = sum(1 for d in m.get("taken", [])
                             if start <= date.fromisoformat(d) <= past_end)
            total_all += days_total
            taken_all += days_taken
            meals_str = ", ".join(m.get("meals", []))
            lines.append(
                f"{m['name']} ({meals_str}, {m['meal']}) — "
                f"с {start.strftime('%d.%m.%Y')} по {end.strftime('%d.%m.%Y')} | "
                f"принято {days_taken} из {days_total} дней"
            )
            if m.get("note"):
                lines.append(f"    Примечание: {m['note']}")
        lines.append("")
        lines.append(f"ИТОГО: принято {taken_all} из {total_all} дней")
        lines.append("")

        lines.append("--- ДЕТАЛИЗАЦИЯ ПО ДНЯМ ---")
        all_dates = set()
        for m in source_meds:
            start = date.fromisoformat(m["start"])
            end = min(date.fromisoformat(m["end"]), today)
            d = start
            while d <= end:
                all_dates.add(d)
                d += timedelta(days=1)

        for d in sorted(all_dates, reverse=True):
            d_iso = d.isoformat()
            day_meds = [
                m for m in source_meds
                if m.get("start", "0000-00-00") <= d_iso <= m.get("end", "9999-99-99")
            ]
            if not day_meds:
                continue
            lines.append(f"{d.strftime('%d.%m.%Y')} ({DAYS_FULL_RU[d.weekday()]}):")
            for m in day_meds:
                taken = self.is_taken(m, d_iso)
                status = "✓ выпито" if taken else "✗ пропущено"
                meals_str = ", ".join(m.get("meals", []))
                lines.append(f"    {m['name']} ({meals_str}, {m['meal']}) — {status}")
            lines.append("")

        lines.append("=" * 50)
        lines.append("Конец отчёта")

        filename = f"med_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        filepath = os.path.join(self.user_data_dir, filename)
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("\n".join(lines))
            self.hist_counter.text = f"Сохранено: {filename}"
            self.show_export_popup(filepath)
        except Exception as e:
            self.hist_counter.text = f"Ошибка экспорта: {e}"

    def show_export_popup(self, filepath):
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(12))
        content.add_widget(Label(text="Файл сохранён:",
                                 size_hint_y=None, height=dp(30),
                                 font_size=sp(17), bold=True, color=DARK))
        path_label = Label(text=filepath, size_hint_y=None, height=dp(80),
                           halign='left', valign='top', font_size=sp(13), color=DARK)
        path_label.bind(size=path_label.setter('text_size'))
        content.add_widget(path_label)

        ok_btn = colored_button("OK", bg=ACCENT, size=17, bold=True,
                                size_hint_y=None, height=dp(50))
        content.add_widget(ok_btn)

        popup = Popup(title="Экспорт завершён", title_size=sp(17), content=content,
                      size_hint=(0.92, 0.45), auto_dismiss=False)
        ok_btn.bind(on_press=lambda x: popup.dismiss())
        popup.open()


class CrashApp(App):
    def __init__(self, tb_text):
        super().__init__()
        self.tb_text = tb_text

    def build(self):
        lay = GridLayout(cols=1, size_hint_y=None)
        lay.bind(minimum_height=lay.setter('height'))
        lbl = Label(text=self.tb_text, size_hint_y=None,
                    halign='left', valign='top', font_size=sp(12))
        lbl.bind(size=lbl.setter('text_size'))
        lay.add_widget(lbl)
        sv = ScrollView()
        sv.add_widget(lay)
        return sv


def report_crash(tb_text):
    try:
        CrashApp("ОШИБКА ЗАПУСКА:\n\n" + tb_text).run()
    except Exception:
        pass


if __name__ == "__main__":
    try:
        MedApp().run()
    except Exception:
        import traceback
        report_crash(traceback.format_exc())
