"""Static, offline reading room for the Nous literature review. No external dependencies."""
from html import escape
from pathlib import Path
import json
import re

HERE = Path(__file__).resolve().parent
link = re.compile(r'\[([^\]]+)\]\(([^)]+)\)')
highlight = re.compile(r'\*\*(.+?)\*\*')
pmids = re.compile(r'https://pubmed\.ncbi\.nlm\.nih\.gov/(\d+)/')


def inline(s):
    def anchor(m):
        url = m[2]
        if not (url.startswith("https://") or re.fullmatch(r'(?:\.\./(nous|results)/)?[\w-]+\.(md|py|json|csv)',url)):
            raise ValueError(url)
        return '<a rel="noopener noreferrer" target="_blank" href="'+url+'">'+m[1]+'</a>'
    return link.sub(anchor,highlight.sub(r'<strong>\1</strong>',escape(s)))


def build():
    meta=json.loads((HERE/'bibliography.json').read_text(encoding="utf-8"))
    report=(HERE/'REVIEW.md').read_text(encoding='utf-8')
    rows=meta['rows']
    assert len({r['pmid'] for r in rows})==len(rows)
    assert all(r["url"]=="https://pubmed.ncbi.nlm.nih.gov/"+r["pmid"]+"/" and r["pmid"].isdigit() for r in rows)
    for code,q in meta['queries'].items():
        assert sum(code in r["topics"] for r in rows)==q["count"]
    cited=set(pmids.findall(report))
    topics={k:q['topic'] for k,q in meta['queries'].items()}
    cited_n=sum(r["pmid"] in cited for r in rows)
    jn=sum(r["journal"]=="Lancet" for r in rows)
    parts=report.split("\n## ")
    intro=parts.pop(0).strip().split('\n\n')
    title=intro[0].removeprefix("# ")
    toc=[]
    body=[]
    for i,part in enumerate(parts,1):
        heading,paragraphs=part.strip().split('\n\n',1)
        title2=heading.split(' · ',1)[1]
        toc.append(f'<a href="#s{i}"><span>{i:02}</span>{escape(title2)}</a>')
        body.append(f'<section id="s{i}"><p class="num">РАЗДЕЛ &nbsp; {i:02} / {len(parts)}</p><h2>{escape(title2)}</h2>')
        for p in paragraphs.split("\n\n"):
            if p.startswith("- "):
                body.append('<ul>'+''.join('<li>'+inline(t.removeprefix("- "))+'</li>' for t in p.splitlines())+'</ul>')
            else:
                body.append('<p>'+inline(p)+'</p>')
        body.append('</section>')
    data=json.dumps(dict(rows=rows,topics=topics,cited=sorted(cited)),separators=(',',':'),ensure_ascii=False)
    data=data.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    template=(HERE/'reader.template.html').read_text(encoding='utf-8')
    values=dict(title=escape(title),meta=escape(intro[1]),question=inline(intro[2]),lead=inline(intro[3]),
                toc=''.join(toc),body=''.join(body),data=data,n=str(len(rows)),ln=str(jn),cn=str(cited_n))
    doc=re.sub(r'@@([a-z]+)@@',lambda m:values[m[1]],template)
    (HERE/'Start.html').write_text(doc,encoding='utf-8')
    print(len(parts),"sections,",len(rows),"records,",jn,"Lancet,",cited_n,"indexed review references.",
          "Direct PubMed links outside index:",sorted(cited-{r["pmid"] for r in rows}))


if __name__=="__main__":
    build()
