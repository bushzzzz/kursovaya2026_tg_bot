import requests
import urllib3
from bs4 import BeautifulSoup
from urllib.parse import urljoin


urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://math.csu.ru"

NEWS_URL = "https://math.csu.ru/?option=com_content&view=category&layout=blog&id=39&Itemid=74"
DEKANAT_URL = "https://math.csu.ru/?option=com_content&view=category&layout=blog&id=48&Itemid=74"
ABIT_URL = "https://math.csu.ru/?option=com_content&view=category&layout=blog&id=50&Itemid=74"


def parse_category(url):


    response = requests.get(url, verify=False, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    news_items = []


    titles = soup.find_all("a", class_="contentpagetitle")

    for title_tag in titles:
        title = title_tag.text.strip()
        link = urljoin(BASE_URL, title_tag.get("href"))


        title_table = title_tag.find_parent("table")


        date_table = title_table.find_next_sibling("table")

        date = "Без даты"
        if date_table:
            date_tag = date_table.find("td", class_="createdate")
            if date_tag:
                date = date_tag.text.strip()

        news_items.append({
            "title": title,
            "date": date,
            "link": link
        })

    return news_items


if __name__ == "__main__":
    print("=== НОВОСТИ ===")
    for item in parse_category(NEWS_URL):
        print(item["date"])
        print(item["title"])
        print(item["link"])
        print("-" * 50)

    print("\n=== ДЕКАНАТ ===")
    for item in parse_category(DEKANAT_URL):
        print(item["date"])
        print(item["title"])
        print(item["link"])
        print("-" * 50)

    print("\n=== ПОСТУПАЮЩИМ ===")
    for item in parse_category(ABIT_URL):
        print(item["date"])
        print(item["title"])
        print(item["link"])
        print("-" * 50)