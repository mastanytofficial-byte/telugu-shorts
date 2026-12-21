"""Re-check source passages from fixed publication endpoints. No model-generated URLs."""
import html
import json
import re
import time
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

PUB = ('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'
       'query=EXT_ID%3A20923048%20AND%20SRC%3AMED&format=json&resultType=core')
PUB_XML = ('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=20923048&retmode=xml')
NASA = 'https://science.nasa.gov/venus/venus-facts/'
SIZES = 'https://science.nasa.gov/solar-system/planet-sizes-and-locations-in-our-solar-system/'


def get(url):
    if url not in (PUB, PUB_XML, NASA, SIZES):
        raise ValueError('Unexpected source')
    for n in range(3):
        try:
            with urlopen(Request(url, headers={'User-Agent': 'FactverseEditorial/1.0'}), timeout=15) as r:
                return r.read(3_000_000).decode('utf8')
        except (URLError, TimeoutError) as exc:
            if n == 2 or (isinstance(exc, HTTPError) and exc.code in (400, 401, 403, 404)):
                raise
            time.sleep(2 ** n)


def check(story, fetch=get):
    if story.slug == 'price':
        try:
            record = json.loads(fetch(PUB))['resultList']['result'][0]
        except (URLError,TimeoutError,json.JSONDecodeError,IndexError,KeyError):
            # Same paper and abstract via PubMed if the Europe PMC service is offline.
            from xml.etree import ElementTree
            try:
                root=ElementTree.fromstring(fetch(PUB_XML))
            except ElementTree.ParseError as exc:
                raise ValueError('Unreadable PubMed record') from exc
            articles=root.findall('./PubmedArticle/MedlineCitation')
            if len(articles)!=1:
                raise ValueError('Expected a single PubMed article')
            abstract=articles[0].find('./Article/Abstract')
            record={'pmid':articles[0].findtext('PMID'),
                    'abstractText':' '.join(abstract.itertext()) if abstract is not None else ''}
        summary = ' '.join(record['abstractText'].lower().split())
        if (str(record.get('pmid')) != '20923048' or 'price reference' not in summary
                or 'both factors anchored evaluations' not in summary):
            raise ValueError('Price study needs review')
    elif story.slug == 'venus':
        page = html.unescape(re.sub('<[^>]+>', ' ', fetch(NASA)))
        page = ' '.join(page.split())
        if not re.search(r'243 Earth days.{0,160}trip around the Sun.{0,80}225 Earth days', page):
            raise ValueError('Orbit or spin evidence changed')
    else:
        raise ValueError('No evidence rule')
    return 'live-match'


def report(story, fetch=get):
    try:
        status = check(story, fetch)
    except (URLError, TimeoutError, UnicodeError, json.JSONDecodeError, KeyError, IndexError) as error:
        # Approved scripts can be auditioned when the archive is down. Never count this as live.
        status = 'reviewed-copy-only (' + type(error).__name__ + ')'
    return {'source': story.source, 'finding': story.finding, 'status': status,
            'fingerprint': story.fingerprint(), 'publish': False}
