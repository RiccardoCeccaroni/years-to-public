import pandas as pd, re, numpy as np
B='work/'
def load():
    d=pd.read_excel(B+'base/ritter_IPO-age.xlsx',header=0).iloc[:,:12]
    d.columns=['date','name','ticker','cusip','adr','vc','dual','shares','inet','permno','founded','rollup']
    d['row']=d.index+2; d['y']=d.date//10000
    for c in ['adr','vc','rollup','permno']: d[c]=pd.to_numeric(d[c],errors='coerce')
    d.loc[(d.founded<1500)|(d.founded>d.y),'founded']=np.nan
    d['tk']=d.ticker.fillna('').astype(str).str.strip().str.upper()
    d['name']=d.name.str.strip()
    return d
RX=lambda s:re.compile(s,re.I)
ACQ=RX(r"\b(acq|acqu|acqui|acquis|acquisi|acquisit|acquisiti|acquisitio|acquisition|acquisitions|acqn|acqstn|merger|mergers|spac|blank check)\b|acquisi|blind pool")
FUND=RX(r"\bfu?nd\b|\bfunds\b|\bmuni|\bbdc\b|income tr|\bclosed[- ]end|\binvestment tr|term trust|\btarget term|\bequity tr|premium income|dividend (income|adv)|\btotal return|convertible sec|ventures? capital (fund|trust)|\bstrategic (income|yield)|income opportun|energy infrastructure (corp|co)|\bcapital southwest venture|\bincome securities|\bincome strat|royalty tr|\broyal\w* trust|\bstream\w* trust|\bbitcoin|\bethereum trust")
LP=RX(r"\bl\.?\s?p\.?$|\bltd\.? par|\bprtnrs?\b|\bpartners?,? l|limited par|\bprtshp|partnership|\bmlp\b|\bpipeline (part|ptnr)|\bresource pa?rtn|\bpartners$|\bptnrs?\b|\bptrs\b|\broyalty\b.*trust|\bL\.P\b|\bunits? ben")
REIT=RX(r"\breit\b|realty|real est\w* (inv\w*|income|tr\w*)|propert(y|ies) (tr|inc|inves)|\bmortgage\b.*(tr|inv|cap|corp|inc|secur|accep)|mortgage tr|\bmtg\b|residential (tr|prop)|apartment|\bhospitality (tr|prop|inv)|hotel (inv|tr|prop)|hotels? (reit|trust)|lodging tr|healthcare (tr|realty|prop)|health care (reit|prop|tr)|storage (tr|prop|usa|cent)|\bproperties\b|\btrust\b.*prop|office prop|shopping cent|\boutlet|net lease|communit\w+ (tr|inc)|land trust|farmland|\bhomes trust|\bmall\b|\bmills corp|\bretail (prop|opp)|\bmacerich|\btaubman|\bsimon prop|\bgables res|\bpost apart|\bcamden prop")
BANK=RX(r"banc|bank|\bbk\b|\bbks\b|savings|svgs|\bs&l\b|\bfsb\b|\bf\.s\.b|thrift|federal sav|\bfinancial (bancorp|inst)|\bfirst fed|fed\w* s\s?&\s?l|\bsvg\b|\bloan\b|savings? inst|\bhome fed|\bmhc\b|\bbancs")
