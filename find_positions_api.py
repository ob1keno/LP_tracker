import requests
import json
from config import CONFIG

class KrystalPositionFinder:
    def __init__(self):
        self.base_url = "https://api.krystal.app"
        self.wallet_address = CONFIG['WALLET_ADDRESS']
    
    def find_positions_endpoints(self):
        """Ищем endpoints, которые возвращают открытые позиции"""
        print("🔍 ПОИСК API ДЛЯ ОТКРЫТЫХ ПОЗИЦИЙ")
        print("=" * 70)
        
        endpoints_to_test = [
            # Основные endpoints для позиций
            ('/all/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address}),
            ('/all/v2/balance/lpdetail', 'GET', {'walletAddress': self.wallet_address}),
            ('/all/v1/balance/positionHistory', 'GET', {'walletAddress': self.wallet_address}),
            ('/all/v1/balance/positionStatistic', 'GET', {'walletAddress': self.wallet_address}),
            ('/all/v1/balance/positionEarningStatistic', 'GET', {'walletAddress': self.wallet_address}),
            
            # Эндпоинты с пагинацией
            ('/all/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address, 'page': 1, 'limit': 100}),
            
            # Эндпоинты для конкретных цепей
            ('/ethereum/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address}),
            ('/bsc/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address}),
            ('/polygon/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address}),
            ('/arbitrum/v1/lp/userPositions', 'GET', {'walletAddress': self.wallet_address}),
        ]
        
        successful_endpoints = []
        
        for endpoint, method, params in endpoints_to_test:
            print(f"\n📡 Тестируем: {endpoint}")
            print(f"   Параметры: {params}")
            
            try:
                url = f"{self.base_url}{endpoint}"
                
                if method == 'GET':
                    response = requests.get(url, params=params, timeout=15)
                else:
                    response = requests.post(url, json=params, timeout=15)
                
                print(f"   Статус: {response.status_code}")
                
                if response.status_code == 200:
                    data = response.json()
                    self.analyze_positions_data(data, endpoint)
                    
                    # Проверяем, есть ли данные о позициях
                    if self.has_positions_data(data):
                        successful_endpoints.append((endpoint, params, data))
                        print("   ✅ НАЙДЕНЫ ДАННЫЕ О ПОЗИЦИЯХ!")
                    
                    # Сохраняем для анализа
                    filename = f"positions_{endpoint.replace('/', '_')}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                    print(f"   💾 Сохранено в: {filename}")
                    
                else:
                    print(f"   ❌ Ошибка: {response.status_code}")
                    if response.text:
                        print(f"   Текст: {response.text[:200]}...")
                        
            except Exception as e:
                print(f"   ❌ Исключение: {e}")
        
        return successful_endpoints
    
    def analyze_positions_data(self, data, endpoint):
        """Анализирует данные на наличие информации о позициях"""
        print("   🔍 Анализ структуры данных...")
        
        def search_for_positions(obj, path="", depth=0):
            if depth > 4:  # Ограничиваем глубину рекурсии
                return False
            
            found_positions = False
            
            if isinstance(obj, dict):
                # Ищем ключи, связанные с позициями
                position_keys = ['positions', 'openPositions', 'userPositions', 'data', 'pools', 'lpPositions']
                for key in position_keys:
                    if key in obj and obj[key]:
                        print(f"     🎯 Найден ключ '{key}' с данными")
                        found_positions = True
                
                # Рекурсивно ищем в значениях
                for key, value in obj.items():
                    if search_for_positions(value, f"{path}.{key}", depth + 1):
                        found_positions = True
            
            elif isinstance(obj, list) and len(obj) > 0:
                # Проверяем первый элемент списка
                if len(obj) > 0 and isinstance(obj[0], dict):
                    # Проверяем, есть ли в элементах поля позиций
                    sample_item = obj[0]
                    position_fields = ['poolName', 'poolAddress', 'liquidity', 'tokens', 'positionId']
                    if any(field in sample_item for field in position_fields):
                        print(f"     🎯 Найден список с {len(obj)} позициями")
                        found_positions = True
            
            return found_positions
        
        if search_for_positions(data):
            print("     ✅ Обнаружены данные о позициях!")
        else:
            print("     ❌ Данные о позициях не обнаружены")
    
    def has_positions_data(self, data):
        """Проверяет, есть ли в данных информация о позициях"""
        if isinstance(data, dict):
            # Проверяем различные возможные структуры
            if 'positions' in data and data['positions']:
                return True
            if 'openPositions' in data and data['openPositions']:
                return True
            if 'data' in data and isinstance(data['data'], list) and len(data['data']) > 0:
                # Проверяем, что в data есть позиции
                for item in data['data']:
                    if isinstance(item, dict) and any(key in item for key in ['poolName', 'positionId', 'liquidity']):
                        return True
        elif isinstance(data, list) and len(data) > 0:
            # Если данные - это сразу список позиций
            first_item = data[0]
            if isinstance(first_item, dict) and any(key in first_item for key in ['poolName', 'positionId', 'liquidity']):
                return True
        
        return False
    
    def test_browser_network_method(self):
        """Метод для ручного поиска через Network tab браузера"""
        print("\n" + "=" * 70)
        print("🔧 РУЧНОЙ ПОИСК API ENDPOINTS")
        print("=" * 70)
        print("""
Инструкция для поиска правильного endpoint:

1. Откройте Krystal в браузере
2. Откройте Developer Tools (F12)
3. Перейдите на вкладку Network
4. Перезагрузите страницу с позициями
5. Найдите XHR запросы, которые возвращают данные о позициях
6. Скопируйте URL и параметры запроса

Примеры того, что искать в Network tab:
- Запросы к api.krystal.app
- Запросы с параметром walletAddress
- Запросы, возвращающие JSON с данными о позициях

Если найдете работающий endpoint, добавьте его в конфигурацию.
        """)

def main():
    finder = KrystalPositionFinder()
    
    print("🎯 ПОИСК API ENDPOINTS ДЛЯ ОТКРЫТЫХ ПОЗИЦИЙ")
    print(f"Кошелек: {finder.wallet_address}")
    print("=" * 70)
    
    # Автоматический поиск
    successful_endpoints = finder.find_positions_endpoints()
    
    if successful_endpoints:
        print(f"\n✅ НАЙДЕНО РАБОЧИХ ENDPOINTS: {len(successful_endpoints)}")
        for endpoint, params, data in successful_endpoints:
            print(f"   📍 {endpoint}")
            print(f"   ⚙️  Параметры: {params}")
    else:
        print(f"\n❌ РАБОЧИХ ENDPOINTS НЕ НАЙДЕНО")
        print("\n💡 РЕКОМЕНДАЦИИ:")
        print("1. Проверьте Network tab в браузере для ручного поиска")
        print("2. Возможно нужна аутентификация")
        print("3. Попробуйте другие параметры запроса")
    
    # Показываем инструкцию для ручного поиска
    finder.test_browser_network_method()

if __name__ == "__main__":
    main()