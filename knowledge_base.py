import sqlite3
import os

class KnowledgeBase:
    """База знаний лабораторного помощника"""

    def __init__(self, db_path="data/reagents.db"):
        self.db_path = db_path
        self._init_database()

        self.reagent_synonyms = {
            # Кислоты
            'соляная': 'Соляная кислота',
            'хлороводородная': 'Соляная кислота',
            'серная': 'Серная кислота',
            'сульфатная': 'Серная кислота',
            'азотная': 'Азотная кислота',
            'нитратная': 'Азотная кислота',

            # Щелочи
            'натрия гидроксид': 'Натрия гидроксид',
            'едкий натр': 'Натрия гидроксид',
            'каустик': 'Натрия гидроксид',
            'калия гидроксид': 'Калия гидроксид',
            'едкое кали': 'Калия гидроксид',

            # Соли
            'поваренная соль': 'Натрия хлорид',
            'медный купорос': 'Меди сульфат',
            'марганцовка': 'Калия перманганат',

            # Растворители
            'спирт': 'Этанол',
            'этиловый спирт': 'Этанол',
        }

        # Заранее загруженные инструкции
        self.safety_rules = {
            "кислота": "При работе с кислотами используйте защитные очки и перчатки. Работайте в вытяжном шкафу.",
            "щелочь": "Щелочи едкие вещества. Избегайте попадания на кожу и в глаза.",
            "нагревание": "При нагревании используйте термостойкую посуду. Не оставляйте без присмотра.",
            "газ": "При работе с газами обеспечьте хорошую вентиляцию.",
        }

        self.emergency_instructions = {
            "пожар": "1. Отойдите от огня\n2. Вызовите пожарную службу (101)\n3. Используйте огнетушитель\n4. Покиньте помещение",
            "разлив": "1. Отойдите от места разлива\n2. Определите вещество\n3. Используйте нейтрализатор\n4. Проветрите помещение",
            "ожог": "1. Промойте холодной водой 15 минут\n2. Обратитесь к врачу\n3. Сообщите лаборанту",
        }

    def _init_database(self):
        """Инициализация базы данных"""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Таблица реактивов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reagents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                formula TEXT,
                hazard_class INTEGER,
                storage_conditions TEXT,
                first_aid TEXT,
                neutralizer TEXT,
                UNIQUE(name)
            )
        ''')

        # Таблица экспериментов
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                reagents_needed TEXT,
                safety_notes TEXT,
                procedure TEXT
            )
        ''')

        # Заполняем начальными данными
        self._populate_initial_data(cursor)

        conn.commit()
        conn.close()

    def _populate_initial_data(self, cursor):
        """Заполнение базы начальными данными с большим количеством реагентов"""

        reagents = [
            # Кислоты
            ("Серная кислота", "H2SO4", 2, "Стеклянная тара, отдельно от органики",
             "Промыть водой 15 минут, обратиться к врачу", "Сода (NaHCO3)"),
            ("Соляная кислота", "HCl", 2, "Стеклянная тара, вентиляция",
             "Промыть водой, содовый раствор", "Содовый раствор"),
            ("Азотная кислота", "HNO3", 2, "Стеклянная тара, темное место",
             "Промыть водой, обратиться к врачу", "Сода (NaHCO3)"),
            ("Уксусная кислота", "CH3COOH", 3, "Стеклянная тара, вентиляция",
             "Промыть водой", "Содовый раствор"),

            # Щелочи
            ("Натрия гидроксид", "NaOH", 2, "Пластиковая тара, сухое место",
             "Промыть водой, раствор борной кислоты", "Раствор уксуса"),
            ("Калия гидроксид", "KOH", 2, "Пластиковая тара, сухое место",
             "Промыть водой, раствор борной кислоты", "Раствор уксуса"),
            ("Аммиак", "NH3", 3, "Герметичная тара, холод",
             "Свежий воздух, промыть глаза водой", "Раствор лимонной кислоты"),

            # Соли
            ("Натрия хлорид", "NaCl", 0, "Сухое место, любая тара",
             "Промыть водой", "Не требуется"),
            ("Меди сульфат", "CuSO4", 3, "Стеклянная тара, сухое место",
             "Промыть водой, обратиться к врачу", "Не требуется"),
            ("Калия перманганат", "KMnO4", 2, "Стеклянная тара, отдельно от органики",
             "Промыть водой, обратиться к врачу", "Тиосульфат натрия"),

            # Органические растворители
            ("Этанол", "C2H5OH", 3, "Стеклянная тара, вентиляция, от огня",
             "Промыть водой, свежий воздух", "Песок"),
            ("Ацетон", "C3H6O", 3, "Стеклянная тара, от огня",
             "Промыть водой, свежий воздух", "Песок"),
        ]

        for reagent in reagents:
            try:
                cursor.execute('''
                    INSERT OR IGNORE INTO reagents 
                    (name, formula, hazard_class, storage_conditions, first_aid, neutralizer)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', reagent)
            except Exception as e:
                print(f"Ошибка при добавлении реагента {reagent[0]}: {e}")

    def get_reagent_info(self, reagent_name):
        """Получение информации о реактиве с поддержкой синонимов"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Приводим поисковый запрос к нижнему регистру
        search_term = reagent_name.lower().strip()
        original_search = search_term

        print(f"🔍 Поиск: '{search_term}'")

        # Проверяем синонимы
        for synonym, real_name in self.reagent_synonyms.items():
            if synonym in search_term:
                print(f"📝 Найден синоним: '{synonym}' -> '{real_name}'")
                search_term = real_name.lower()
                break

        # Точное совпадение
        cursor.execute('''
            SELECT * FROM reagents 
            WHERE LOWER(name) = ? OR LOWER(formula) = ?
        ''', (search_term, search_term))

        result = cursor.fetchone()

        # Если точное совпадение не найдено, ищем по началу названия
        if not result:
            cursor.execute('''
                SELECT * FROM reagents 
                WHERE LOWER(name) LIKE ? OR LOWER(formula) LIKE ?
            ''', (f'{search_term}%', f'{search_term}%'))
            result = cursor.fetchone()

        # Поиск по ключевым словам
        if not result and ' ' in search_term:
            words = [w for w in search_term.split() if len(w) > 2]

            # Сначала ищем точное сочетание слов
            for word in words:
                cursor.execute('''
                    SELECT * FROM reagents 
                    WHERE LOWER(name) LIKE ? OR LOWER(formula) LIKE ?
                ''', (f'%{word}%', f'%{word}%'))
                result = cursor.fetchone()
                if result:
                    # Проверяем, что найденное название содержит большинство искомых слов
                    result_name = result[1].lower()
                    matches = sum(1 for w in words if w in result_name)
                    if matches >= len(words) - 1:  # Хотя бы все слова кроме одного
                        break
                    else:
                        result = None

        conn.close()

        if result:
            print(f"✅ Найдено: {result[1]} ({result[2]})")
            return {
                'name': result[1],
                'formula': result[2],
                'hazard_class': result[3],
                'storage': result[4],
                'first_aid': result[5],
                'neutralizer': result[6]
            }

        print("❌ Реагент не найден")
        return None
    def get_safety_rule(self, context):
        """Получение правил безопасности по контексту"""
        for key, rule in self.safety_rules.items():
            if key in context.lower():
                return rule
        return None

    def get_emergency_instruction(self, situation):
        """Получение инструкции по ЧС"""
        for key, instruction in self.emergency_instructions.items():
            if key in situation.lower():
                return instruction
        return None

    def list_all_reagents(self):
        """Показать все реагенты в базе (для отладки)"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT name, formula FROM reagents ORDER BY name')
        results = cursor.fetchall()
        conn.close()

        print("📋 Реагенты в базе данных:")
        for name, formula in results:
            print(f"   - {name} ({formula})")

        return results