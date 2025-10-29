from krystal_api import KrystalAPI
import json

def main():
    print("🔍 Тестируем Krystal API...")
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 60)
    
    # Тест 1: Проверяем общий баланс
    print("1. Проверяем общий баланс...")
    balance_data = api.get_total_balance(wallet)
    
    # Тест 2: Получаем LP позиции
    print("\n2. Получаем LP позиции...")
    lp_positions = api.get_liquidity_positions(wallet)
    
    if lp_positions is not None:
        print(f"✅ Успешно! Найдено {len(lp_positions)} LP позиций")
        
        if lp_positions:
            print("\n📊 LP Позиции:")
            for i, position in enumerate(lp_positions[:5]):  # Показываем первые 5
                print(f"{i+1}. {position['chain']} - {position['protocol']}")
                print(f"   💰 ${position['total_value_usd']:.2f}")
                print(f"   🏊 {position['pool_name']}")
                
                if position['tokens']:
                    for token in position['tokens']:
                        print(f"   🪙 {token['amount']:.4f} {token['symbol']} (${token['value_usd']:.2f})")
                print()
        else:
            print("📭 LP позиций не найдено")
            
        # Тест 3: Альтернативный метод
        print("\n3. Пробуем альтернативный endpoint...")
        user_positions = api.get_user_positions(wallet)
        
    else:
        print("❌ Не удалось получить данные от Krystal API")

if __name__ == "__main__":
    main()