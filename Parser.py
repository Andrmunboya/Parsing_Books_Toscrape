import requests
from bs4 import BeautifulSoup
import pandas as pd
import time # Библиотека для управления временем

# Список, куда мы будем собирать ВСЕ книги со всех 50 страниц
all_books_data = []

print("--- 🚀 ЗАПУСК МНОГОСТРАНИЧНОГО ПАРСЕРА ---")

# Цикл от 1 до 50 (range в Python не включает последнее число, поэтому пишем до 51)
for page in range(1, 51):
    # Подставляем номер страницы в URL с помощью f-строки
    url = f"https://books.toscrape.com/catalogue/page-{page}.html"
    
    print(f"Парсим страницу {page}/50... Ссылка: {url}")
    
    # Делаем запрос к конкретной странице
    response = requests.get(url)
    
    # Проверяем, успешно ли скачалась страница (код 200 значит ОК)
    if response.status_code != 200:
        print(f"Ошибка загрузки страницы {page}! Статус код: {response.status_code}")
        continue
        
    soup = BeautifulSoup(response.content, 'html.parser')
    
    # Находим все карточки на этой странице
    book_cards = soup.find_all('article', class_='product_pod')
    
    # Собираем данные с каждой карточки
    for card in book_cards:
        title = card.h3.a['title']
        price = card.find('p', class_='price_color').text
        availability = card.find('p', class_='instock availability').text.strip()
        
        all_books_data.append({
            'Page': page, # Запоминаем, с какой страницы стащили книгу
            'Title': title,
            'Price': price,
            'Availability': availability
        })
    
    # ВАЖНО: Вежливость — наше всё. Делаем паузу в 1 секунду перед следующим запросом
    time.sleep(1)

# ========================================================
# ДЕЛАЕМ ИТОГОВЫЙ АНАЛИЗ И EDA ДЛЯ ЗАКАЗЧИКА
# ========================================================
df_all_books = pd.DataFrame(all_books_data)

# Чистим цену
df_all_books['Price_Float'] = df_all_books['Price'].str.replace('£', '').astype(float)

print("\n--- 🏆 СБОР ДАННЫХ ЗАВЕРШЕН! ---")
print(f"Всего успешно спарсено книг: {len(df_all_books)}")

# Посмотрим топ-5 самых дорогих книг на сайте (чистый EDA-анализ!)
print("\n🔥 ТОП-5 САМЫХ ДОРОГИХ КНИГ ИЗ 1000:")
print(df_all_books.sort_values(by='Price_Float', ascending=False).head().to_string(index=False))

# Сохраняем в файл для выгрузки заказчику
df_all_books.to_csv('all_books_1000.csv', index=False)
print("\nФайл 'all_books_1000.csv' готов к скачиванию!")
