from krystal_api import KrystalAPI

def main():
    print("🔍 Тестируем API Krystal...")
    
    api = KrystalAPI()
    
    # Тестовый кошелек
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Тестируем кошелек: {wallet}")
    print("=" * 50)
    
    result = api.test_api_connection()
    
    if result:
        print("✅ API работает!")
        print(f"Тип данных: {type(result)}")
        
        if isinstance(result, list):
            print(f"Количество позиций: {len(result)}")
            if len(result) > 0:
                print("Первая позиция:")
                print(json.dumps(result[0], indent=2))
        elif isinstance(result, dict):
            print("Структура данных:")
            print(json.dumps(result, indent=2))
        else:
            print(f"Неизвестный формат: {result}")
    else:
        print("❌ API не вернул данные")

if __name__ == "__main__":
    import json
    main()