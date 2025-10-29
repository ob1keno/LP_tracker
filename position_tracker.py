import time
import json
from datetime import datetime
from krystal_api import KrystalAPI
from database import Database
from telegram_bot import TelegramBot
from config import CONFIG

class PositionTracker:
    def __init__(self):
        self.api = KrystalAPI()
        self.db = Database()
        self.bot = TelegramBot()
        self.wallet_address = CONFIG['WALLET_ADDRESS']
    
    def get_simple_position_key(self, position):
        """Создать простой ключ для идентификации позиции"""
        position_id = position.get('position_id', '')
        pool_name = position.get('pool_name', '')
        return f"{position_id}_{pool_name}"
    
    def compare_positions(self, old_positions, new_positions):
        """Сравнить две позиции и найти изменения"""
        changes = []
        
        if not old_positions:
            # Первый запуск - считаем все позиции новыми
            for position in new_positions:
                changes.append(('new_position', position))
            return changes
        
        old_positions_dict = {self.get_simple_position_key(pos): pos for pos in old_positions}
        new_positions_dict = {self.get_simple_position_key(pos): pos for pos in new_positions}
        
        # Найти новые позиции
        for key, position in new_positions_dict.items():
            if key not in old_positions_dict:
                changes.append(('new_position', position))
        
        # Найти удаленные позиции
        for key, position in old_positions_dict.items():
            if key not in new_positions_dict:
                changes.append(('position_removed', position))
        
        return changes
    
    def process_positions(self):
        """Основной метод обработки позиций"""
        print(f"[{datetime.now()}] Проверяю позиции...")
        
        # Получить текущие позиции
        current_positions = self.api.get_liquidity_positions(self.wallet_address)
        if not current_positions:
            print("No positions data received")
            return
        
        # Получить предыдущий снимок
        previous_positions = self.db.get_last_snapshot(self.wallet_address)
        
        # Найти изменения
        changes = self.compare_positions(previous_positions, current_positions)
        
        # Обработать изменения
        for change_type, position_data in changes:
            self.handle_position_change(change_type, position_data)
        
        # Сохранить новый снимок
        self.db.save_snapshot(self.wallet_address, current_positions)
        
        if changes:
            print(f"Found {len(changes)} changes")
        else:
            print("No changes detected")
    
    def handle_position_change(self, change_type, position_data):
        """Обработать изменение позиции"""
        message_data = {
            'wallet': self.wallet_address,
            'protocol': position_data.get('protocol', 'Unknown'),
            'pool_name': position_data.get('pool_name', 'Unknown'),
            'value_usd': position_data.get('total_value_usd', 0),
            'tokens': position_data.get('tokens', []),
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        
        message = self.bot.format_position_message(change_type, message_data)
        
        # Отправить уведомление
        if self.bot.send_message(message):
            print(f"Notification sent: {change_type}")
        else:
            print(f"Failed to send notification: {change_type}")
    
    def run(self):
        """Запустить отслеживание"""
        print(f"Starting tracker for wallet: {self.wallet_address}")
        
        # Первоначальный снимок
        initial_positions = self.api.get_liquidity_positions(self.wallet_address)
        if initial_positions:
            self.db.save_snapshot(self.wallet_address, initial_positions)
            print("Initial snapshot saved")
        
        # Основной цикл
        while True:
            try:
                self.process_positions()
                time.sleep(CONFIG['POLLING_INTERVAL'])
            except KeyboardInterrupt:
                print("Tracker stopped by user")
                break
            except Exception as e:
                print(f"Error in main loop: {e}")
                time.sleep(CONFIG['POLLING_INTERVAL'])