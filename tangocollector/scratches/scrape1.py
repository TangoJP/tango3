import requests
from bs4 import BeautifulSoup


url1 = 'https://www.cnbc.com/2018/12/21/trade-hawk-navarro-says-china-is-trying-to-steal-our-future--.html'
url2 = 'https://www.cnbc.com/2018/12/21/snap-hits-a-new-low-at-5-per-share.html'

for url in [url1, url2]:
    page = requests.get(url)
    html = page.content
    soup = BeautifulSoup(html, 'lxml')

    title = soup.find("h1", attrs={"class": "title", "itemprop": "name"})
    author = soup.find("a", attrs={"rel": "author"})

    body = soup.find("div", attrs={"class": "group", "itemprop": "articleBody"})
    story = body.find_all("p")

    print("========== {} ==========".format(title.text))
    print('- reported by: {}'.format(author.text))
    for p in story:
        if p.text.startswith("WATCH: "):
            continue
        elif p.text == 'Subscribe to CNBC on YouTube.':
            continue
        else:
            print(p.text)
    print('\n')