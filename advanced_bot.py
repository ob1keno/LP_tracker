import time
import json
from datetime import datetime
from krystal_api import KrystalAPI
from database import Database
from telegram_bot import TelegramBot
from config import CONFIG

class AdvancedBot:
    """Продвинутый бот для отслеживания ребалансировки и комиссий"""
    
    def __init__(self):
        self.api = KrystalAPI()
        self.db = Database()
        self.bot = TelegramBot()
        self.wallet_address = CONFIG['WALLET_ADDRESS']
        self.polling_interval = CONFIG['POLLING_INTERVAL']
        
        # Для отслеживания изменений в существующих позициях
        self.last_positions_snapshot = {}
        
    def run(self):
        """Запуск продвинутого бота"""
        print("🎯 ЗАПУСК ПРОДВИНУТОГО БОТА")
        print("=" * 60)
        print(f"👤 Кошелек: {self.wallet_address}")
        print("📊 Отслеживает: новые позиции, закрытия, ребалансировку, комиссии")
        print("=" * 60)
        
        # Начальное сообщение
        start_msg = f"""
🤖 <b>Продвинутый Krystal Bot запущен!</b>

👤 Кошелек: {self.wallet_address[:8]}...{self.wallet_address[-6:]}
⏰ Интервал: {self.polling_interval//60} минут

📊 <b>Отслеживает:</b>
✅ Новые позиции
✅ Закрытие позиций  
✅ Ребалансировку
✅ Сбор комиссий
✅ Изменение ликвидности
✅ Изменение APR

🚀 Готов к работе!
        """
        self.bot.send_message(start_msg)
        
        # Первоначальный снимок
        self.initialize_snapshot()
        
        cycle = 0
        while True:
            try:
                cycle += 1
                current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                print(f"\n🔄 Цикл {cycle} - {current_time}")
                
                self.check_advanced_changes()
                
                print(f"⏰ Следующая проверка через {self.polling_interval//60} минут...")
                time.sleep(self.polling_interval)
                
            except KeyboardInterrupt:
                print("\n🛑 Остановлено")
                break
            except Exception as e:
                print(f"❌ Ошибка: {e}")
                time.sleep(60)
    
    def initialize_snapshot(self):
        """Инициализирует начальный снимок позиций"""
        print("📸 Создаю начальный снимок позиций...")
        positions = self.api.get_open_positions(self.wallet_address)
        
        if positions:
            for position in positions:
                self.last_positions_snapshot[position['position_id']] = {
                    'liquidity': position['liquidity'],
                    'unclaimed_fees': position['unclaimed_fees'],
                    'apr': position['apr'],
                    'total_value_usd': position['total_value_usd'],
                    'tokens': position['tokens'].copy() if position['tokens'] else [],
                    'pool_name': position['pool_name'],
                    'timestamp': datetime.now()
                }
            print(f"✅ Снимок создан: {len(positions)} позиций")
    
    def check_advanced_changes(self):
        """Проверяет расширенный набор изменений"""
        current_positions = self.api.get_open_positions(self.wallet_address)
        
        if not current_positions:
            print("❌ Не удалось получить позиции")
            return
        
        # 1. Проверяем новые/закрытые позиции
        self.check_position_changes(current_positions)
        
        # 2. Проверяем изменения в существующих позициях
        self.check_position_updates(current_positions)
        
        # Обновляем снимок
        self.update_snapshot(current_positions)
    
    def check_position_changes(self, current_positions):
        """Проверяет добавление/удаление позиций"""
        current_ids = {p['position_id'] for p in current_positions}
        last_ids = set(self.last_positions_snapshot.keys())
        
        # Новые позиции
        new_ids = current_ids - last_ids
        for pos_id in new_ids:
            new_pos = next(p for p in current_positions if p['position_id'] == pos_id)
            self.send_position_notification('new_position', new_pos)
        
        # Закрытые позиции
        removed_ids = last_ids - current_ids
        for pos_id in removed_ids:
            old_pos = self.last_positions_snapshot[pos_id]
            self.send_position_notification('position_removed', old_pos)
    
    def check_position_updates(self, current_positions):
        """Проверяет изменения в существующих позициях"""
        for position in current_positions:
            pos_id = position['position_id']
            
            if pos_id in self.last_positions_snapshot:
                last_pos = self.last_positions_snapshot[pos_id]
                current_pos = position
                
                # Проверяем различные типы изменений
                self.check_liquidity_change(last_pos, current_pos)
                self.check_fees_change(last_pos, current_pos)
                # self.check_apr_change(last_pos, current_pos)
                self.check_rebalancing(last_pos, current_pos)
    
    def check_liquidity_change(self, last_pos, current_pos):
        """Проверяет изменение ликвидности"""
        last_liq = last_pos['liquidity']
        current_liq = current_pos['liquidity']
        
        # Изменение более чем на 1%
        if abs(current_liq - last_liq) > last_liq * 0.01:
            change_percent = ((current_liq - last_liq) / last_liq) * 100
            
            message = f"""
💰 <b>ИЗМЕНЕНИЕ ЛИКВИДНОСТИ</b>

🏊 Пул: {current_pos['pool_name']}
📈 Изменение: {change_percent:+.2f}%
💵 Было: ${last_liq:.2f}
💵 Стало: ${current_liq:.2f}
🔄 Разница: ${current_liq - last_liq:+.2f}

⏰ Время: {datetime.now().strftime('%H:%M:%S')}
            """
            self.bot.send_message(message)
    
    def check_fees_change(self, last_pos, current_pos):
        """Проверяет сбор комиссий"""
        last_fees = last_pos['unclaimed_fees']
        current_fees = current_pos['unclaimed_fees']
        
        # Если комиссии уменьшились - значит собрали
        if current_fees < last_fees and last_fees > 0:
            collected_fees = last_fees - current_fees
            
            message = f"""
🎁 <b>СОБРАНЫ КОМИССИИ</b>

🏊 Пул: {current_pos['pool_name']}
💰 Собрано: ${collected_fees:.2f}
📊 Осталось: ${current_fees:.2f}

⏰ Время: {datetime.now().strftime('%H:%M:%S')}
            """
            self.bot.send_message(message)
    
    def check_apr_change(self, last_pos, current_pos):
        """Проверяет изменение APR"""
        last_apr = last_pos['apr']
        current_apr = current_pos['apr']
        
        # Изменение APR более чем на 10%
        if abs(current_apr - last_apr) > 10:
            message = f"""
📊 <b>ИЗМЕНЕНИЕ APR</b>

🏊 Пул: {current_pos['pool_name']}
📈 Было: {last_apr:.2f}%
📈 Стало: {current_apr:.2f}%
🔄 Изменение: {current_apr - last_apr:+.2f}%

⏰ Время: {datetime.now().strftime('%H:%M:%S')}
            """
            self.bot.send_message(message)
    
    def check_rebalancing(self, last_pos, current_pos):
        """Проверяет признаки ребалансировки"""
        # Ребалансировка обычно сопровождается изменением состава токенов
        # или значительным изменением стоимости
        
        last_tokens = last_pos['tokens']
        current_tokens = current_pos['tokens']
        last_value = last_pos['total_value_usd']
        current_value = current_pos['total_value_usd']
        
        # Если стоимость изменилась значительно, но ликвидность не менялась
        # это может быть ребалансировка
        value_change_pct = abs(current_value - last_value) / last_value * 100
        
        if value_change_pct > 5:  # Изменение стоимости более 5%
            message = f"""
🔄 <b>ВОЗМОЖНА РЕБАЛАНСИРОВКА</b>

🏊 Пул: {current_pos['pool_name']}
💰 Изменение стоимости: {value_change_pct:+.2f}%
💵 Было: ${last_value:.2f}
💵 Стало: ${current_value:.2f}

📊 <b>Детали:</b>
{self.format_token_changes(last_tokens, current_tokens)}

⏰ Время: {datetime.now().strftime('%H:%M:%S')}
            """
            self.bot.send_message(message)
    
    def format_token_changes(self, last_tokens, current_tokens):
        """Форматирует изменения в токенах"""
        if not last_tokens or not current_tokens:
            return "   - Недостаточно данных о токенах"
        
        lines = []
        for i, (last_token, current_token) in enumerate(zip(last_tokens, current_tokens)):
            if i >= 2:  # Показываем только первые 2 токена
                break
                
            symbol = current_token.get('symbol', 'UNKNOWN')
            last_amount = last_token.get('amount', 0)
            current_amount = current_token.get('amount', 0)
            
            if last_amount > 0:
                change_pct = ((current_amount - last_amount) / last_amount) * 100
                lines.append(f"   - {symbol}: {change_pct:+.2f}%")
            else:
                lines.append(f"   - {symbol}: новая позиция")
        
        return "\n".join(lines)
    
    def send_position_notification(self, event_type, position_data):
        """Отправляет уведомление о изменении позиции"""
        message_data = {
            'wallet': self.wallet_address,
            'chain': position_data.get('chain', 'Unknown'),
            'protocol': position_data.get('protocol', 'Unknown'),
            'pool_name': position_data.get('pool_name', 'Unknown'),
            'value_usd': position_data.get('total_value_usd', 0),
            'profit_loss': position_data.get('profit_loss', 0),
            'unclaimed_fees': position_data.get('unclaimed_fees', 0),
            'apr': position_data.get('apr', 0),
            'tokens': position_data.get('tokens', []),
            'timestamp': datetime.now().strftime('%H:%M:%S')
        }
        
        message = self.bot.format_position_message(event_type, message_data)
        self.bot.send_message(message)
    
    def update_snapshot(self, current_positions):
        """Обновляет снимок позиций"""
        new_snapshot = {}
        for position in current_positions:
            new_snapshot[position['position_id']] = {
                'liquidity': position['liquidity'],
                'unclaimed_fees': position['unclaimed_fees'],
                'apr': position['apr'],
                'total_value_usd': position['total_value_usd'],
                'tokens': position['tokens'].copy() if position['tokens'] else [],
                'pool_name': position['pool_name'],
                'timestamp': datetime.now()
            }
        
        self.last_positions_snapshot = new_snapshot
        print(f"✅ Снимок обновлен: {len(new_snapshot)} позиций")

def main():
    print("🎯 ПРОДВИНУТЫЙ БОТ KRYSTAL LP TRACKER")
    print("=" * 60)
    bot = AdvancedBot()
    bot.run()

if __name__ == "__main__":
    main()