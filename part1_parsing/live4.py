import json
import statistics
from collections import Counter
from dataclasses import asdict, dataclass
from typing import List, Optional

import requests
from bs4 import BeautifulSoup


@dataclass
class Event:
    title: str
    datetime_str: str
    venue: str
    price: float
    age_rating: str


SAMPLE_HTML = """
<html>
  <body>
    <div class="event-card">
      <h3 class="title">Концерт симфонического оркестра</h3>
      <span class="date">25.12.2026 19:00</span>
      <span class="venue">Большой зал</span>
      <span class="price">45 BYN</span>
      <span class="age">6+</span>
    </div>
    <div class="event-card">
      <h3 class="title">Спектакль «Ревизор»</h3>
      <span class="date">26.12.2026 18:30</span>
      <span class="venue">Театр драмы</span>
      <span class="price">30 BYN</span>
      <span class="age">12+</span>
    </div>
    <div class="event-card">
      <h3 class="title">Джазовый вечер</h3>
      <span class="date">27.12.2026 20:00</span>
      <span class="venue">Большой зал</span>
      <span class="price">60 BYN</span>
      <span class="age">16+</span>
    </div>
  </body>
</html>
"""


def parse_price(raw_price: str) -> Optional[float]:
    cleaned = "".join(ch for ch in raw_price if ch.isdigit() or ch in ".,").replace(",", ".")
    try:
        return float(cleaned) if cleaned else None
    except ValueError:
        return None


def fetch_html(url: str) -> str:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        print(f"[WARN] Не удалось загрузить {url} ({exc}). Используется резервный HTML.")
        return SAMPLE_HTML


def parse_events(html: str) -> List[Event]:
    soup = BeautifulSoup(html, "html.parser")
    events: List[Event] = []

    for card in soup.select(".event-card"):
        title = card.select_one(".title").get_text(strip=True) if card.select_one(".title") else "Без названия"
        dt = card.select_one(".date").get_text(strip=True) if card.select_one(".date") else "Не указано"
        venue = card.select_one(".venue").get_text(strip=True) if card.select_one(".venue") else "Не указано"
        age = card.select_one(".age").get_text(strip=True) if card.select_one(".age") else "0+"
        raw_price = card.select_one(".price").get_text(strip=True) if card.select_one(".price") else "0"
        price = parse_price(raw_price)
        if price is not None:
            events.append(Event(title, dt, venue, price, age))

    return events


def analyze_and_save(events: List[Event], output_path: str = "part1_parsing/afisha_report.json") -> None:
    if not events:
        print("События не найдены.")
        return

    prices = [e.price for e in events]
    min_price = min(prices)
    max_price = max(prices)
    avg_price = statistics.mean(prices)

    cheapest = min(events, key=lambda e: e.price)
    most_expensive = max(events, key=lambda e: e.price)

    venue_counts = Counter(e.venue for e in events)
    busiest_venue, busiest_count = venue_counts.most_common(1)[0]

    report = {
        "stats": {
            "count": len(events),
            "min_price": min_price,
            "max_price": max_price,
            "avg_price": round(avg_price, 2),
            "busiest_venue": {"name": busiest_venue, "events_count": busiest_count},
            "cheapest_event": asdict(cheapest),
            "most_expensive_event": asdict(most_expensive),
        },
        "events": [asdict(e) for e in events],
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"Мин. цена: {min_price} | Макс. цена: {max_price} | Средняя: {avg_price:.2f}")
    print(f"Самая загруженная площадка: {busiest_venue} ({busiest_count} событий)")
    print(f"Самый дешёвый билет: {cheapest.title} ({cheapest.price})")
    print(f"Самый дорогой билет: {most_expensive.title} ({most_expensive.price})")
    print(f"Отчёт сохранён в {output_path}")


if __name__ == "__main__":
    target_url = "https://example.com/afisha/concerts"
    html = fetch_html(target_url)
    parsed = parse_events(html)
    analyze_and_save(parsed)