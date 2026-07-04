import os
import xlrd
import urllib.request
from mongoengine import connect, StringField, IntField, Document

MONGODB_URI = os.environ.get('MONGODB_URI', 'mongodb://localhost:27017/crime_stats')

pcounter = 1

url = 'https://docs.google.com/spreadsheets/d/1tHCxouhyM4edDvF60VG7nzs5QxID3ADwr3DGJh71qFg/export?format=xlsx&#gid=900781287'

filename = 'postcode_mappings.xlsx'


class Postcodes(Document):
    id = IntField(required=True, primary_key=True)
    lga = StringField(required=True)
    postcode = IntField(required=True)

    def __init__(self, id, lga, postcode, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.id = id
        self.lga = lga
        self.postcode = postcode


def save_info(lga, postcode):
    global pcounter
    p = Postcodes(pcounter, lga, postcode)
    connect(host=MONGODB_URI)
    p.save()
    pcounter += 1


def retriever():
    try:
        wb = xlrd.open_workbook(filename)
    except:
        urllib.request.urlretrieve(url, filename)
        wb = xlrd.open_workbook(filename)

    sh = wb.sheet_by_index(0)

    for rownum in range(1, 1781):
        row_values = sh.row_values(rownum)
        save_info(row_values[1], row_values[2])


def check_db_postcode(postc):
    found_lgas = []
    connect(host=MONGODB_URI)
    if Postcodes.objects:
        for p in Postcodes.objects(postcode=postc):
            found_lgas.append(p.lga)
        return found_lgas
    else:
        retriever()
        for p in Postcodes.objects(postcode=postc):
            found_lgas.append(p.lga)
        return found_lgas
