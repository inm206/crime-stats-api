import os
import xlrd
from collections import OrderedDict
import urllib.request
from mongoengine import connect, StringField, IntField, Document, ListField, DateTimeField
from datetime import datetime

MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/crime_stats')

counter = 1

###DEAL WITH LGA NOT FOUND I.E. retriever() returns 0

lgas = [
    "albury",
    "armidale regional",
    "ballina",
    "balranald",
    "bathurst regional",
    "bayside",
    "bega valley",
    "bellingen",
    "berrigan",
    "blacktown",
    "bland",
    "blayney",
    "blue mountains",
    "bogan",
    "bourke",
    "brewarrina",
    "broken hill",
    "burwood",
    "byron",
    "cabonne",
    "camden",
    "campbelltown",
    "canada bay",
    "canterbury-bankstown",
    "carrathool",
    "central coast",
    "central darling",
    "cessnock",
    "clarence valley",
    "cobar",
    "coffs harbour",
    "coolamon",
    "coonamble",
    "cootamundra-gundagai",
    "cowra",
    "cumberland",
    "dubbo regional",
    "dungog",
    "edward river",
    "eurobodalla",
    "fairfield",
    "federation",
    "forbes",
    "georges river",
    "gilgandra",
    "glen innes severn",
    "goulburn mulwaree",
    "greater hume shire",
    "griffith",
    "gunnedah",
    "gwydir",
    "hawkesbury",
    "hay",
    "hilltops",
    "hornsby",
    "hunter's hill",
    "incustody",
    "inner west",
    "inverell",
    "junee",
    "kempsey",
    "kiama",
    "ku-ring-gai",
    "kyogle",
    "lachlan",
    "lake macquarie",
    "lane cove",
    "leeton",
    "lismore",
    "lithgow",
    "liverpool plains",
    "liverpool",
    "lockhart",
    "lord howe island",
    "maitland",
    "mid-coast",
    "mid-western regional",
    "moree plains",
    "mosman",
    "murray river",
    "murrumbidgee",
    "muswellbrook",
    "nambucca",
    "narrabri",
    "narrandera",
    "narromine",
    "new south wales",
    "newcastle",
    "north sydney",
    "northern beaches",
    "oberon",
    "orange",
    "parkes",
    "parramatta",
    "penrith",
    "port macquarie-hastings",
    "port stephens",
    "queanbeyan-palerang regional",
    "randwick",
    "richmond valley",
    "ryde",
    "shellharbour",
    "shoalhaven",
    "singleton",
    "snowy monaro regional",
    "snowy valleys",
    "strathfield",
    "sutherland shire",
    "sydney",
    "tamworth regional",
    "temora",
    "tenterfield",
    "the hills shire",
    "tweed",
    "unincorporated far west",
    "upper hunter shire",
    "upper lachlan shire",
    "uralla",
    "wagga wagga",
    "walcha",
    "walgett",
    "warren",
    "warrumbungle shire",
    "waverley",
    "weddin",
    "wentworth",
    "willoughby",
    "wingecarribee",
    "wollondilly",
    "wollongong",
    "woollahra",
    "yass valley"
]


class Sheet(Document):
    id = IntField(required=True, primary_key=True)
    lga = StringField(required=True)
    updated = DateTimeField(required=True)
    data = ListField(required=True)

    def __init__(self, id, lga, updated, data, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.id = id
        self.lga = lga
        self.updated = updated
        self.data = data


def save_info(lga, updated, data):
    global counter
    s = Sheet(counter, lga, updated, data)
    connect(host=MONGODB_URI)
    s.save()
    counter += 1


def retriever(lga):
    lga_readable = lga.title()
    lga = lga.lower()

    if lga not in lgas:
        return 0
    lga = lga.replace(' ', '')
    lga = lga.replace("'", "")
    url = 'http://www.bocsar.nsw.gov.au/Documents/RCS-Annual/'
    if lga == 'newsouthwales':
        filename = lga + '.xlsx'
    else:
        filename = lga + 'lga.xlsx'
    url += filename

    try:
        wb = xlrd.open_workbook(filename)
    except:
        urllib.request.urlretrieve(url, filename)
        wb = xlrd.open_workbook(filename)
    sh = wb.sheet_by_index(0)

    crimes_list = []

    for rownum in range(0, 69):
        crimes = OrderedDict()
        row_values = sh.row_values(rownum)
        crimes['A'] = row_values[0]
        crimes['B'] = row_values[1]
        crimes['C'] = row_values[2]
        crimes['D'] = row_values[3]
        crimes['E'] = row_values[4]
        crimes['F'] = row_values[5]
        crimes['G'] = row_values[6]
        crimes['H'] = row_values[7]
        crimes['I'] = row_values[8]
        crimes['J'] = row_values[9]
        crimes['K'] = row_values[10]
        crimes['L'] = row_values[11]
        crimes['M'] = row_values[12]
        crimes['N'] = row_values[13]
        crimes['O'] = row_values[14]
        crimes_list.append(crimes)

    time = datetime.now()
    save_info(lga_readable, time, crimes_list)


def check_db(flga):
    connect(host=MONGODB_URI)

    if len(Sheet.objects(lga__iexact=flga)) == 1:
        for s in Sheet.objects(lga__iexact=flga):
            return s.id, s.lga, s.updated
    else:
        retriever(flga)
        for s in Sheet.objects(lga__iexact=flga):
            return s.id, s.lga, s.updated


def check_db_list(flga):
    connect(host=MONGODB_URI)
    results = []
    for i in flga:
        if len(Sheet.objects(lga__iexact=i)) == 1:
            for s in Sheet.objects(lga__iexact=i):
                results.append((s.id, s.lga, s.updated))

        else:
            retriever(i)
            for s in Sheet.objects(lga__iexact=i):
                results.append((s.id, s.lga, s.updated))
    print(results)
    return results