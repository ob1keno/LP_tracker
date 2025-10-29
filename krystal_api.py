import requests
import json
from datetime import datetime
from config import CONFIG

class KrystalAPI:
    def __init__(self):
        self.base_url = "https://api.krystal.app"
    
    def get_open_positions(self, wallet_address):
        """Получить открытые LP позиции"""
        try:
            endpoint = "/all/v2/lp/userPositions"
            url = f"{self.base_url}{endpoint}"
            
            params = {
                'addresses': wallet_address,
                'walletAddress': wallet_address,
                'chainIds[0]': 1,
                'chainIds[1]': 56,
                'chainIds[2]': 137,
                'chainIds[3]': 43114,
                'chainIds[4]': 42161,
                'chainIds[5]': 10,
                'chainIds[6]': 8453,
                'chainIds[7]': 146,
                'chainIds[8]': 80094,
                'chainIds[9]': 2020,
                'chainIds[10]': 130,
                'chainIds[11]': 999,
                'chainIds[12]': 101,
                'quoteSymbols': 'usd',
                'offset': 0,
                'orderBy': 'liquidity',
                'positionStatus': 'open',
                'limit': 1000,
                'protocols': 'Uniswap V2,Uniswap V3,Uniswap V4,PancakeSwap V2,PancakeSwap V3,PancakeSwap Infinity,Aerodrome Concentrated,Trader Joe,SushiSwap V2,SushiSwap V3,QuickSwap V2,QuickSwap V3,QuickSwap Gamma,Camelot V2,Camelot V3,THENA,Raydium Concentrated,Raydium Standard,Shadow Concentrated,Wagmi V3,SwapX Concentrated,Kodiak Concentrated,Katana V2,Katana V3,Project X V3,HyperSwap V3,Upheaval V3,Blackhole Concentrated',
                'isIncludeSpamPosition': 'true',
                'refreshAll': 'false'
            }
            
            print(f"📡 Запрос открытых позиций: {endpoint}")
            
            headers = {
                'Accept': 'application/json, text/plain, */*',
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Origin': 'https://defi.krystal.app',
                'Referer': 'https://defi.krystal.app/'
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=30)
            print(f"Статус: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Данные получены успешно!")
                
                # Анализируем структуру
                positions = self.parse_positions_correctly(data)
                print(f"🎯 Найдено открытых позиций: {len(positions)}")
                
                return positions
            else:
                print(f"❌ Ошибка API: {response.status_code}")
                return []
                
        except Exception as e:
            print(f"❌ Исключение: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def parse_positions_correctly(self, data):
        """Парсит позиции из правильной структуры"""
        positions = []
        
        try:
            # Структура из анализа: данные содержат ключ 'positions'
            if isinstance(data, dict) and 'positions' in data:
                positions_data = data['positions']
                print(f"📊 Найден список позиций: {len(positions_data)} элементов")
                
                valid_positions = 0
                for pos_data in positions_data:
                    position = self.create_position_from_correct_structure(pos_data)
                    if position and position['total_value_usd'] > 0:
                        positions.append(position)
                        valid_positions += 1
                        print(f"  ✅ Позиция {valid_positions}: {position['pool_name']} - ${position['total_value_usd']:.2f}")
                
                print(f"🎯 Валидных позиций: {valid_positions}/{len(positions_data)}")
            
            return positions
            
        except Exception as e:
            print(f"❌ Ошибка парсинга: {e}")
            return []
    
    def create_position_from_correct_structure(self, pos_data):
        """Создает позицию из правильной структуры данных"""
        try:
            if not isinstance(pos_data, dict):
                return None
            
            # Основные поля из реальной структуры
            position_id = pos_data.get('id', '')
            chain_id = pos_data.get('chainId', 0)
            
            # Получаем информацию о пуле
            pool_info = pos_data.get('pool', {})
            pool_name = self.get_pool_name_from_pool(pool_info)
            
            # Получаем стоимость - используем currentUnderlyingValue как основную
            current_underlying_value = self.safe_float(pos_data.get('currentUnderlyingValue', 0))
            current_position_value = self.safe_float(pos_data.get('currentPositionValue', 0))
            liquidity = self.normalize_liquidity_value(pos_data.get('liquidity', 0))
            
            # Используем currentUnderlyingValue как основную стоимость
            total_value_usd = current_underlying_value
            if total_value_usd <= 0:
                total_value_usd = current_position_value
            if total_value_usd <= 0:
                total_value_usd = liquidity
            
            # Получаем протокол из информации о пуле
            protocol = pool_info.get('project', 'Unknown')
            
            # Извлекаем токены правильно
            tokens = self.extract_tokens_properly(pos_data, pool_info)
            
            # Получаем APR и умножаем на 100 для правильного отображения %
            raw_apr = self.safe_float(pos_data.get('apr', 0))
            apr_percentage = raw_apr * 100
            
            position = {
                'position_id': position_id,
                'chain': self.get_chain_name(chain_id),
                'protocol': protocol,
                'pool_name': pool_name,
                'liquidity': liquidity,
                'profit_loss': self.safe_float(pos_data.get('pnl', 0)),
                'unclaimed_fees': self.safe_float(pos_data.get('feePending', 0)),
                'total_value_usd': total_value_usd,
                'tokens': tokens,
                'age_days': self.calculate_age_days(pos_data.get('openedTime')),
                'apr': apr_percentage  # Теперь правильное значение в %
            }
            
            return position
            
        except Exception as e:
            print(f"❌ Ошибка создания позиции: {e}")
            return None
    
    def normalize_liquidity_value(self, liquidity):
        """Нормализует значение ликвидности"""
        try:
            liquidity_float = self.safe_float(liquidity)
            
            # Если значение слишком большое (возможно ошибка парсинга), ограничиваем
            if liquidity_float > 1e12:  # Больше 1 триллиона
                # Пробуем разделить на большое число (возможно это значение в wei)
                normalized = liquidity_float / 1e18
                if normalized < 1e6:  # Если после нормализации разумное значение
                    return normalized
            
            return liquidity_float
            
        except:
            return 0.0
    
    def get_pool_name_from_pool(self, pool_info):
        """Создает название пула из информации о пуле"""
        if not pool_info:
            return "Unknown Pool"
        
        try:
            # Пробуем получить токены из poolInfo
            tokens = pool_info.get('tokenAmounts', [])
            if tokens and len(tokens) >= 2:
                token0 = tokens[0].get('token', {}).get('symbol', 'Unknown')
                token1 = tokens[1].get('token', {}).get('symbol', 'Unknown')
                return f"{token0}/{token1}"
            
            # Альтернативный способ - из id пула
            pool_id = pool_info.get('id', '')
            if pool_id:
                return f"Pool {pool_id[:8]}..."
            
            return "Unknown Pool"
            
        except:
            return "Unknown Pool"
    
    def extract_tokens_properly(self, pos_data, pool_info):
        """Правильно извлекает информацию о токенах"""
        tokens = []
        
        try:
            # Способ 1: Из currentAmounts в позиции
            current_amounts = pos_data.get('currentAmounts', [])
            if current_amounts:
                for amount_data in current_amounts:
                    token = self.extract_token_from_amount_data(amount_data)
                    if token:
                        tokens.append(token)
            
            # Способ 2: Из tokenAmounts в poolInfo
            if not tokens:
                token_amounts = pool_info.get('tokenAmounts', [])
                for amount_data in token_amounts:
                    token = self.extract_token_from_amount_data(amount_data)
                    if token:
                        tokens.append(token)
            
            # Способ 3: Из providedAmounts в позиции
            if not tokens:
                provided_amounts = pos_data.get('providedAmounts', [])
                for amount_data in provided_amounts:
                    token = self.extract_token_from_amount_data(amount_data)
                    if token:
                        tokens.append(token)
            
            return tokens
            
        except Exception as e:
            print(f"❌ Ошибка извлечения токенов: {e}")
            return []
    
    def extract_token_from_amount_data(self, amount_data):
        """Извлекает информацию о токене из данных amount"""
        try:
            if not isinstance(amount_data, dict):
                return None
            
            token_info = amount_data.get('token', {})
            if not token_info:
                return None
            
            # Получаем amount и нормализуем его
            raw_amount = amount_data.get('amount', 0)
            amount = self.normalize_token_amount(raw_amount, token_info.get('decimals', 18))
            
            # Получаем цену
            price = self.safe_float(token_info.get('price', 0))
            
            # Получаем стоимость или вычисляем
            value_usd = self.safe_float(amount_data.get('valueUSD', 0))
            if value_usd <= 0 and amount > 0 and price > 0:
                value_usd = amount * price
            
            token = {
                'symbol': token_info.get('symbol', 'UNKNOWN'),
                'amount': amount,
                'price': price,
                'value_usd': value_usd,
                'address': token_info.get('address', '')
            }
            
            return token
            
        except Exception as e:
            print(f"❌ Ошибка извлечения токена: {e}")
            return None
    
    def normalize_token_amount(self, raw_amount, decimals=18):
        """Нормализует количество токенов с учетом decimals"""
        try:
            amount_float = self.safe_float(raw_amount)
            
            # Если количество слишком большое, делим на 10^decimals
            if amount_float > 1e10:  # Больше 10 миллиардов
                divisor = 10 ** int(decimals)
                normalized = amount_float / divisor
                # Проверяем, что после нормализации разумное значение
                if normalized < 1e6:  # Меньше 1 миллиона
                    return normalized
            
            return amount_float
            
        except:
            return self.safe_float(raw_amount)
    
    def calculate_age_days(self, opened_time):
        """Вычисляет возраст позиции в днях"""
        try:
            if not opened_time:
                return 0
            
            opened_dt = datetime.fromtimestamp(opened_time)
            now_dt = datetime.now()
            age_days = (now_dt - opened_dt).days
            return max(0, age_days)
            
        except:
            return 0
    
    def safe_float(self, value):
        """Безопасное преобразование в float"""
        try:
            if value is None:
                return 0.0
            return float(value)
        except (ValueError, TypeError):
            return 0.0
    
    def get_chain_name(self, chain_id):
        """Получает название сети по ID"""
        chains = {
            1: 'ethereum',
            56: 'bsc', 
            137: 'polygon',
            43114: 'avalanche',
            42161: 'arbitrum',
            10: 'optimism',
            8453: 'base',
            146: 'zkSync',
            80094: 'Berachain',
            2020: 'Ronin',
            130: 'Soneium',
            999: 'Zora',
            101: 'Solana'
        }
        return chains.get(chain_id, f'chain_{chain_id}')

    # Для обратной совместимости
    def get_liquidity_positions(self, wallet_address):
        return self.get_open_positions(wallet_address)