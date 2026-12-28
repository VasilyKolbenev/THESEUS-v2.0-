"""Rebuild the offline map from cached public data. No packages or network."""
import base64
import csv
import json
from pathlib import Path
import struct
import zlib
from math import sin,cos,tan,radians,degrees,atan,atan2,pi,hypot,asinh

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'runtime'/'atlas-data'
MAP=ROOT/'web'/'atlas-land.json'
TOWNS=ROOT/'web'/'atlas-towns.json'
N=sin(radians(60))
R=6371.0088
K=R*cos(radians(60))/N*tan(pi/4+radians(60)/2)**N
def project(lon,lat):
    angle=N*radians(lon-100)
    rho=K/tan(pi/4+radians(lat)/2)**N
    return (round(rho*sin(angle),1),round(rho*cos(angle),1))
def unproject(x,y):
    return degrees(atan2(x,y)/N)+100,degrees(2*atan((K/hypot(x,y))**(1/N))-pi/2)

def dem(path):
    # Tilezen Terrarium PNG. Read only the elevation channels.
    raw=path.read_bytes()
    if raw[:8]!=b'\x89PNG\r\n\x1a\n' or raw[16:26]!=struct.pack(">IIBB",256,256,8,2):
        raise ValueError(path)
    body=bytearray()
    at=8
    while at<len(raw):
        length,tag=struct.unpack_from(">I4s",raw,at)
        piece=raw[at+8:at+8+length]
        if zlib.crc32(tag+piece)!=struct.unpack_from(">I",raw,at+8+length)[0]:
            raise ValueError("tile checksum")
        if tag==b'IDAT':
            body+=piece
        at+=length+12
    data=zlib.decompress(body)
    assert len(data)==256*769
    prev=bytearray(768)
    out=[]
    for y in range(256):
        pos=y*769
        f=data[pos]
        line=bytearray(data[pos+1:pos+769])
        for i in range(768):
            a=line[i-3] if i>=3 else 0
            b=prev[i]
            c=prev[i-3] if i>=3 else 0
            if f==4:
                pa,pb,pc=abs(b-c),abs(a-c),abs(a+b-2*c)
                add=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else:
                add=(0,a,b,(a+b)//2)[f]
            line[i]=(line[i]+add)&255
        out.append([line[i]*256+line[i+1]-32768 for i in range(0,768,3)])
        prev=line
    return out


def elevation(tiles,lon,lat):
    x=int((lon+180)/360*2048)%2048
    y=max(0,int((1-asinh(tan(radians(lat)))/pi)*1024))
    key=(x//256,y//256)
    if key not in tiles:
        return -32768
    return tiles[key][y%256][x%256]


def lines(key):
    for item in json.loads((CACHE/(key+'.json')).read_bytes())['features']:
        prop=item['properties']
        if key in ('countries','regions') and prop.get('ADM0_A3')!='RUS':
            continue
        shape=item["geometry"]
        t=shape["type"]
        parts=shape["coordinates"]
        if t=="MultiPolygon":
            parts=[p for poly in parts for p in poly]
        if t=="LineString":
            parts=[parts]
        for part in parts:
            # Eastern Eurasia, including the other side of the date line.
            for shift in (0,360):
                if not any(-10<=lon+shift<=222 and lat>=22 for lon,lat,*_ in part):
                    continue
                points=[]
                for lon,lat,*_ in part:
                    x,y=project(min(224,max(-14,lon+shift)),max(19,lat))
                    if not points or abs(x-points[-2])+abs(y-points[-1])>=2:
                        points.extend((x,y))
                if len(points)>=4:
                    yield points


def towns(tiles):
    result=[]
    with (CACHE/'towns.csv').open(encoding="utf-8-sig") as file:
        for t in csv.DictReader(file):
            if not t['region_iso_code'].startswith('RU-'):
                continue
            lon,lat=float(t['lon']),float(t['lat'])
            x,y=project(lon,lat)
            pop=round(float(t["population"])*1000)
            h=elevation(tiles,lon,lat)
            assert h!=-32768
            result.append(dict(name=t['city'],region=t["region_name"],pop=pop,
                               lon=round(lon,5),lat=round(lat,5),x=x,y=y,h=h))
    result.sort(key=lambda t:(-t['pop'],t["name"],t["region"]))
    for i,c in enumerate(result):
        c["id"]=i
    return result


def build():
    tiles={(x,y):dem(CACHE/f"h-{x}-{y}.png") for x in (0,4,5,6,7) for y in range(4)}
    places=towns(tiles)
    data={name:list(lines(name)) for name in ('land','countries','rivers','lakes','regions')}
    raster=bytearray()
    for y in range(400,6410,10):
        for x in range(-5400,4610,10):
            lon,lat=unproject(x,y)
            h=elevation(tiles,lon,lat) if -8<=lon<=224 and lat>=15 else -32768
            raster.extend(struct.pack('<h',h))
    data.update(grid=dict(left=-5400,top=400,step=10,nx=1001,ny=601,
                          height=base64.b64encode(raster).decode("ascii")))
    for path,content in ((MAP,data),(TOWNS,places)):
        path.write_text(json.dumps(content,ensure_ascii=False,separators=(',',':'),allow_nan=False),
                        encoding='utf-8')
    print(len(places),[(k,len(v)) for k,v in data.items()],MAP.stat().st_size)


if __name__=="__main__":
    build()
