from krystal_api import KrystalAPI
import json

def main():
    print("🎯 ФИНАЛЬНЫЙ ТЕСТ ПАРСЕРА")
    print("=" * 70)
    
    api = KrystalAPI()
    wallet = "0x5ca2af41aedb62a7dd7e94581b729bfe4fdad75f"
    
    print(f"Кошелек: {wallet}")
    print("=" * 70)
    
    # Получаем позиции с исправленным парсером
    positions = api.get_open_positions(wallet)
    
    if positions:
        print(f"\n✅ УСПЕХ! Найдено валидных позиций: {len(positions)}")
        
        total_value = 0
        total_liquidity = 0
        
        print(f"\n📊 ДЕТАЛИ ПОЗИЦИЙ:")
        for i, position in enumerate(positions[:5]):  # Показываем первые 5
            total_value += position['total_value_usd']
            total_liquidity += position['liquidity']
            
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
                print(f"   🪙 Токены:")
                for token in position['tokens']:
                    if token['amount'] > 0:  # Показываем только ненулевые токены
                        print(f"      - {token['amount']:.6f} {token['symbol']} (${token['value_usd']:.2f})")
            else:
                print("   🪙 Нет данных о токенах")
        
        print(f"\n💵 СВОДКА:")
        print(f"   📊 Всего позиций: {len(positions)}")
        print(f"   💰 Общая ликвидность: ${total_liquidity:.2f}")
        print(f"   💵 Общая стоимость: ${total_value:.2f}")
        
        # Анализ распределения по сетям
        chains = {}
        for position in positions:
            chain = position['chain']
            chains[chain] = chains.get(chain, 0) + 1
        
        print(f"\n🌐 РАСПРЕДЕЛЕНИЕ ПО СЕТЯМ:")
        for chain, count in chains.items():
            print(f"   - {chain}: {count} позиций")
        
        # Сохраняем обработанные данные
        with open('final_processed_positions.json', 'w', encoding='utf-8') as f:
            json.dump(positions, f, indent=2, ensure_ascii=False)
        print(f"\n💾 Данные сохранены в: final_processed_positions.json")
        
        print(f"\n🚀 Бот готов к работе! Запустите: python final_bot.py")
        
    else:
        print("\n❌ Позиции не найдены")
        print("Проверьте raw_api_response.json для отладки")

if __name__ == "__main__":
    main()