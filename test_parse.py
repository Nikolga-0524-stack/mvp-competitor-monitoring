from parsingservice import ParsingService
import json
import os

if __name__ == "__main__":
    service = ParsingService()
    results = service.parse_all()
    
    os.makedirs("data", exist_ok=True)
    with open("data/parsing_history.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n📁 Результаты сохранены в:")
    print(f"   • data/parsing_history.json")
    print(f"   • Скриншоты в папке data/")
    
    print("\n📊 КРАТКИЙ ОТЧЁТ:")
    for res in results:
        print(f"\n{res['name']}")
        print(f"  Заголовок: {res['title'][:60]}...")
        print(f"  Скриншот: {os.path.basename(res['screenshot'])}")