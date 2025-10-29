from krystal_api import KrystalAPI
import json

def main():
    print("🎯 ТЕСТ ИСПРАВЛЕННОГО ПАРСЕРА")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 70)
    
    # Получаем позиции с исправленным парсером
    positions = api.get_open_positions(wallet)
    
    if positions:
        print(f"\n✅ УСПЕХ! Найдено позиций: {len(positions)}")
        
        total_value = 0
        print(f"\n📊 ОБРАБОТАННЫЕ ПОЗИЦИИ:")
        for i, position in enumerate(positions[:10]):  # Показываем первые 10
            total_value += position['total_value_usd']
            
            print(f"\n{i+1}. 🌐 {position['chain'].upper()} | 🔄 {position['protocol']}")
            print(f"   🏊 Пул: {position['pool_name']}")
            print(f"   💰 Ликвидность: ${position['liquidity']:.2f}")
            print(f"   📈 PnL: ${position['profit_loss']:.2f}")
            print(f"   🎁 Невыплаченные fees: ${position['unclaimed_fees']:.2f}")
            print(f"   💵 Общая стоимость: ${position['total_value_usd']:.2f}")
            print(f"   📅 Возраст: {position['age_days']} дней")
            print(f"   📊 APR: {position['apr']:.2f}%")
            print(f"   🏷️  ID: {position['position_id']}")
            
            if position['tokens']:
                for token in position['tokens']:
                    print(f"   🪙 {token['amount']:.4f} {token['symbol']} (${token['value_usd']:.2f})")
            else:
                print("   🪙 Нет данных о токенах")
        
        print(f"\n💵 ИТОГО:")
        print(f"   📊 Всего позиций: {len(positions)}")
        print(f"   💵 Общая стоимость: ${total_value:.2f}")
        
        # Сохраняем обработанные данные
        with open('processed_positions.json', 'w', encoding='utf-8') as f:
            json.dump(positions, f, indent=2, ensure_asci=False)
        print(f"\n💾 Обработанные данные сохранены в: processed_positions.json")
        
    else:
        print("\n❌ Позиции не найдены после парсинга")
        print("Проверьте raw_api_response.json для отладки")

if __name__ == "__main__":
    main()