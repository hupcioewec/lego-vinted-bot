# lego-vinted-bot

Gotowy, modułowy projekt bota Discord, który monitoruje oferty LEGO na Vinted, rozpoznaje numery zestawów, pobiera ceny rynkowe z Bricklink i wysyła alerty do Discord gdy oferta jest tańsza.

Instrukcja skrócona:
1. Utwórz wirtualne środowisko: `python -m venv venv` i aktywuj.
2. Zainstaluj zależności: `pip install -r requirements.txt`
3. Skopiuj `.env.example` do `.env` i uzupełnij wartości.
4. Uruchom lokalnie: `python bot.py`

UWAGA: Scraping może łamać regulamin Vinted/Bricklink. Używaj rozsądnie.
