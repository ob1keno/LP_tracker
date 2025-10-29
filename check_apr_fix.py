from krystal_api import KrystalAPI
import json

def main():
    print("🔧 ПРОВЕРКА ИСПРАВЛЕНИЯ APR")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 70)
    
    # Получаем позиции с исправленным APR
    positions = api.get_open_positions(wallet)
    
    if positions:
        print(f"✅ Найдено позиций: {len(positions)}")
        
        # Показываем первые 5 позиций с правильным APR
        print(f"\n📊 ПРОВЕРКА APR (первые 5 позиций):")
        for i, position in enumerate(positions[:5]):
            print(f"\n{i+1}. {position['pool_name']}")
            print(f"   📊 APR: {position['apr']:.2f}%")
            print(f"   💵 Стоимость: ${position['total_value_usd']:.2f}")
            print(f"   📈 PnL: ${position['profit_loss']:.2f}")
            
            # Показываем токены если есть
            if position['tokens']:
                for token in position['tokens']:
                    if token['amount'] > 0:
                        print(f"   🪙 {token['amount']:.6f} {token['symbol']}")
        
        # Сохраняем для сравнения с сайтом
        with open('fixed_apr_positions.json', 'w', encoding='utf-8') as f:
            json.dump(positions, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Данные сохранены в: fixed_apr_positions.json")
        
        print(f"\n🎯 Сравните APR с сайтом Krystal - теперь должно совпадать!")
        
    else:
        print("❌ Позиции не найдены")

if __name__ == "__main__":
    main()