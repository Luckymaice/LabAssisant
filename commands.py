import re
from datetime import datetime
import threading
import time
from knowledge_base import KnowledgeBase
from emergency_protocols import EmergencyProtocols


class CommandProcessor:
    """Обработчик команд для лабораторного помощника"""

    def __init__(self, voice_engine):
        self.voice = voice_engine
        self.knowledge = KnowledgeBase()
        self.emergency = EmergencyProtocols(self.voice)

        # Регистрация команд
        self.commands = {
            'привет': self.cmd_hello,
            'помощь': self.cmd_help,
            'реагент': self.cmd_reagent_info,
            'безопасность': self.cmd_safety,
            'инструкция': self.cmd_instruction,
            'эксперимент': self.cmd_experiment,
            'чс': self.cmd_emergency,
            'авария': self.cmd_emergency,
            'список': self.cmd_list_reagents,
            'пожар': self.cmd_fire,  # Изменено: отдельная функция
            'разлив': self.cmd_spill,  # Изменено: отдельная функция
            'ожог': self.cmd_burn,  # Изменено: отдельная функция
            'порез': self.cmd_cut,  # Изменено: отдельная функция
            'таймер': self.cmd_timer,
            'время': self.cmd_time,
            'пока': self.cmd_goodbye,
        }

        self.active_timers = []

    def process(self, command_text):
        """Обработка голосовой команды"""
        if not command_text:
            return

        print(f"Обработка команды: {command_text}")

        # Небольшая задержка для стабилизации
        time.sleep(0.5)

        # Проверяем точное совпадение
        for cmd, handler in self.commands.items():
            if cmd in command_text:
                try:
                    handler(command_text)
                except Exception as e:
                    print(f"Ошибка при выполнении команды {cmd}: {e}")
                    self.voice.speak("Произошла ошибка при выполнении команды")
                return

        # Если команда не распознана
        self.voice.speak("Я не понял команду. Скажите 'помощь' для списка команд.")

    def cmd_hello(self, text):
        """Приветствие"""
        self.voice.speak("Здравствуйте! Я лабораторный ассистент. Чем могу помочь?")

    def cmd_help(self, text):
        """Справка"""
        help_text = (
            "Доступные команды: "
            "'реагент название' - информация о реактиве, "
            "'безопасность ситуация' - правила безопасности, "
            "'инструкция название' - инструкция к опыту, "
            "'чс ситуация' - действия при ЧС, "
            "'пожар', 'разлив', 'ожог', 'порез' - экстренная помощь, "
            "'таймер минуты' - установить таймер, "
            "'время' - текущее время, "
            "'пока' - завершить работу"
        )
        self.voice.speak(help_text)

    def cmd_list_reagents(self, text):
        """Показать список всех реагентов"""
        reagents = self.knowledge.list_all_reagents()
        if reagents:
            self.voice.speak("В базе данных есть следующие реагенты:")
            reagent_names = [r[0] for r in reagents[:5]]  # Первые 5
            self.voice.speak(", ".join(reagent_names))
            if len(reagents) > 5:
                self.voice.speak(f"и еще {len(reagents) - 5} реагентов")
        else:
            self.voice.speak("База данных реагентов пуста")

    def cmd_reagent_info(self, text):
        """Информация о реактиве"""
        # Извлекаем название реактива из команды
        match = re.search(r'реагент\s+(.+)', text)
        if match:
            reagent_name = match.group(1)
            info = self.knowledge.get_reagent_info(reagent_name)

            if info:
                response = (f"Реагент: {info['name']} ({info['formula']}). "
                            f"Класс опасности: {info['hazard_class']}. "
                            f"Хранение: {info['storage']}. "
                            f"При попадании: {info['first_aid']}. "
                            f"Нейтрализатор: {info['neutralizer']}")
            else:
                response = f"Реагент {reagent_name} не найден в базе."
        else:
            response = "Скажите: реагент [название]"

        self.voice.speak(response)

    def cmd_safety(self, text):
        """Правила безопасности"""
        match = re.search(r'безопасность\s+(.+)', text)
        if match:
            context = match.group(1)
            rule = self.knowledge.get_safety_rule(context)
            if rule:
                response = rule
            else:
                response = f"Не найдено правил безопасности для: {context}"
        else:
            response = "Скажите: безопасность [ситуация]"

        self.voice.speak(response)

    def cmd_emergency(self, text):
        """Общая команда ЧС"""
        # Извлекаем описание ситуации
        match = re.search(r'(?:чс|авария)\s+(.+)', text)
        if match:
            situation = match.group(1)
            self.voice.speak("Внимание! Запускаю протокол чрезвычайной ситуации.")
            self.emergency.assess_situation(situation)
        else:
            self.voice.speak("Опишите ситуацию. Например: 'чс пожар' или 'авария разлив кислоты'")

    def cmd_fire(self, text):
        """Команда пожар"""
        self.voice.speak("Внимание! Запускаю протокол при пожаре.")
        self.emergency.fire_protocol()

    def cmd_spill(self, text):
        """Команда разлив"""
        self.voice.speak("Внимание! Запускаю протокол при разливе.")
        # Пытаемся извлечь вещество из команды
        match = re.search(r'разлив\s+(.+)', text)
        if match:
            substance = match.group(1)
            self.emergency.spill_protocol(f"разлив {substance}")
        else:
            self.emergency.spill_protocol("разлив неизвестного вещества")

    def cmd_burn(self, text):
        """Команда ожог"""
        self.voice.speak("Внимание! Запускаю протокол при ожоге.")
        self.emergency.burn_protocol()

    def cmd_cut(self, text):
        """Команда порез"""
        self.voice.speak("Внимание! Запускаю протокол при порезе.")
        self.emergency.cut_protocol()

    def cmd_timer(self, text):
        """Установка таймера"""
        match = re.search(r'таймер\s+(\d+)', text)
        if match:
            minutes = int(match.group(1))
            seconds = minutes * 60

            def timer_func():
                time.sleep(seconds)
                self.voice.speak(f"Внимание! Таймер на {minutes} минут истек.")

            timer = threading.Thread(target=timer_func, daemon=True)
            timer.start()
            self.active_timers.append(timer)

            self.voice.speak(f"Таймер на {minutes} минут запущен.")
        else:
            self.voice.speak("Скажите: таймер [количество минут]")

    def cmd_time(self, text):
        """Текущее время"""
        now = datetime.now().strftime("%H:%M")
        self.voice.speak(f"Текущее время: {now}")

    def cmd_goodbye(self, text):
        """Завершение работы"""
        self.voice.speak("До свидания! Будьте осторожны в лаборатории.")
        self.voice.stop_listening()

    def cmd_instruction(self, text):
        """Получение инструкции"""
        self.voice.speak("Функция инструкций находится в разработке.")

    def cmd_experiment(self, text):
        """Информация об эксперименте"""
        self.voice.speak("Функция экспериментов находится в разработке.")