# -*- coding: utf-8 -*-
import os
import re
import random as _rnd

from kivy.app import App
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.checkbox import CheckBox
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from akinator_engine import (
    AkinatorEngine,
    GENIE_CONFUSED_PHRASES,
    GENIE_NO_PHRASES,
    GENIE_WRONG_GUESS_PHRASES,
    GENIE_YES_PHRASES,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def make_popup_btn(text, bg_color=(0.2, 0.42, 0.65, 1), on_press=None):
    btn = Factory.WrapButton(
        text=text,
        bg_color=list(bg_color),
        size_hint_y=None,
        height=dp(46),
        font_size="15sp",
    )
    btn.bind(
        width=lambda inst, val: setattr(inst, "text_size", (max(dp(40), val - dp(20)), None)),
        texture_size=lambda inst, val: setattr(inst, "height", max(dp(44), val[1] + dp(16))),
    )
    if on_press:
        btn.bind(on_release=on_press)
    return btn


class SuperAkinatorApp(App):
    def build(self):
        self.title = "Великий Супер-Акинатор"
        self.engine = AkinatorEngine(BASE_DIR, self.user_data_dir)
        kv_file = os.path.join(BASE_DIR, "akinator.kv")
        self.root = Builder.load_file(kv_file)
        Window.bind(on_keyboard=self._on_android_back)

        self.smart_scores = {}
        self.smart_mismatches = {}
        self.smart_asked = set()
        self.smart_history = []
        self.smart_current_q = None

        self.rev_secret_char = None
        self.rev_history = []
        self.rev_q_count = 0

        self.refresh_menu_info()
        return self.root

    def _on_android_back(self, window, key, *args):
        if key == 27:
            if self.root.current != "menu":
                self.go_menu()
                return True
        return False

    def go_menu(self):
        self.refresh_menu_info()
        self.root.current = "menu"

    def refresh_menu_info(self):
        scr = self.root.get_screen("menu")
        st = self.engine.load_stats()
        best_r = st["best_reverse_q"] if st["best_reverse_q"] is not None else "—"
        scr.ids.lbl_menu_info.text = (
            f"В базе: {len(self.engine.characters)} героев | {len(self.engine.questions)} вопросов\n"
            f"Партий: {st['games_played']} | Побед Джинна: {st['genie_wins']} | Рекорд тайны: {best_r}"
        )
        achs = self.engine.load_achievements()
        if achs:
            scr.ids.lbl_menu_ach.text = f"Ваши титулы ({len(achs)}/5):\n" + "\n".join(achs)
        else:
            scr.ids.lbl_menu_ach.text = "Титулы пока не открыты. Сыграйте в «Тайну Джинна»!"

    def show_message(self, title, text, on_close=None):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(12))
        sv = ScrollView(do_scroll_x=False)
        lbl = Label(
            text=text,
            markup=True,
            font_size="16sp",
            halign="center",
            valign="middle",
            size_hint_y=None,
        )
        lbl.bind(
            width=lambda inst, val: setattr(inst, "text_size", (val - dp(12), None)),
            texture_size=lambda inst, val: setattr(inst, "height", max(dp(80), val[1] + dp(12))),
        )
        sv.add_widget(lbl)
        box.add_widget(sv)
        pop = Popup(title=title, content=box, size_hint=(0.9, 0.55), auto_dismiss=False)

        def _ok(_inst):
            pop.dismiss()
            if on_close:
                on_close()

        box.add_widget(make_popup_btn("Понятно", (0.16, 0.48, 0.38, 1), _ok))
        pop.open()

    def start_smart_game(self):
        n = len(self.engine.characters)
        if n == 0:
            self.show_message("База пуста", "В базе пока нет ни одного героя!")
            return
        self.smart_scores = {i: 0 for i in range(n)}
        self.smart_mismatches = {i: 0 for i in range(n)}
        self.smart_asked = set()
        self.smart_history = []
        self.smart_current_q = None
        self.root.current = "smart"
        self.smart_next_step()

    def _smart_get_leaders(self):
        active = [i for i, m in self.smart_mismatches.items() if m <= 1]
        if not active:
            active = list(range(len(self.engine.characters)))
        active.sort(key=lambda i: (self.smart_scores[i], -self.smart_mismatches[i]), reverse=True)
        top_score = self.smart_scores[active[0]]
        top_mm = self.smart_mismatches[active[0]]
        leaders = [i for i in active if self.smart_scores[i] >= top_score - 1 and self.smart_mismatches[i] == top_mm]
        return active, leaders

    def smart_next_step(self):
        active, leaders = self._smart_get_leaders()
        if (len(leaders) == 1 and len(self.smart_history) >= 5) or len(self.smart_asked) >= len(self.engine.questions):
            self.smart_finish()
            return

        best_q = None
        best_balance = float("inf")
        pool = leaders if len(leaders) >= 2 else active
        chars = self.engine.characters

        for q_text, tags in self.engine.questions:
            if q_text in self.smart_asked:
                continue
            yes_cnt = sum(1 for i in pool if any(t in chars[i]["tags"] for t in tags))
            if yes_cnt == 0 or yes_cnt == len(pool):
                continue
            balance = abs(len(pool) / 2 - yes_cnt)
            if balance < best_balance:
                best_balance = balance
                best_q = (q_text, tags)

        if not best_q:
            self.smart_finish()
            return

        self.smart_current_q = best_q
        step_num = len(self.smart_history) + 1
        scr = self.root.get_screen("smart")
        scr.ids.lbl_smart_status.text = f"Вопрос #{step_num} | Кандидатов: {len(leaders)}"
        scr.ids.lbl_smart_mood.text = self.engine.genie_mood_line(len(leaders), step_num)
        scr.ids.lbl_smart_question.text = f"[b]{best_q[0]}[/b]"

    def smart_answer(self, ans):
        if not self.smart_current_q:
            return
        q_text, tags = self.smart_current_q
        self.smart_asked.add(q_text)
        self.smart_history.append((q_text, tags, ans, dict(self.smart_scores), dict(self.smart_mismatches)))

        chars = self.engine.characters
        if ans == "1":
            for i in range(len(chars)):
                if any(t in chars[i]["tags"] for t in tags):
                    self.smart_scores[i] += 2
                else:
                    self.smart_scores[i] -= 1
                    self.smart_mismatches[i] += 1
        elif ans == "0":
            for i in range(len(chars)):
                if not any(t in chars[i]["tags"] for t in tags):
                    self.smart_scores[i] += 1
                else:
                    self.smart_scores[i] -= 2
                    self.smart_mismatches[i] += 1
        self.smart_next_step()

    def smart_back(self):
        if not self.smart_history:
            self.show_message("Начало беседы", "Мы на первом вопросе — отменять пока нечего!")
            return
        last_q, _, _, prev_sc, prev_mm = self.smart_history.pop()
        self.smart_asked.discard(last_q)
        self.smart_scores = prev_sc
        self.smart_mismatches = prev_mm
        self.smart_next_step()

    def smart_finish(self):
        ranked = sorted(
            range(len(self.engine.characters)),
            key=lambda i: (self.smart_scores[i], -self.smart_mismatches[i]),
            reverse=True,
        )
        if not ranked:
            self.go_menu()
            return

        best_guess = self.engine.characters[ranked[0]]["name"]
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        lbl = Label(
            text=f"Я прочёл ваши мысли! Вы загадали:\n\n[b][size=20sp]{best_guess}[/size][/b]",
            markup=True,
            halign="center",
            valign="middle",
        )
        lbl.bind(width=lambda inst, val: setattr(inst, "text_size", (val - dp(12), None)))
        box.add_widget(lbl)

        pop = Popup(title="Ответ Джинна", content=box, size_hint=(0.92, 0.55), auto_dismiss=False)

        def _yes(_inst):
            pop.dismiss()
            self.engine.update_stats(genie_won=True)
            self.show_message("Победа Джинна!", "Как же здорово! Джинн счастлив, что отгадал вашего героя!", self.go_menu)

        def _no(_inst):
            pop.dismiss()
            self._smart_show_alternatives(ranked[1:6])

        box.add_widget(make_popup_btn("Да, верно!", (0.14, 0.55, 0.28, 1), _yes))
        box.add_widget(make_popup_btn("Нет, другой герой", (0.62, 0.18, 0.22, 1), _no))
        pop.open()

    def _smart_show_alternatives(self, alt_indices):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        lbl = Label(
            text="Возможно, это кто-то из ближайших кандидатов? Нажмите на имя или «Никого из них»:",
            halign="center",
            valign="middle",
            size_hint_y=None,
            height=dp(56),
        )
        lbl.bind(width=lambda inst, val: setattr(inst, "text_size", (val - dp(12), None)))
        box.add_widget(lbl)

        pop = Popup(title="Ближайшие варианты", content=box, size_hint=(0.92, 0.75), auto_dismiss=False)

        def _picked(_inst):
            pop.dismiss()
            self.engine.update_stats(genie_won=True)
            self.show_message("Ура!", "Интуиция Джинна всё-таки не подвела!", self.go_menu)

        for idx in alt_indices:
            name = self.engine.characters[idx]["name"]
            box.add_widget(make_popup_btn(name, (0.2, 0.36, 0.58, 1), _picked))

        def _none(_inst):
            pop.dismiss()
            self.engine.update_stats(genie_won=False)
            self._smart_learn_popup()

        box.add_widget(make_popup_btn("Никого из них (Запомнить нового)", (0.55, 0.22, 0.28, 1), _none))
        pop.open()

    def _smart_learn_popup(self):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        inp_name = TextInput(hint_text="Имя вашего героя...", multiline=False, size_hint_y=None, height=dp(44))
        inp_q = TextInput(hint_text="Уникальный вопрос с ответом ДА (необязательно)", multiline=False, size_hint_y=None, height=dp(44))
        box.add_widget(Label(text="Вы перехитрили Джинна! Кого вы загадали?", size_hint_y=None, height=dp(36)))
        box.add_widget(inp_name)
        box.add_widget(inp_q)

        checks = [
            ("Реальный человек", "человек"),
            ("Животное", "животное"),
            ("Женщина", "женщина"),
            ("Злодей", "злодей"),
            ("Disney", "disney"),
            ("Pixar", "pixar"),
            ("DreamWorks", "dreamworks"),
        ]
        cb_map = {}
        grid = GridLayout(cols=2, size_hint_y=None, height=dp(150), spacing=dp(4))
        for title_c, tag_k in checks:
            row = BoxLayout(spacing=dp(4))
            cb = CheckBox(size_hint_x=None, width=dp(32))
            cb_map[tag_k] = cb
            lbl = Label(text=title_c, font_size="13sp", halign="left", valign="middle")
            lbl.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
            row.add_widget(cb)
            row.add_widget(lbl)
            grid.add_widget(row)
        box.add_widget(grid)

        pop = Popup(title="Обучение Джинна", content=box, size_hint=(0.94, 0.82), auto_dismiss=False)

        def _save(_inst):
            r_name = inp_name.text.strip()
            if not r_name:
                pop.dismiss()
                self.go_menu()
                return
            auto_tags = list({t for _, tags, a, _, _ in self.smart_history if a == "1" for t in tags})
            for tag_k, cb in cb_map.items():
                if cb.active and tag_k not in auto_tags:
                    auto_tags.append(tag_k)
            new_q = inp_q.text.strip()
            if new_q:
                u_tag = f"custom_{len(self.engine.characters) + 1}"
                auto_tags.append(u_tag)
                self.engine.questions.append([new_q, [u_tag]])
            self.engine.characters.append({"name": r_name, "tags": sorted(set(auto_tags))})
            self.engine.save_db()
            pop.dismiss()
            self.show_message("Сохранено!", f"Герой «{r_name}» добавлен в память Джинна!", self.go_menu)

        box.add_widget(make_popup_btn("Сохранить в базу", (0.14, 0.55, 0.28, 1), _save))
        box.add_widget(make_popup_btn("Пропустить", (0.35, 0.35, 0.45, 1), lambda _: (pop.dismiss(), self.go_menu())))
        pop.open()

    # ================= РЕЖИМ 2: ТАЙНА ДЖИННА =================
    def start_reverse_game(self):
        if not self.engine.characters:
            self.show_message("База пуста", "В базе пока нет ни одного героя!")
            return
        self.rev_secret_char = _rnd.choice(self.engine.characters)
        self.rev_history = []
        self.rev_q_count = 0
        scr = self.root.get_screen("reverse")
        scr.ids.lbl_rev_status.text = "Тайна Джинна | Вопросов: 0"
        scr.ids.lbl_rev_feedback.text = f"Я загадал одного из {len(self.engine.characters)} героев. Спрашивайте о чём угодно!"
        scr.ids.lbl_rev_history.text = ""
        scr.ids.inp_rev_query.text = ""
        self.root.current = "reverse"

    def reverse_hint(self):
        if not self.rev_secret_char:
            return
        s_name = self.rev_secret_char["name"]
        s_tags = self.rev_secret_char.get("tags", [])
        readable = [t for t in s_tags if not t.startswith("q_tag_")]
        scr = self.root.get_screen("reverse")
        if readable:
            tag_h = _rnd.choice(readable).replace("_", " ")
            scr.ids.lbl_rev_feedback.text = f"Подсказка Джинна: с этим героем связано понятие «{tag_h}»."
        else:
            clean_len = len(s_name.split("(")[0].strip())
            scr.ids.lbl_rev_feedback.text = f"Подсказка Джинна: имя начинается на «{s_name[0]}», букв: {clean_len}."

    def reverse_send(self):
        if not self.rev_secret_char:
            return
        scr = self.root.get_screen("reverse")
        cmd = scr.ids.inp_rev_query.text.strip()
        if not cmd:
            return
        scr.ids.inp_rev_query.text = ""
        low = cmd.lower()
        if low.startswith(("это ", "я думаю", "персонаж ", "герой ")):
            guess = re.sub(r"^(это|я думаю что это|я думаю|персонаж|герой)\s+", "", low).rstrip("?!.").strip()
            self._check_reverse_guess(guess)
            return

        ans_word = self.engine.answer_free_text(cmd, set(self.rev_secret_char.get("tags", [])))
        if ans_word:
            self.rev_q_count += 1
            q_disp = cmd if cmd.endswith("?") else cmd + "?"
            self.rev_history.append((q_disp, ans_word))
            scr.ids.lbl_rev_status.text = f"Тайна Джинна | Вопросов: {self.rev_q_count}"
            scr.ids.lbl_rev_feedback.text = _rnd.choice(GENIE_YES_PHRASES if ans_word == "ДА" else GENIE_NO_PHRASES)
            lines = []
            for idx, (qh, ah) in enumerate(self.rev_history[-15:], 1):
                col = "44ff88" if ah == "ДА" else "ff6677"
                lines.append(f"{idx}. {qh} -> [b][color={col}]{ah}[/color][/b]")
            scr.ids.lbl_rev_history.text = "\n".join(lines)
        else:
            scr.ids.lbl_rev_feedback.text = _rnd.choice(GENIE_CONFUSED_PHRASES)

    def reverse_guess(self):
        scr = self.root.get_screen("reverse")
        guess = scr.ids.inp_rev_query.text.strip()
        if not guess:
            scr.ids.lbl_rev_feedback.text = "Введите имя героя в поле ниже и нажмите «Угадать»!"
            return
        scr.ids.inp_rev_query.text = ""
        self._check_reverse_guess(guess)

    def _check_reverse_guess(self, guess):
        s_name = self.rev_secret_char["name"]
        clean_s = s_name.split("(")[0].strip().lower()
        g_low = guess.lower()
        if g_low == s_name.lower() or g_low == clean_s or (len(g_low) >= 4 and g_low in clean_s):
            self.engine.update_stats(reverse_q=self.rev_q_count)
            ach = self.engine.get_achievement_for_questions(self.rev_q_count)
            is_new = self.engine.save_achievement(ach)
            badge = f"\n\nНОВЫЙ ТИТУЛ:\n{ach}" if is_new else f"\n\nВаш ранг:\n{ach}"
            self.show_message(
                "Тайна раскрыта!",
                f"Вы угадали героя «{s_name}» за {self.rev_q_count} вопросов!{badge}",
                self.go_menu,
            )
        else:
            scr = self.root.get_screen("reverse")
            scr.ids.lbl_rev_feedback.text = _rnd.choice(GENIE_WRONG_GUESS_PHRASES).format(guess=guess)

    # ================= РЕЖИМ 3: СУПЕР-МАСТЕР БАЗЫ =================
    def open_master_db(self):
        scr = self.root.get_screen("master")
        scr.ids.lbl_master_title.text = f"Мастер Базы ({len(self.engine.characters)})"
        scr.ids.inp_master_search.text = ""
        self.master_search("")
        self.root.current = "master"

    def master_reset_search(self):
        scr = self.root.get_screen("master")
        scr.ids.inp_master_search.text = ""
        self.master_search("")

    def master_search(self, query):
        scr = self.root.get_screen("master")
        grid = scr.ids.box_master_list
        grid.clear_widgets()
        q = query.strip().lower()
        found = []
        for idx, ch in enumerate(self.engine.characters):
            if not q or q in ch["name"].lower() or any(q in t.lower() for t in ch.get("tags", [])):
                found.append((idx, ch))
            if len(found) >= 35:
                break

        for idx, ch in found:
            tags_preview = ", ".join(ch.get("tags", [])[:6])
            btn = make_popup_btn(
                f"{ch['name']}\n[{tags_preview}]",
                (0.18, 0.24, 0.44, 1),
                lambda _inst, i=idx: self.master_edit_popup(i),
            )
            grid.add_widget(btn)

    def master_add_popup(self):
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        inp_name = TextInput(hint_text="Имя нового персонажа...", multiline=False, size_hint_y=None, height=dp(44))
        inp_tags = TextInput(
            hint_text="Теги через запятую (например: pixar, человек, злодей)",
            multiline=False,
            size_hint_y=None,
            height=dp(44),
        )
        sample = ", ".join(self.engine.all_known_tags()[:14])
        lbl_hint = Label(
            text=f"Примеры тегов: {sample}",
            font_size="13sp",
            halign="left",
            valign="top",
            size_hint_y=None,
            height=dp(64),
        )
        lbl_hint.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
        box.add_widget(inp_name)
        box.add_widget(inp_tags)
        box.add_widget(lbl_hint)

        pop = Popup(title="Добавить персонажа", content=box, size_hint=(0.92, 0.65), auto_dismiss=False)

        def _create(_inst):
            name = inp_name.text.strip()
            if not name:
                self.show_message("Ошибка", "Имя персонажа не может быть пустым!")
                return
            if any(c["name"].strip().lower() == name.lower() for c in self.engine.characters):
                self.show_message("Дубликат", f"Персонаж «{name}» уже есть в базе!")
                return
            tags = []
            for t in inp_tags.text.split(","):
                ct = t.strip().lower().replace(" ", "_")
                if ct and ct not in tags:
                    tags.append(ct)
            twin = self.engine.check_collision(tags)
            if twin:
                self.show_message("Совпадение тегов", f"У «{twin}» такой же набор тегов! Добавьте ещё один уникальный тег.")
                return
            self.engine.characters.append({"name": name, "tags": tags})
            self.engine.save_db()
            pop.dismiss()
            self.open_master_db()
            self.show_message("Готово!", f"Персонаж «{name}» успешно добавлен в базу!")

        box.add_widget(make_popup_btn("Сохранить персонажа", (0.14, 0.55, 0.28, 1), _create))
        box.add_widget(make_popup_btn("Отмена", (0.45, 0.18, 0.22, 1), lambda _: pop.dismiss()))
        pop.open()

    def master_edit_popup(self, idx):
        if idx < 0 or idx >= len(self.engine.characters):
            return
        ch = self.engine.characters[idx]
        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(8))
        inp_name = TextInput(text=ch["name"], multiline=False, size_hint_y=None, height=dp(44))
        inp_tags = TextInput(text=", ".join(ch.get("tags", [])), multiline=False, size_hint_y=None, height=dp(44))
        box.add_widget(Label(text="Имя персонажа:", size_hint_y=None, height=dp(26)))
        box.add_widget(inp_name)
        box.add_widget(Label(text="Теги (через запятую):", size_hint_y=None, height=dp(26)))
        box.add_widget(inp_tags)

        pop = Popup(title="Редактировать героя", content=box, size_hint=(0.92, 0.68), auto_dismiss=False)

        def _save(_inst):
            new_name = inp_name.text.strip()
            if not new_name:
                return
            new_tags = []
            for t in inp_tags.text.split(","):
                ct = t.strip().lower().replace(" ", "_")
                if ct and ct not in new_tags:
                    new_tags.append(ct)
            ch["name"] = new_name
            ch["tags"] = new_tags
            self.engine.save_db()
            pop.dismiss()
            self.open_master_db()

        def _delete(_inst):
            removed = self.engine.characters.pop(idx)
            self.engine.save_db()
            pop.dismiss()
            self.open_master_db()
            self.show_message("Удалено", f"Персонаж «{removed['name']}» удалён из базы.")

        box.add_widget(make_popup_btn("Сохранить изменения", (0.14, 0.55, 0.28, 1), _save))
        box.add_widget(make_popup_btn("Удалить героя", (0.62, 0.18, 0.22, 1), _delete))
        box.add_widget(make_popup_btn("Закрыть", (0.32, 0.34, 0.44, 1), lambda _: pop.dismiss()))
        pop.open()


if __name__ == "__main__":
    SuperAkinatorApp().run()
