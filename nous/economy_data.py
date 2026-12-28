"""Join the published Rosstat tables by region, with separate autonomous okrugs."""
from pathlib import Path
import csv, hashlib, io, json, subprocess
from .atlas_data import CACHE,TOWNS

FILE=TOWNS.with_name('region-economy.json')
ORIGIN='https://raw.githubusercontent.com/tochno-st/regions_collection/d97cf794412275466afe3f6e9b5ce190a662e985/data/processed/data_regions_collection_102_v1.0.rar'
SHA='99b98181caaf86b0ff0efe61eb14aa3135190d932de61c692764a867a16b6131'
FIELDS={'08010000':'grp','08020000':'perCap','13010000':'farm','12020400':'factory','12100000':'energy'}
ALIASES={'Москва':'г. Москва','Санкт-Петербург':'г. Санкт-Петербург',
         'Кемеровская область - Кузбасс':'Кемеровская область',
         'Архангельская область':'Архангельская область без автономного округа',
         'Тюменская область':'Тюменская область без автономных округов'}

def build():
    raw=CACHE/'regions-v1.rar'
    if hashlib.sha256(raw.read_bytes()).hexdigest()!=SHA:
        raise ValueError('regions-v1.rar integrity')
    with (CACHE/'towns.csv').open(encoding='utf-8-sig') as file:
        towns={(t['city'],round(float(t['lat']),5),round(float(t['lon']),5)):t['region_name_ao'] or t['region_name']
               for t in csv.DictReader(file) if t['region_iso_code'].startswith('RU-')}
    names=[towns[t['name'],t['lat'],t['lon']] for t in json.loads(TOWNS.read_text(encoding='utf-8'))]
    link={ALIASES.get(r,r):r for r in sorted(set(names))}
    data={name:{} for name in link.values()}
    for n in (8,12,13):
        b=subprocess.check_output(['tar.exe','-xOf',str(raw),f'section_{n:02}.csv'])
        for r in csv.reader(io.StringIO(b.decode('utf-8-sig').replace('\r','')),delimiter=';'):
            if len(r)<10 or r[8]!='2020' or r[3] not in FIELDS or r[4] not in link: continue
            row=data[link[r[4]]]
            assert FIELDS[r[3]] not in row
            row[FIELDS[r[3]]]=float(r[9]) if r[9] and float(r[9])>=0 else None
    for name,row in data.items():
        row['yield']=[]
        for f in FIELDS.values():
            if row.get(f) is None: print('Unavailable',name,f);row[f]=None
        if not (row['grp'] and row['perCap']): raise ValueError(name)
    for f in ('farm','factory','energy'):
        # Per-capita intensities. Population implied by GRP/GRP per inhabitant.
        score=lambda r:r[f]*r['perCap']/r['grp']
        values=sorted(score(r) for r in data.values() if r[f] is not None)
        for row in data.values():
            rank=values.index(score(row))/(len(values)-1) if row[f]!=None else .5
            row['yield'].append(8+round(17*rank))
    assert len(names)==1100 and len(data)==83
    FILE.write_text(json.dumps(dict(year=2020,source=ORIGIN,sha256=SHA,codes=FIELDS,
                        towns=names,regions=data),ensure_ascii=False),encoding='utf-8')
    for i in [0,54,3,14]: print(names[i],data[names[i]])
if __name__=='__main__':build()
