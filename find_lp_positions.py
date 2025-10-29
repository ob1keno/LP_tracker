from krystal_api import KrystalAPI
import json

def main():
    print("🔍 Поиск позиций предоставления ликвидности...")
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 60)
    
    # Детальная отладка
    api.get_debug_info(wallet)
    
    print("\n" + "=" * 60)
    print("Поиск LP позиций...")
    
    # Ищем LP позиции
    lp_positions = api.get_liquidity_provision_positions(wallet)
    
    if lp_positions:
        print(f"\n🎯 Найдено LP позиций: {len(lp_positions)}")
        
        total_value = 0
        for i, position in enumerate(lp_positions):
            total_value += position['total_value_usd']
            print(f"\n{i+1}. {position['chain']} | {position['protocol']}")
            print(f"   🏊 Пул: {position['pool_name']}")
            print(f"   💰 Стоимость: ${position['total_value_usd']:.2f}")
            
            if position['tokens']:
                for token in position['tokens']:
                    print(f"   🪙 {token['amount']:.6f} {token['symbol']} (${token['value_usd']:.2f})")
        
        print(f"\n💵 Общая стоимость LP: ${total_value:.2f}")
    else:
        print("\n📭 Позиций предоставления ликвидности не найдено")
        print("Возможные причины:")
        print("1. Кошелек не предоставляет ликвидность в пулы")
        print("2. Используются протоколы, которые не поддерживаются API")
        print("3. Позиции слишком малы для отображения")

if __name__ == "__main__":
    main()