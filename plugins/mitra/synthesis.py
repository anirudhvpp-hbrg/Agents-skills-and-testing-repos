"""Validate evidence and experiment structure, never certify semantic truth or novelty."""
import time,uuid
from .learning_ledger import same_person

def validate_packet(packet,ledger):
    if not isinstance(packet,dict):return ['packet must be an object']
    errors=[]
    for field in ('scope','proposer','problem','falsifier'):
        if not isinstance(packet.get(field),str) or not packet[field].strip():errors.append(field+' required')
    domains=packet.get('domains',[])
    if not isinstance(domains,list) or len({str(x).strip().casefold() for x in domains if str(x).strip()})<2:errors.append('two distinct domains required')
    for field in ('risks','unknowns'):
        if not isinstance(packet.get(field),list) or not packet[field]:errors.append(field+' required')
    bridge=packet.get('bridge',{})
    if not isinstance(bridge,dict):bridge={}
    if bridge.get('status')!='hypothesis':errors.append('bridge must remain hypothesis')
    for field in ('mechanism','assumptions','disanalogies'):
        if not bridge.get(field):errors.append('bridge '+field+' required')
    experiment=packet.get('experiment',{})
    if not isinstance(experiment,dict):experiment={}
    for field in ('metric','baseline','procedure','budget'):
        if not experiment.get(field):errors.append('experiment '+field+' required')
    novelty=packet.get('novelty',{})
    if not isinstance(novelty,dict):novelty={}
    if novelty.get('scope')!='searched corpus' or not novelty.get('claim') or not novelty.get('searched_sources'):errors.append('bounded novelty claim and search record required')
    for sid in novelty.get('searched_sources',[]):
        try:
            s=ledger._get('sources',sid)
            if s['scope']!=packet.get('scope') or not s['current']:errors.append('novelty source stale or wrong scope')
        except (ValueError,TypeError):errors.append('unknown novelty source')
    premises=packet.get('premises',[])
    if not isinstance(premises,list) or not all(isinstance(x,str) for x in premises) or len(set(premises))<2:errors.append('two distinct reviewed premises required')
    else:
        for key in premises:
            try:
                claim=ledger.claim(key)
                if claim.get('subject'):errors.append('derived rows (ideas, beliefs, packets) cannot be built on a sealed-subject claims yet: their text would sit in the ledger in plaintext and survive crypto-shredding')
                if claim['scope']!=packet.get('scope') or claim['status']!='reviewed' or claim['kind']=='hypothesis':errors.append('premise not reviewed supporting evidence')
                ledger.evidence(claim['evidence'],packet.get('scope'))
            except (ValueError,TypeError):errors.append('unknown, stale or invalid premise')
    return errors

def save_packet(packet,ledger):
    with ledger.transaction():
        errors=validate_packet(packet,ledger)
        if errors:raise ValueError('; '.join(errors))
        row={'id':uuid.uuid4().hex,'packet':packet,'status':'proposed','recorded_at':time.time(),'reviewer':None}
        ledger._put('packets',row)
    return row['id']

def review_packet(packet_id,reviewer,verdict,ledger):
    with ledger.transaction():
        row=ledger.packet(packet_id)
        if not reviewer or same_person(reviewer,row['packet']['proposer']):raise ValueError('distinct reviewer required')
        if row['status']!='proposed':raise ValueError('packet already decided or stale')
        if verdict not in ('accept','reject'):raise ValueError('invalid verdict')
        errors=validate_packet(row['packet'],ledger)
        if errors or row['status']=='stale':raise ValueError('packet evidence no longer eligible')
        row.update(status='reviewed_hypothesis' if verdict=='accept' else 'rejected',reviewer=reviewer,reviewed_at=time.time())
        ledger._put('packets',row)
