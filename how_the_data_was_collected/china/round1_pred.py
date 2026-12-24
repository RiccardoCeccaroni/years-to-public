import re
Y=r'(?<!\d)(1[89]\d\d|20[0-2]\d) ?年'
V=r'(?:成立|始建|始创|创建|创立|创办|组建|设立|建厂|建立|兴建|建成|注册成立|筹建)'
P=[re.compile(r'前身[^。；]{0,70}?'+V+r'(?:投产)?于? ?'+Y), re.compile(r'前身[^。；]{0,45}?'+Y+r'[^。；]{0,45}?'+V),
   re.compile(r'(?:始建|始创|创建|创办|创立|建厂|筹建|筹办|建成投产)于 ?'+Y), re.compile(Y+r'[^，。；]{0,12}?(?:始建|创办|建厂|创建|筹建)')]
BAD=re.compile(r'控股股东|实际控制人|主发起人|大股东|股东之一|子公司|发起人(?:之一)?[^，。]{0,12}前身|收购|母公司|实验室|商标|品牌|协会|投资者|交易所')
def predecessor(txt,lst):
    """earliest year at which the text says the predecessor/business was set up; (year,snippet) or None"""
    best=None
    for i,p in enumerate(P):
        for m in p.finditer(txt):
            y=int(m[1])
            if y>lst: continue
            pre=txt[max(0,m.start()-45):m.end()]
            pre=re.split(r'[。；]',pre)[-1] if i<2 else re.split(r'[。；]',pre)[-1]
            if BAD.search(pre) or BAD.search(m[0]): continue
            # subject of a group company other than the issuer
            if i<2 and re.search(r'(集团|投资|控股)[^，。]{0,14}(的|之)?前身',txt[max(0,m.start()-18):m.start()+2]) and not re.search(r'公司”?）?(的|之|，|,)?前身',txt[max(0,m.start()-12):m.start()+2]): continue
            if i<2 and re.search(r'股份制改组|始进行|始实施|改制|整体变更|发起设立|定向募集方式',m[0]): continue
            s=txt[max(0,m.start()-30):m.end()+15]
            if best is None or y<best[0]: best=(y,s)
    return best
