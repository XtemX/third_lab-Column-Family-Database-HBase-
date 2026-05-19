import happybase
import time

class ActivityTracker:
    def __init__(self, host='localhost'):
        self.connection = happybase.Connection(host)
        self.table_name = 'UserActivity'
        self._init_db()

    def _init_db(self):
        """Етап 1: Створення схеми"""
        self.connection.open()
        if self.table_name.encode() not in self.connection.tables():
            # Створюємо одну сім'ю стовпців
            self.connection.create_table(self.table_name, {'ev': dict()})
        self.table = self.connection.table(self.table_name)

    def log_action(self, user_id, action_type, metadata=None):
        """Етап 2 & 3: Запис часу, типу дії та додаткових атрибутів"""
        ts = int(time.time() * 1000)
        reverse_ts = 9999999999999 - ts
        
        # Row Key: user123#99987654321
        row_key = f"{user_id}#{reverse_ts}".encode()
        
        data = {
            b'ev:action': action_type.encode(),
            b'ev:timestamp': str(ts).encode(),
        }
        
        # Додаємо додаткові атрибути (Етап 3)
        if metadata:
            for key, value in metadata.items():
                data[f'ev:{key}'.encode()] = str(value).encode()

        self.table.put(row_key, data)

    def get_history(self, user_id, limit=10):
        """Доступ до даних для конкретного користувача"""
        prefix = f"{user_id}#".encode()
        print(f"\n--- Історія для {user_id} (Останні {limit}) ---")
        
        # Scan за префіксом працює дуже швидко в HBase
        for key, data in self.table.scan(row_prefix=prefix, limit=limit):
            action = data[b'ev:action'].decode()
            t_str = data[b'ev:timestamp'].decode()
            # Декодуємо всі інші атрибути
            extra = {k.decode().split(':')[1]: v.decode() 
                     for k, v in data.items() if k != b'ev:action' and k != b'ev:timestamp'}
            
            print(f"[{t_str}] Діє: {action} | Деталі: {extra}")

# --- Тестування ---
tracker = ActivityTracker()

# Імітація роботи (Етап 2 & 3)
tracker.log_action("user_007", "login", {"device": "iPhone", "ip": "192.168.1.1"})
tracker.log_action("user_007", "view_product", {"prod_id": "laptop_4k", "duration": "45s"})
tracker.log_action("user_99", "search", {"query": "HBase tutorial"})

# Отримання даних
tracker.get_history("user_007")