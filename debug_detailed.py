from krystal_api import KrystalAPI
import json
import os

def main():
    print("🔍 ДЕТАЛЬНАЯ ОТЛАДКА KRYSTAL API")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 70)
    
    # Очищаем старые debug файлы
    for file in os.listdir('.'):
        if file.startswith('debug_') and file.endswith('.json'):
            os.remove(file)
    
    # Запускаем детальную отладку
    api.get_detailed_debug_info(wallet)
    
    print("\n" + "=" * 70)
    print("🎯 ПОИСК LP ПОЗИЦИЙ")
    print("=" * 70)
    
    # Ищем LP позиции
    lp_positions = api.get_liquidity_provision_positions(wallet)
    
    if lp_positions:
        print(f"\n✅ НАЙДЕНО LP ПОЗИЦИЙ: {len(lp_positions)}")
        
        total_value = 0
        for i, position in enumerate(lp_positions):
            total_value += position['total_value_usd']
            print(f"\n{i+1}. 🌐 {position['chain']} | 🔄 {position['protocol']}")
            print(f"   🏊 Пул: {position['pool_name']}")
            print(f"   💰 Стоимость: ${position['total_value_usd']:.2f}")
            
            if position['tokens']:
                for token in position['tokens']:
                    print(f"   🪙 {token['amount']:.6f} {token['symbol']} (${token['value_usd']:.2f})")
            else:
                print("   🪙 Нет данных о токенах")
        
        print(f"\n💵 ОБЩАЯ СТОИМОСТЬ LP: ${total_value:.2f}")
        
    else:
        print("\n📭 LP ПОЗИЦИЙ НЕ НАЙДЕНО")
        print("\n📋 РЕКОМЕНДАЦИИ:")
        print("1. Проверьте debug_*.json файлы для анализа структуры данных")
        print("2. Кошелек может не иметь позиций предоставления ликвидности")
        print("3. Попробуйте другой кошелек для тестирования")
        
        # Предлагаем тестовый кошелек с LP позициями
        test_wallets = [
            "0x28C6c06298d514Db089934071355E5743bf21d60",  # Binance 14
            "0x5a52e96bacdabb82fd05763e25335261b270efcb",  # Binance 15
            "0xbe0eb53f46cd790cd13851d5eff43d12404d33e8",  # Binance 16
        ]
        
        print(f"\n💡 Тестовые кошельки с LP позициями:")
        for test_wallet in test_wallets:
            print(f"   {test_wallet}")

if __name__ == "__main__":
    main()