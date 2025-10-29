import requests
import json
from config import CONFIG

def test_manual_endpoint():
    """Тестируем endpoint, найденный через Network tab браузера"""
    
    wallet_address = CONFIG['WALLET_ADDRESS']
    
    # Добавьте сюда endpoint, найденный в Network tab
    manual_endpoints = [
        # Пример формата:
        # ('/all/v1/lp/userPositions', {'walletAddress': wallet_address, 'chain': 'all', 'page': 1, 'limit': 100}),
    ]
    
    print("🔧 РУЧНОЕ ТЕСТИРОВАНИЕ ENDPOINTS")
    print("=" * 70)
    print("Добавьте endpoints, найденные в Network tab браузера")
    print("в переменную manual_endpoints в коде")
    print("=" * 70)
    
    if not manual_endpoints:
        print("""
📋 ИНСТРУКЦИЯ:

1. Откройте Krystal в браузере
2. Нажмите F12 → вкладка Network
3. Перейдите в раздел с позициями
4. Найдите в списке запросов те, что возвращают JSON с позициями
5. Скопируйте:
   - URL (после api.krystal.app)
   - Параметры запроса
   - Headers (если есть специальные)

6. Добавьте в manual_endpoints в формате:
   ('/your/endpoint/here', {'param1': 'value1', 'param2': 'value2'})

Пример:
manual_endpoints = [
    ('/all/v1/lp/positions', {'walletAddress': wallet_address, 'chain': 'all'}),
    ('/all/v2/portfolio/positions', {'address': wallet_address, 'type': 'lp'})
]
        """)
        return
    
    base_url = "https://api.krystal.app"
    
    for endpoint, params in manual_endpoints:
        print(f"\n📡 Тестируем: {endpoint}")
        print(f"   Параметры: {params}")
        
        try:
            url = f"{base_url}{endpoint}"
            response = requests.get(url, params=params, timeout=15)
            
            print(f"   Статус: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                
                # Сохраняем для анализа
                filename = f"manual_{endpoint.replace('/', '_')}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                print(f"   💾 Сохранено в: {filename}")
                
                # Анализируем данные
                analyze_manual_data(data, endpoint)
                
            else:
                print(f"   ❌ Ошибка: {response.status_code}")
                print(f"   Текст: {response.text[:500]}...")
                
        except Exception as e:
            print(f"   ❌ Исключение: {e}")

def analyze_manual_data(data, endpoint):
    """Анализирует данные из ручного endpoint"""
    print("   🔍 Анализ данных...")
    
    def count_positions(obj, path="", count=0):
        if isinstance(obj, list):
            # Проверяем, является ли список позициями
            if obj and isinstance(obj[0], dict):
                position_fields = ['poolName', 'positionId', 'liquidity', 'tokens', 'unclaimedFees']
                if any(field in obj[0] for field in position_fields):
                    print(f"     📊 Найдено позиций: {len(obj)}")
                    return len(obj)
            
            # Рекурсивно ищем в элементах списка
            for item in obj:
                count = count_positions(item, path, count)
                
        elif isinstance(obj, dict):
            # Ищем вложенные списки позиций
            for key, value in obj.items():
                if key in ['positions', 'openPositions', 'data', 'pools']:
                    count = count_positions(value, f"{path}.{key}", count)
                else:
                    count = count_positions(value, f"{path}.{key}", count)
        
        return count
    
    total_positions = count_positions(data)
    
    if total_positions > 0:
        print(f"     ✅ Обнаружено {total_positions} позиций!")
        
        # Выводим примеры позиций
        print("     📋 Примеры позиций:")
        display_sample_positions(data)
    else:
        print("     ❌ Позиции не обнаружены")

def display_sample_positions(data, max_display=3):
    """Показывает примеры позиций"""
    positions_found = []
    
    def extract_positions(obj):
        if isinstance(obj, list) and obj:
            if isinstance(obj[0], dict) and 'poolName' in obj[0]:
                return obj
        elif isinstance(obj, dict):
            for key, value in obj.items():
                if key in ['positions', 'openPositions', 'data']:
                    result = extract_positions(value)
                    if result:
                        return result
        return []
    
    positions = extract_positions(data)
    
    for i, pos in enumerate(positions[:max_display]):
        print(f"       {i+1}. {pos.get('poolName', 'Unknown')}")
        print(f"          💰 Ликвидность: ${pos.get('liquidity', 0):.2f}")
        print(f"          📈 PnL: ${pos.get('profitLoss', pos.get('pnl', 0)):.2f}")
        print(f"          🏷️  ID: {pos.get('positionId', 'N/A')}")
        print()

if __name__ == "__main__":
    test_manual_endpoint()