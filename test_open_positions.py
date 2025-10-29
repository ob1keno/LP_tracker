from krystal_api import KrystalAPI
import json

def main():
    print("🎯 ТЕСТИРОВАНИЕ ОТКРЫТЫХ ПОЗИЦИЙ")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 70)
    
    # Получаем открытые позиции
    open_positions = api.get_open_positions(wallet)
    
    if open_positions:
        print(f"\n✅ УСПЕХ! Найдено открытых позиций: {len(open_positions)}")
        
        total_value = 0
        total_liquidity = 0
        
        print(f"\n📊 ОТКРЫТЫЕ ПОЗИЦИИ:")
        for i, position in enumerate(open_positions[:10]):  # Показываем первые 10
            total_value += position['total_value_usd']
            total_liquidity += position['liquidity']
            
            print(f"\n{i+1}. 🌐 {position['chain'].upper()} | 🔄 {position['protocol']}")
            print(f"   🏊 Пул: {position['pool_name']}")
            print(f"   💰 Ликвидность: ${position['liquidity']:.2f}")
            print(f"   📈 PnL: ${position['profit_loss']:.2f}")
            print(f"   🎁 Невыплаченные fees: ${position['unclaimed_fees']:.2f}")
            print(f"   💵 Общая стоимость: ${position['total_value_usd']:.2f}")
            print(f"   📅 Возраст: {position['age_days']} дней")
            print(f"   🏷️  ID: {position['position_id']}")
            
            if position['tokens']:
                for token in position['tokens']:
                    print(f"   🪙 {token['amount']:.4f} {token['symbol']} (${token['value_usd']:.2f})")
        
        print(f"\n💵 ИТОГО:")
        print(f"   📊 Всего позиций: {len(open_positions)}")
        print(f"   💰 Общая ликвидность: ${total_liquidity:.2f}")
        print(f"   💵 Общая стоимость: ${total_value:.2f}")
        
        # Сохраняем полные данные
        with open('open_positions_full.json', 'w', encoding='utf-8') as f:
            json.dump(open_positions, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Полные данные сохранены в: open_positions_full.json")
        
    else:
        print("\n❌ Открытых позиций не найдено")
        print("Возможные причины:")
        print("1. На кошельке действительно нет открытых LP позиций")
        print("2. Параметры запроса可能需要调整")
        print("3. API может требовать аутентификацию")

if __name__ == "__main__":
    main()