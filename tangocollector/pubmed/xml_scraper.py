from bs4 import BeautifulSoup
import pandas as pd
import os


def scrape_abstract(xml):
    with open(xml, 'r', encoding="utf-8") as page:
        contents = page.read()
        soup =BeautifulSoup(contents, "xml")
    
    articles = soup.find_all('PubmedArticle')

    data = []
    for article in articles:
        info = {}
        if article.find('ArticleTitle'):
            info['title'] = article.find('ArticleTitle').text
        else:
            info['title'] = ""

        if article.find('Journal').find('Title'):
            info['source'] = article.find('Journal').find('Title').text
        else:
            info['source'] = ""

        if article.find('AbstractText'):
            info['abstract'] = article.find('AbstractText').text
        else:
            info['abstract'] = ""

        info['PI'] = ""

        data.append(info)
    
    df = pd.DataFrame(data)

    return df



if __name__ == "__main__":
    DIR = 'levelup/data/raw_data/test/pubmed_abstracts1/'
    XMLs = [
        'pubmed_result_marians_kj.xml',
        'pubmed_result_lacava_j.xml',
        'pubmed_result_rout_mp.xml'
    ]

    dfs = []
    for xml in XMLs:
        path = DIR + 'xmls/' + xml
        df = scrape_abstract(path)
        df['PI'] = xml.split('_')[-2]
        dfs.append(df)
    
    dfs = pd.concat(dfs, axis=0)
    dfs.to_csv(DIR + 'abstracts1.csv', index=False)

    # for row in dfs.iterrows():
    #     print(row)