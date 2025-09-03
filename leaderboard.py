# leaderboard.py
import sqlite3
import os

DATABASE_FILE = "leaderboard.db"

class Leaderboard:
    def __init__(self):
        self.conn = None
        self._init_database()
    
    def _init_database(self):
        """Инициализация базы данных"""
        try:
            self.conn = sqlite3.connect(DATABASE_FILE)
            cursor = self.conn.cursor()
            
            # Создаем таблицу если её нет
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Создаем индекс для быстрой сортировки
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_score ON scores (score DESC)')
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"Ошибка базы данных: {e}")
            # Создаем заглушку если база недоступна
            self.scores = []
    
    def add_score(self, username, score):
        """Добавление результата в базу данных"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                'INSERT INTO scores (username, score) VALUES (?, ?)',
                (username, score)
            )
            self.conn.commit()
            
            # Удаляем старые записи, оставляем только топ-10
            cursor.execute('''
                DELETE FROM scores 
                WHERE id NOT IN (
                    SELECT id FROM scores 
                    ORDER BY score DESC, timestamp DESC 
                    LIMIT 10
                )
            ''')
            self.conn.commit()
            
        except sqlite3.Error as e:
            print(f"Ошибка при добавлении результата: {e}")
    
    def get_top(self, n=5):
        """Получение топ-N результатов"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('''
                SELECT username, score 
                FROM scores 
                ORDER BY score DESC, timestamp DESC 
                LIMIT ?
            ''', (n,))
            
            results = []
            for row in cursor.fetchall():
                results.append({"username": row[0], "score": row[1]})
            
            return results
            
        except sqlite3.Error as e:
            print(f"Ошибка при получении рейтинга: {e}")
            return []
    
    def get_all_scores(self):
        """Получение всех результатов (Только для отладки!!!)"""
        try:
            cursor = self.conn.cursor()
            cursor.execute('SELECT username, score, timestamp FROM scores ORDER BY score DESC')
            return cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Ошибка при получении всех результатов: {e}")
            return []
    
    def close(self):
        """Закрытие соединения с базой данных"""
        if self.conn:
            self.conn.close()
    
    def __del__(self):
        """Деструктор для автоматического закрытия соединения"""
        self.close()