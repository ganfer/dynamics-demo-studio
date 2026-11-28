"""Offline synthetic logical CSV generator; standard library only."""
import argparse, csv, datetime as dt, hashlib, json, random, re, uuid
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from input_checks import csv_text, shape

FIELDS = {
 'accounts': 'account_id name industry employee_count',
 'contacts': 'contact_id account_id first_name last_name email job_title',
 'products': 'product_id name unit_price currency',
 'opportunities': 'opportunity_id account_id contact_id product_id name created_date close_date status amount currency',
 'events': 'event_id name event_date',
 'registrations': 'registration_id event_id contact_id registration_date status',
 'transactions': 'transaction_id contact_id product_id transaction_date quantity total currency',
 'crm_customers': 'source_id first_name last_name email account_id',
 'commerce_customers': 'source_id first_name last_name email account_id',
 'unification_truth': 'source_system source_id contact_id',
}
POOLS = {'de-DE': (['Anna','Lena','Mia','Julia','Lea','Marie','Jonas','Paul','Lukas','Felix','David','Tobias'], ['Weber','Keller','Fischer','Wagner','Schmid','Koch','Bauer','Schneider','Hoffmann','Wolf']), 'en-US': (['Alex','Taylor','Jordan','Morgan','Jamie','Casey','Avery','Sam','Riley','Cameron'], ['Smith','Brown','Wilson','Clark','Hall','Young','Allen','Scott','Green','King'])}

def money(value):
    return str(Decimal(str(value)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP))

def run(config, out):
    shape(config,'data-v2')
    batch = uuid.UUID(str(config['batch_id'])) if 'batch_id' in config else uuid.uuid4()
    config = dict(config, batch_id=str(batch))
    r = random.Random(config['seed']); asof = dt.date.fromisoformat(config['as_of']); history = config['history_days']
    model = config['business_model']; locale = config['locale']; currency = config['currency']; n = config['counts']; products = config['products']; roles = config['roles']; titles = config['event_titles']; rate = config['duplicate_rate']
    expected = {'accounts','contacts','opportunities','events','registrations','transactions'}
    if set(n) != expected or any(type(v) is not int or not 0 <= v <= 100000 for v in n.values()): raise ValueError('Invalid counts (0–100000 per table)')
    if type(history) is not int or not 1 <= history <= 3650 or model not in ('B2B','B2C','mixed') or locale not in POOLS or not re.fullmatch('[A-Z]{3}',currency) or not 0 <= rate <= 1: raise ValueError('Invalid configuration')
    if not products or any(not p['name'] or not Decimal(str(p['price'])).is_finite() or Decimal(str(p['price'])) <= 0 for p in products) or not roles or not titles: raise ValueError('Products, roles and event titles required')
    if model == 'B2C' and n['accounts'] != 0 or model in ('B2B','mixed') and n['accounts'] == 0: raise ValueError('Account count does not match business model')
    if not n['contacts'] and any(n[k] for k in ('opportunities','registrations','transactions')) or n['registrations'] > n['contacts'] * n['events']: raise ValueError('Insufficient parent rows or registration pairs')
    for p in products: csv_text(p['name'], 'product name')
    for value in roles: csv_text(value, 'role')
    for value in titles: csv_text(value, 'event title')
    csv_text(config.get('industry','Synthetic business'), 'industry')
    if any(Decimal(money(p['price'])) <= 0 for p in products): raise ValueError('Price rounds to zero')
    future = config.get('future_events',0)
    if type(future) is not int or not 0 <= future <= n['events']: raise ValueError('Invalid future event count')
    data = {k: [] for k in FIELDS}; start = asof-dt.timedelta(days=history)
    def day(): return start+dt.timedelta(days=r.randint(0,history))
    def add(table, *values): data[table].append(dict(zip(FIELDS[table].split(), values)))
    def ident(prefix,i): return f'{prefix}-{i+1:06d}'
    stems=config.get('account_name_stems',[])
    for stem in stems: csv_text(stem,'fictional account name')
    if len(set(s.casefold() for s in stems))!=len(stems): raise ValueError('Duplicate fictional account stems')
    for i in range(n['accounts']):
        stem=stems[i%len(stems)] if stems else ('Laborverbund' if locale=='de-DE' and 'labor' in config.get('industry','').lower() else 'Demo')
        suffix='GmbH' if locale=='de-DE' else 'LLC'
        name=(f'{stem} – Demo {batch.hex[:12]} {i+1:05d} {suffix}' if stems or stem!='Demo'
              else f'Demo {batch.hex[:12]} {i+1:05d} {suffix}')
        add('accounts',ident('A',i),name,config.get('industry','Synthetic business'),r.randint(10,5000))
    first,last = POOLS[locale]
    for i in range(n['contacts']):
        account = r.choice(data['accounts'])['account_id'] if model=='B2B' or model=='mixed' and i%2==0 else ''
        add('contacts',ident('C',i),account,r.choice(first),r.choice(last),f'demo-{batch.hex}-{i+1:06d}@example.invalid',r.choice(roles) if account else '')
    for i,p in enumerate(products): add('products',ident('P',i),p['name'],money(p['price']),currency)
    for i in range(n['opportunities']):
        c=r.choice(data['contacts']); p=r.choice(data['products']); created=day(); status=r.choices(['Open','Won','Lost'],[5,3,2])[0]; closed=asof+dt.timedelta(days=r.randint(1,90)) if status=='Open' else created+dt.timedelta(days=r.randint(0,(asof-created).days)); add('opportunities',ident('O',i),c['account_id'],c['contact_id'],p['product_id'],f"{p['name']} – Demo {i+1}",created,closed,status,money(Decimal(p['unit_price'])*r.randint(1,8)),currency)
    for i in range(n['events']): add('events',ident('E',i),f'{r.choice(titles)} – Demo {i+1}',asof+dt.timedelta(days=r.randint(1,90)) if i<future else day())
    # Sample unique event/contact pairs without allocating the full Cartesian product.
    for i,j in enumerate(r.sample(range(n['events']*n['contacts']),n['registrations'])):
        e=data['events'][j//n['contacts']]; c=data['contacts'][j%n['contacts']]; latest=min(asof,e['event_date']); earliest=max(start,latest-dt.timedelta(days=45)); reg=earliest+dt.timedelta(days=r.randint(0,(latest-earliest).days)); add('registrations',ident('R',i),e['event_id'],c['contact_id'],reg,'Registered' if e['event_date']>=asof else r.choice(['Registered','Attended','No-show']))
    for i in range(n['transactions']):
        c=r.choice(data['contacts']); p=r.choice(data['products']); q=r.randint(1,5); add('transactions',ident('T',i),c['contact_id'],p['product_id'],day(),q,money(Decimal(p['unit_price'])*q),currency)
    for i,c in enumerate(data['contacts']):
        for table,prefix in [('crm_customers','CRM'),('commerce_customers','WEB')]:
            sid=ident(prefix,i); add(table,sid,c['first_name'],c['last_name'],c['email'],c['account_id']); add('unification_truth',table,sid,c['contact_id'])
    for i,c in enumerate(r.sample(data['contacts'],round(n['contacts']*rate))):
        sid=ident('DUP',i); add('crm_customers',sid,c['first_name'],c['last_name']+' ',c['email'],c['account_id']); add('unification_truth','crm_customers',sid,c['contact_id'])
    out.mkdir(parents=True,exist_ok=False)
    hashes={}
    for table,rows in data.items():
        path=out/(table+'.csv')
        with path.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS[table].split()); w.writeheader(); w.writerows(rows)
        hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    (out/'config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
    (out/'manifest.json').write_text(json.dumps({'version':'0.2.0','batch_id':str(batch),'synthetic':True,'counts':{k:len(v) for k,v in data.items()},'sha256':hashes},indent=2),encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--config',type=Path,required=True); p.add_argument('--out',type=Path,required=True); a=p.parse_args(); run(json.loads(a.config.read_text(encoding='utf-8')),a.out)
