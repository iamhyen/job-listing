# Tạo trang chia sẻ (Facebook/Zalo) cho từng tin: job/<id>/index.html + share.png
# Chạy: python3 tools/share.py [id ...]   (không có id = tất cả)
import re,json,html,os,sys
from playwright.sync_api import sync_playwright
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BASE='https://iamhyen.github.io/job-listing/'
src=open(REPO+'/index.html',encoding='utf-8').read()
m=re.search(r'(<script type="application/json" id="data">)(.*?)(</script>)',src,re.S)
d=json.loads(m.group(2)); HL=json.load(open(REPO+'/tools/share-highlights.json',encoding='utf-8'))
e=html.escape
def salary(j):
    if j.get('salaryText'): return j['salaryText']
    a,b=j.get('salaryMin'),j.get('salaryMax')
    if a and b: return f'{a}–{b} triệu'
    if a: return f'Từ {a} triệu'
    if b: return f'Up to {b} triệu'
    return 'Lương thỏa thuận'
with sync_playwright() as p:
    br=p.chromium.launch(); pg=br.new_page(viewport={'width':1200,'height':630})
    for j in d['jobs']:
        if len(sys.argv)>1 and j['id'] not in sys.argv[1:]: continue
        i=j['id']; out=f'{REPO}/job/{i}'; os.makedirs(out,exist_ok=True)
        hl=HL.get(i) or (j.get('ben') or j.get('req') or [])[:3]
        sal=salary(j); sal='Lương thỏa thuận' if sal=='Thỏa thuận' else sal
        area=j.get('address') or j['location']; op=j.get('status')!='done' and j.get('status')!='closed'
        qty=f" · Số lượng: {j['qty']}" if j.get('qty') else ''
        meta=f"{area} · {j['type']}{qty}"
        items=''.join(f'<li>{e(x)}</li>' for x in hl)
        pg.set_content(f'''<meta charset="utf-8"><style>*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1200px;height:630px;padding:42px 60px;background:linear-gradient(135deg,#0f2a4a,#163f6e);color:#fff;font-family:'Noto Sans','DejaVu Sans',sans-serif;display:flex;flex-direction:column;justify-content:space-between}}
.b{{display:flex;justify-content:space-between;font-size:26px;font-weight:700;color:#8fd0ff}}.tag{{background:#ff5a3c;color:#fff;padding:6px 20px;border-radius:30px}}
h1{{font-size:56px;line-height:1.18}}.s{{font-size:44px;font-weight:700;color:#ffd35a;margin-top:12px}}.m{{font-size:27px;color:#dbe7f5;margin-top:6px}}
ul{{list-style:none;font-size:28px;line-height:1.3}}li{{margin-top:9px;display:flex;gap:14px}}li:before{{content:"✔";color:#5fe3a1;font-weight:700}}
.c{{align-self:flex-start;background:#ffd35a;color:#0f2a4a;font-size:29px;font-weight:700;padding:13px 34px;border-radius:12px}}</style>
<div class="b"><span>JOB LISTING</span><span class="tag">{'ĐANG TUYỂN' if op else 'ĐÃ TUYỂN XONG'}</span></div>
<div><h1>{e(j['title'])}</h1><div class="s">{e(sal)}</div><div class="m">{e(meta)}</div></div><ul>{items}</ul><div class="c">ỨNG TUYỂN NGAY →</div>''')
        # thu nhỏ chữ nếu nội dung tràn khung
        pg.evaluate('''()=>{let z=1;while(document.body.scrollHeight>630&&z>.6){z-=.04;document.querySelector('h1').style.fontSize=56*z+'px';document.querySelector('ul').style.fontSize=Math.max(22,28*z)+'px'}}''')
        over=pg.evaluate('document.body.scrollHeight')
        if over>630: print('TRÀN',i,over)
        pg.screenshot(path=out+'/share.png')
        url=f'{BASE}job/{i}/'
        title=f"{'🔥 Tuyển' if op else 'Đã tuyển xong:'} {j['title']} – {sal}"
        if i.startswith('cn-'): title=f"🔥 Tuyển {j['title']} tại {j['location']}"
        desc=f"📍 {area} ✅ {' ✅ '.join(hl)}. 👉 Bấm để xem chi tiết và ứng tuyển ngay!"
        v=int(os.path.getsize(out+'/share.png'))
        open(out+'/index.html','w',encoding='utf-8').write(f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="JOB LISTING">
<meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{url}share.png?v={v}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"></head>
<body><p><a href="../../#job-{i}">{e(title)}</a></p><script>location.replace("../../"+location.search+"#job-{i}")</script></body></html>
''')
        j['share']=True
    br.close()
# đánh dấu tin đã có trang chia sẻ để web hiện nút sao chép link
new=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
open(REPO+'/index.html','w',encoding='utf-8').write(src[:m.start(2)]+new+src[m.end(2):])
