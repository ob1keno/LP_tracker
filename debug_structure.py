import json
from krystal_api import KrystalAPI

def analyze_raw_data():
    """Анализирует сырые данные от API"""
    print("🔍 АНАЛИЗ СТРУКТУРЫ ДАННЫХ API")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    # Получаем сырые данные
    print("📡 Получаем сырые данные от API...")
    
    try:
        endpoint = "/all/v2/lp/userPositions"
        url = f"https://api.krystal.app{endpoint}"
        
        params = {
            'addresses': wallet,
            'walletAddress': wallet,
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
        
        headers = {
            'Accept': 'application/json, text/plain, */*',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Origin': 'https://defi.krystal.app',
            'Referer': 'https://defi.krystal.app/'
        }
        
        import requests
        response = requests.get(url, params=params, headers=headers, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            # Сохраняем полные сырые данные
            with open('raw_api_response.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print("💾 Сырые данные сохранены в: raw_api_response.json")
            
            # Анализируем структуру
            analyze_data_structure(data)
            
        else:
            print(f"❌ Ошибка API: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

def analyze_data_structure(data):
    """Анализирует структуру данных"""
    print("\n📊 АНАЛИЗ СТРУКТУРЫ ДАННЫХ:")
    print("=" * 50)
    
    if isinstance(data, dict):
        print("📁 Данные - словарь")
        print(f"🔑 Ключи: {list(data.keys())}")
        
        # Анализируем каждый ключ
        for key, value in data.items():
            print(f"\n🔍 Ключ: {key}")
            print(f"   Тип: {type(value)}")
            
            if isinstance(value, list):
                print(f"   Количество элементов: {len(value)}")
                if value:
                    print(f"   Тип первого элемента: {type(value[0])}")
                    if isinstance(value[0], dict):
                        print(f"   Ключи первого элемента: {list(value[0].keys())}")
                        
            elif isinstance(value, dict):
                print(f"   Ключи в значении: {list(value.keys())}")
                
    elif isinstance(data, list):
        print("📋 Данные - список")
        print(f"📊 Количество элементов: {len(data)}")
        if data:
            print(f"🔍 Тип первого элемента: {type(data[0])}")
            if isinstance(data[0], dict):
                print(f"🔑 Ключи первого элемента: {list(data[0].keys())}")
    
    # Ищем позиции
    print("\n🎯 ПОИСК ПОЗИЦИЙ:")
    positions = find_positions(data)
    if positions:
        print(f"✅ Найдено позиций: {len(positions)}")
        print_sample_positions(positions)
    else:
        print("❌ Позиции не найдены")

def find_positions(obj, path="", found=None):
    """Рекурсивно ищет позиции в данных"""
    if found is None:
        found = []
    
    if isinstance(obj, list):
        # Проверяем, является ли список позициями
        if obj and isinstance(obj[0], dict):
            # Проверяем наличие полей позиции
            sample = obj[0]
            position_fields = ['id', 'positionId', 'pool', 'tokens', 'liquidity', 'valueUSD']
            if any(field in sample for field in position_fields):
                print(f"🎯 Найден список позиций в {path}: {len(obj)} элементов")
                found.extend(obj)
                return found
        
        # Рекурсивно ищем в элементах
        for i, item in enumerate(obj):
            find_positions(item, f"{path}[{i}]", found)
            
    elif isinstance(obj, dict):
        # Проверяем ключи связанные с позициями
        position_keys = ['positions', 'data', 'openPositions', 'lpPositions']
        for key in position_keys:
            if key in obj:
                print(f"🔑 Найден ключ позиций: {key}")
                find_positions(obj[key], f"{path}.{key}", found)
        
        # Рекурсивно ищем в значениях
        for key, value in obj.items():
            find_positions(value, f"{path}.{key}", found)
    
    return found

def print_sample_positions(positions, count=3):
    """Печатает примеры позиций"""
    print(f"\n📋 ПРИМЕРЫ ПОЗИЦИЙ (первые {count}):")
    print("=" * 50)
    
    for i, pos in enumerate(positions[:count]):
        print(f"\n{i+1}. 🆔 ID: {pos.get('id', 'N/A')}")
        print(f"   📍 Position ID: {pos.get('positionId', 'N/A')}")
        print(f"   🔗 Chain ID: {pos.get('chainID', 'N/A')}")
        print(f"   🏢 Protocol: {pos.get('project', 'N/A')}")
        print(f"   💰 Liquidity: {pos.get('liquidity', 'N/A')}")
        print(f"   💵 Value USD: {pos.get('valueUSD', 'N/A')}")
        print(f"   📈 Profit/Loss: {pos.get('profitLoss', 'N/A')}")
        
        # Токены
        tokens = pos.get('tokens', [])
        print(f"   🪙 Токены: {len(tokens)}")
        for j, token in enumerate(tokens[:2]):  # Показываем первые 2 токена
            token_info = token.get('token', {})
            print(f"      {j+1}. {token_info.get('symbol', 'Unknown')}: {token.get('balance', 'N/A')}")

if __name__ == "__main__":
    analyze_raw_data()