"""Validate generated logical tables and relationships; no network."""
import argparse,csv,datetime as dt,hashlib,json
from pathlib import Path
from decimal import Decimal
from generate import FIELDS

def validate(path):
    m=json.loads((path/'manifest.json').read_text()); config=json.loads((path/'config.json').read_text()); data={}
    def require(condition,message):
        if not condition: raise ValueError(message)
    require(m['synthetic'] is True,'Missing synthetic flag')
    for table,fields in FIELDS.items():
        file=path/(table+'.csv'); require(hashlib.sha256(file.read_bytes()).hexdigest()==m['sha256'][file.name],f'Hash mismatch: {table}')
        with file.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f); require(reader.fieldnames==fields.split(),f'Header mismatch: {table}'); rows=list(reader)
        require(len(rows)==m['counts'][table],f'Count mismatch: {table}'); data[table]=rows
        if table!='unification_truth':
            ids=[x[fields.split()[0]] for x in rows]; require(all(ids) and len(ids)==len(set(ids)),f'Invalid IDs: {table}')
    for table,count in config['counts'].items(): require(len(data[table])==count,f'Configured count mismatch: {table}')
    ids={table:{row[FIELDS[table].split()[0]]:row for row in data[table]} for table in FIELDS if table!='unification_truth'}
    for table in ('contacts','crm_customers','commerce_customers'):
        for row in data[table]:
            require(row['email'].endswith('@example.invalid'),f'Unsafe email: {table}'); require(not row['account_id'] or row['account_id'] in ids['accounts'],'Missing account')
    for table in ('opportunities','transactions','registrations'):
        for row in data[table]:
            require(row['contact_id'] in ids['contacts'],'Missing contact')
            if table=='registrations':
                require(row['event_id'] in ids['events'],'Missing event'); require(row['registration_date']<=ids['events'][row['event_id']]['event_date'],'Invalid registration date')
            else:
                require(row['product_id'] in ids['products'],'Missing product'); require(row['currency']==config['currency'],'Wrong currency')
                if table=='opportunities':
                    require(row['account_id']==ids['contacts'][row['contact_id']]['account_id'],'Account mismatch'); require(row['created_date']<=row['close_date'],'Invalid close date'); require((row['close_date']>config['as_of'])==(row['status']=='Open'),'Invalid status date')
                else:
                    require(Decimal(row['total'])==Decimal(ids['products'][row['product_id']]['unit_price'])*int(row['quantity']),'Invalid total')
    truth=set()
    for row in data['unification_truth']:
        key=(row['source_system'],row['source_id']); require(key not in truth,'Duplicate truth mapping'); truth.add(key); require(row['source_system'] in ('crm_customers','commerce_customers') and row['source_id'] in ids[row['source_system']] and row['contact_id'] in ids['contacts'],'Invalid truth mapping')
    require(truth=={(table,key) for table in ('crm_customers','commerce_customers') for key in ids[table]},'Incomplete truth mapping')
    return m['counts']

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('directory',type=Path); print(json.dumps(validate(p.parse_args().directory),indent=2))
