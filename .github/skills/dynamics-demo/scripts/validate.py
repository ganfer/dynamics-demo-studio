"""Validate generated logical tables and relationships; no network."""
import argparse,csv,datetime as dt,hashlib,json,re,uuid
from pathlib import Path
from decimal import Decimal
from generate import FIELDS
from input_checks import csv_text

def validate(path):
    m=json.loads((path/'manifest.json').read_text()); config=json.loads((path/'config.json').read_text()); data={}
    def require(condition,message):
        if not condition: raise ValueError(message)
    require(m['synthetic'] is True,'Missing synthetic flag')
    batch=uuid.UUID(m['batch_id'])
    require(m.get('version') in ('0.1.0','0.2.0'),'Unsupported dataset schema')
    if m['version']=='0.2.0': require(config.get('batch_id')==str(batch),'Batch mismatch')
    end=dt.date.fromisoformat(config['as_of']); start=end-dt.timedelta(days=config['history_days'])
    def historical(value): return start <= dt.date.fromisoformat(value) <= end
    for table,fields in FIELDS.items():
        file=path/(table+'.csv'); require(hashlib.sha256(file.read_bytes()).hexdigest()==m['sha256'][file.name],f'Hash mismatch: {table}')
        with file.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f); require(reader.fieldnames==fields.split(),f'Header mismatch: {table}'); rows=list(reader)
        require(all(None not in row and all(v is not None for v in row.values()) for row in rows),f'Malformed CSV: {table}')
        require(len(rows)==m['counts'][table],f'Count mismatch: {table}'); data[table]=rows
        if table!='unification_truth':
            ids=[x[fields.split()[0]] for x in rows]; require(all(ids) and len(ids)==len(set(ids)),f'Invalid IDs: {table}')
    for table,count in config['counts'].items(): require(len(data[table])==count,f'Configured count mismatch: {table}')
    ids={table:{row[FIELDS[table].split()[0]]:row for row in data[table]} for table in FIELDS if table!='unification_truth'}
    require(len({r['email'].lower() for r in data['contacts']})==len(data['contacts']),'Duplicate canonical email')
    for row in data['accounts']:
        csv_text(row['name'],'account'); csv_text(row['industry'],'industry')
        require(int(row['employee_count'])>0,'Invalid employee count')
    for row in data['products']:
        csv_text(row['name'],'product'); require(Decimal(row['unit_price']).is_finite() and Decimal(row['unit_price'])>0,'Invalid price'); require(row['currency']==config['currency'],'Wrong product currency')
    for row in data['events']:
        csv_text(row['name'],'event'); require(start <= dt.date.fromisoformat(row['event_date']) <= end+dt.timedelta(days=90),'Event outside demo horizon')
    require(sum(dt.date.fromisoformat(r['event_date'])>end for r in data['events'])==config.get('future_events',0),'Future event count mismatch')
    pairs=set()
    for table in ('contacts','crm_customers','commerce_customers'):
        for row in data[table]:
            csv_text(row['first_name'],'first name'); csv_text(row['last_name'],'last name')
            if row.get('job_title'): csv_text(row['job_title'],'role')
            require((m['version']=='0.1.0' or bool(re.fullmatch(r'demo-'+batch.hex+r'-[0-9]{6}@example\.invalid',row['email']))) and row['email'].endswith('@example.invalid') and row['email'].count('@')==1 and not any(c.isspace() for c in row['email']),f'Unsafe email: {table}'); require(not row['account_id'] or row['account_id'] in ids['accounts'],'Missing account')
    for row in data['contacts']:
        require(config['business_model']!='B2B' or bool(row['account_id']),'B2B contact needs account')
        require(config['business_model']!='B2C' or not row['account_id'],'B2C contact cannot have account')
    for table in ('opportunities','transactions','registrations'):
        for row in data[table]:
            require(row['contact_id'] in ids['contacts'],'Missing contact')
            if table=='registrations':
                pair=(row['event_id'],row['contact_id']); require(pair not in pairs,'Duplicate event registration'); pairs.add(pair)
                require(row['status'] in ('Registered','Attended','No-show') and historical(row['registration_date']),'Invalid registration status/date')
                require(row['event_id'] in ids['events'],'Missing event'); require(row['registration_date']<=ids['events'][row['event_id']]['event_date'],'Invalid registration date'); require(m['version']=='0.1.0' or ids['events'][row['event_id']]['event_date']<config['as_of'] or row['status']=='Registered','Future event cannot have attendance')
            else:
                require(row['product_id'] in ids['products'],'Missing product'); require(row['currency']==config['currency'],'Wrong currency')
                if table=='opportunities':
                    csv_text(row['name'],'opportunity'); require(row['status'] in ('Open','Won','Lost') and historical(row['created_date']) and Decimal(row['amount']).is_finite() and Decimal(row['amount'])>0,'Invalid opportunity')
                    dt.date.fromisoformat(row['close_date'])
                    require(row['account_id']==ids['contacts'][row['contact_id']]['account_id'],'Account mismatch'); require(row['created_date']<=row['close_date'],'Invalid close date'); require((row['close_date']>config['as_of'])==(row['status']=='Open'),'Invalid status date')
                else:
                    require(historical(row['transaction_date']) and int(row['quantity'])>0,'Invalid transaction date/quantity')
                    require(Decimal(row['total'])==Decimal(ids['products'][row['product_id']]['unit_price'])*int(row['quantity']),'Invalid total')
    truth=set(); coverage={t:set() for t in ('crm_customers','commerce_customers')}
    for row in data['unification_truth']:
        key=(row['source_system'],row['source_id']); require(key not in truth,'Duplicate truth mapping'); truth.add(key); require(row['source_system'] in ('crm_customers','commerce_customers') and row['source_id'] in ids[row['source_system']] and row['contact_id'] in ids['contacts'],'Invalid truth mapping')
        source=ids[row['source_system']][row['source_id']]; canonical=ids['contacts'][row['contact_id']]
        require(source['email']==canonical['email'] and source['account_id']==canonical['account_id'],'Truth does not match canonical contact')
        coverage[row['source_system']].add(row['contact_id'])
    require(all(c==set(ids['contacts']) for c in coverage.values()),'Incomplete canonical source coverage')
    require(truth=={(table,key) for table in ('crm_customers','commerce_customers') for key in ids[table]},'Incomplete truth mapping')
    return m['counts']

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('directory',type=Path); print(json.dumps(validate(p.parse_args().directory),indent=2))
