import requests
from config import CONFIG

class TelegramBot:
    def __init__(self):
        self.token = CONFIG['TELEGRAM_BOT_TOKEN']
        self.chat_id = CONFIG['TELEGRAM_CHAT_ID']
        self.base_url = f"https://api.telegram.org/bot{self.token}"
    
    def send_message(self, text):
        """Отправить сообщение в Telegram"""
        try:
            url = f"{self.base_url}/sendMessage"
            payload = {
                'chat_id': self.chat_id,
                'text': text,
                'parse_mode': 'HTML'
            }
            response = requests.post(url, json=payload)
            return response.status_code == 200
        except Exception as e:
            print(f"Telegram error: {e}")
            return False
    
    def format_position_message(self, event_type, data):
        """Форматировать сообщение о изменении позиции"""
        wallet_short = f"{data['wallet'][:8]}...{data['wallet'][-6:]}"
        
        if event_type == 'new_position':
            # Форматируем APR с двумя знаками после запятой
            apr_formatted = f"{data.get('apr', 0):.2f}%"
            
            message = f"""
🆕 <b>НОВАЯ LP ПОЗИЦИЯ</b>

👤 Кошелек: {wallet_short}
🌐 Сеть: {data.get('chain', 'Unknown')}
🔄 Протокол: {data.get('protocol', 'Unknown')}
💧 Пул: {data.get('pool_name', 'Unknown')}

💰 <b>Финансовые показатели:</b>
   💵 Стоимость: ${data.get('value_usd', 0):.2f}
   📈 PnL: ${data.get('profit_loss', 0):.2f}
   🎁 Невыплаченные fees: ${data.get('unclaimed_fees', 0):.2f}
   📊 APR: {apr_formatted}

{self.format_tokens_detailed(data.get('tokens', []))}

⏰ Обнаружено: {data.get('timestamp', 'now')}
            """
            
            return message
        
        elif event_type == 'position_removed':
            message = f"""
🗑️ <b>LP ПОЗИЦИЯ ЗАКРЫТА</b>

👤 Кошелек: {wallet_short}
🌐 Сеть: {data.get('chain', 'Unknown')}
🔄 Протокол: {data.get('protocol', 'Unknown')}  
💧 Пул: {data.get('pool_name', 'Unknown')}

💰 Выведено: ${data.get('value_usd', 0):.2f}
📈 Итоговый PnL: ${data.get('profit_loss', 0):.2f}

⏰ Обнаружено: {data.get('timestamp', 'now')}
            """
            
            return message
        
        return f"Изменение в LP позиции: {event_type}"
    
    def format_tokens_detailed(self, tokens):
        """Форматировать детальную информацию о токенах"""
        if not tokens:
            return "🪙 <b>Токены:</b>\n   - Нет данных о токенах"
        
        token_lines = ["🪙 <b>Токены:</b>"]
        for token in tokens:
            symbol = token.get('symbol', 'UNKNOWN')
            amount = token.get('amount', 0)
            value_usd = token.get('value_usd', 0)
            
            # Форматируем количество в читаемом виде
            if amount >= 1000:
                amount_str = f"{amount:,.0f}"
            elif amount >= 1:
                amount_str = f"{amount:.2f}"
            else:
                amount_str = f"{amount:.6f}"
            
            token_lines.append(f"   - {amount_str} {symbol} (${value_usd:.2f})")
        
        return "\n".join(token_lines)