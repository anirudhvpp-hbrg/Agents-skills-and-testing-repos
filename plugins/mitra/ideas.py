"""Free-form cross-domain ideas. Connecting is unrestricted; only the facts inside an idea are checked.
Each statement is sourced (quote-backed), computed (arithmetic over cited figures, with lineage), an inference (names what
it follows from) or speculation (said aloud). Checks here are structural: they catch an invented figure, a figure attached
to the wrong claim, a flipped 'not' and unsupported arithmetic. They cannot certify that a sentence is faithful to its quote."""
import ast,re,time,uuid
from .learning_ledger import same_person
LABELS=('sourced','computed','inference','speculation')
MAX_NUMERAL_DENSITY=0.3   # a figure-bearing quote that is mostly numbers cannot pin one figure (needs at least 5 numerals)
MAX_FIGURE_SPAN=300   # a quote this long cannot pin down one figure; cite the narrower span
NEG=re.compile(r"\b(?:not|no|never|none|without|neither|nor|cannot)\b|n't",re.IGNORECASE)
NUM=re.compile(r'\d+(?:[.,]\d+)*')
STOP=set('this that with from have were been will would could should their there which about after before over under into than then them they what when where while also only more most some such each both because'.split())
UNITS=set('percent percentage million billion thousand hundred year years month months week weeks days day hours hour dollars euros rupees units items'.split())
def _nums(t):return set(NUM.findall(str(t)))
def _val(s):return float(s.replace(',',''))
def _words(sentence):
    return {w for w in re.findall(r'[a-z]{4,}',sentence.lower()) if w not in STOP and w not in UNITS}
def _sentences(t):return [s for s in re.split(r'(?<=[.;!?])\s+|\n',str(t)) if s.strip()]
def _figure_in_context(statement,quote):
    """Each figure in the statement must sit in a quote sentence that shares a content word with the statement sentence that
    carries the figure. 'Revenue grew 3 percent' is refused against '... Costs fell 3 percent ...'."""
    bad=[]
    for ss in _sentences(statement):
        w=_words(ss)
        for n in _nums(ss):
            ok=False
            for qs in _sentences(quote):
                if n in _nums(qs) and (not w or w&_words(qs)):ok=True;break
            if not ok:bad.append(n)
    return bad
def check(idea,ledger,scorer=None,threshold=None):
    try:return _check(idea,ledger,scorer,threshold)
    except (AttributeError,TypeError,KeyError,ValueError,ZeroDivisionError,OverflowError):return ['malformed idea']
def _claim_quotes(ledger,ids,scope,errors,i):
    quotes=''
    for cid in ids:
        try:
            c=ledger.claim(cid)
            if c['scope']!=scope or c['status'] in ('rejected','stale','erased') or c['kind']=='hypothesis' or not c['evidence']:raise ValueError
            ledger.evidence(c['evidence'],c['scope']);quotes+=' '.join(ledger.quote_of(e) for e in c['evidence'])+' '
        except (ValueError,TypeError):errors.append(f'{i}: cites unknown, stale, unevidenced or out-of-scope claim')
    return quotes
def _eval(node,env):
    """Restricted arithmetic with unit tracking. + and - need equal units; * and / combine them. No names beyond the inputs."""
    if isinstance(node,ast.Expression):return _eval(node.body,env)
    if isinstance(node,ast.Constant) and type(node.value) in (int,float):return float(node.value),None
    if isinstance(node,ast.Name):
        if node.id not in env:raise ValueError('unknown input '+node.id)
        return env[node.id]
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):v,u=_eval(node.operand,env);return -v,u
    if isinstance(node,ast.BinOp) and type(node.op) in (ast.Add,ast.Sub,ast.Mult,ast.Div):
        (a,ua),(b,ub)=_eval(node.left,env),_eval(node.right,env)
        if isinstance(node.op,(ast.Add,ast.Sub)):
            if ua!=ub:raise ValueError(f'unit mismatch: {ua} vs {ub}')
            return (a+b if isinstance(node.op,ast.Add) else a-b),ua
        if isinstance(node.op,ast.Mult):return a*b,(ua if ub is None else ub if ua is None else f'{ua}*{ub}')
        if b==0:raise ValueError('division by zero')
        return a/b,(ua if ub is None else None if ua==ub else f'{ua or 1}/{ub}')
    raise ValueError('expression not allowed')
def _check_computed(s,i,idea,ledger,errors):
    inputs=s.get('inputs');expr=s.get('expr')
    if not isinstance(inputs,dict) or not inputs or not isinstance(expr,str):errors.append(f'{i}: computed statement needs inputs and expr');return
    env={};allowed=[]
    for name,spec in inputs.items():
        if not isinstance(spec,dict) or not isinstance(spec.get('claim'),str) or type(spec.get('value')) not in (int,float):errors.append(f'{i}: input {name} needs claim and numeric value');continue
        q=_claim_quotes(ledger,[spec['claim']],idea.get('scope'),errors,i)
        unit=spec.get('unit')
        if not isinstance(unit,str) or not unit.strip():errors.append(f'{i}: input {name} needs a unit (or the word dimensionless)');continue
        if unit!='dimensionless':
            near=[qs for qs in _sentences(q) if any(abs(_val(n)-spec['value'])<1e-9 for n in _nums(qs))]   # sentences that hold this very figure
            if not any(unit.lower() in qs.lower() for qs in near):errors.append(f'{i}: input {name} unit "{unit}" is not in the quote sentence that holds {spec["value"]:g}')
        if len(q)>MAX_FIGURE_SPAN:errors.append(f'{i}: input {name} cites a quote too long to pin a figure')
        if not any(abs(_val(n)-spec['value'])<1e-9 for n in _nums(q)):errors.append(f'{i}: input {name}={spec["value"]} is not in its cited quote')
        env[name]=(float(spec['value']),None if unit=='dimensionless' else unit);allowed.append(float(spec['value']))
    if errors and any(e.startswith(f'{i}:') for e in errors):return
    try:result,unit=_eval(ast.parse(expr,mode='eval'),env)
    except (SyntaxError,ValueError) as e:errors.append(f'{i}: {e}');return
    consts=[float(n.value) for n in ast.walk(ast.parse(expr,mode='eval')) if isinstance(n,ast.Constant)]
    shown=[_val(n) for n in _nums(s['text'])]
    for cst in consts:
        if not any(abs(cst-x)<=1e-9 for x in shown):errors.append(f'{i}: the constant {cst:g} in the expression must also appear in the statement text')
    for n in _nums(s['text']):
        x=_val(n)
        if not any(abs(x-a)<=1e-9+0.005*abs(a) for a in allowed+consts+[result]):errors.append(f'{i}: figure {n} is neither an input nor the computed result {result:g}')
    s['_result']=result;s['_unit']=unit
def _check(idea,ledger,scorer=None,threshold=None):
    if not isinstance(idea,dict):return ['idea must be an object']
    errors=[];st=idea.get('statements')
    if not isinstance(st,list) or not st or not all(isinstance(s,dict) for s in st):return ['statements required']
    for f in ('scope','proposer'):
        if not isinstance(idea.get(f),str) or not idea[f].strip():errors.append(f+' required')
    for i,s in enumerate(st):
        lab=s.get('label');text=s.get('text','')
        if lab not in LABELS or not isinstance(text,str) or not text.strip():errors.append(f'{i}: label and text required');continue
        if lab=='sourced':
            ids=s.get('claims')
            if not isinstance(ids,list) or not ids or not all(isinstance(c,str) for c in ids):errors.append(f'{i}: sourced statement needs claims');continue
            quotes=_claim_quotes(ledger,ids,idea.get('scope'),errors,i)
            if _nums(text) and len(quotes)>MAX_FIGURE_SPAN:errors.append(f'{i}: quote too long ({len(quotes)} chars) to support a specific figure; cite a narrower span')
            nq=len(NUM.findall(quotes));wq=len(re.findall(r'[A-Za-z]+|[0-9]+',quotes))
            if _nums(text) and nq>=5 and nq/max(1,wq)>MAX_NUMERAL_DENSITY:errors.append(f'{i}: the cited quote is mostly numbers ({nq} of {wq} tokens); it cannot pin one figure')
            if _nums(text)-_nums(quotes):errors.append(f'{i}: figure {sorted(_nums(text)-_nums(quotes))} not in cited evidence')
            else:
                bad=_figure_in_context(text,quotes)
                if bad:errors.append(f'{i}: figure {bad} is in the quote but not alongside the statement\'s own subject')
            if bool(NEG.search(text))!=bool(NEG.search(quotes)):errors.append(f'{i}: negation differs from cited evidence; relabel as inference')
            if scorer is not None:
                if threshold is None:errors.append(f'{i}: an entailment scorer needs a calibrated threshold (see conformal.py)')
                elif scorer(text,quotes)<threshold:errors.append(f'{i}: entailment score below the calibrated threshold')
        elif lab=='computed':_check_computed(s,i,idea,ledger,errors)
        elif lab=='inference':
            basis=s.get('from')
            if not isinstance(basis,list) or not basis or any(type(b) is not int or not 0<=b<i for b in basis):errors.append(f'{i}: inference must follow from earlier statements');continue
            if _nums(text)-set().union(*(_nums(st[b].get('text','')) for b in basis)):errors.append(f'{i}: inference introduces a figure absent from its basis')
    return errors
def propose(idea,ledger,scorer=None,threshold=None):
    """scorer(statement, quote) -> float is optional. With one, every FACT must also clear a threshold calibrated on known entailments."""
    with ledger.transaction():
        e=check(idea,ledger,scorer,threshold)
        if e:raise ValueError('; '.join(e))
        cited={c for s in idea['statements'] for c in (s.get('claims') or [])}|{v['claim'] for s in idea['statements'] for v in (s.get('inputs') or {}).values()}
        if any(ledger.sealed_claim(c) for c in cited):raise ValueError('derived rows (ideas, beliefs, packets) cannot be built on a sealed-subject claims yet: their text would sit in the ledger in plaintext and survive crypto-shredding')
        row={'id':uuid.uuid4().hex,'idea':idea,'status':'open','recorded_at':time.time()};ledger._put('ideas',row)
    return row['id']
def render(idea_id,ledger):
    row=ledger._get('ideas',idea_id);tag={'sourced':'FACT','computed':'COMPUTED','inference':'INFERENCE','speculation':'SPECULATION'}
    out=[f"[{row['status'].upper()}] {row['idea'].get('title','idea')}"]
    for i,s in enumerate(row['idea']['statements']):
        ref=' <- '+','.join(str(b) for b in s.get('from',[])) if s['label']=='inference' else ''
        if s['label']=='computed':ref=f" = {s['expr']} over "+', '.join(f"{k}={v['value']}" for k,v in s['inputs'].items())
        out.append(f"{i}. [{tag[s['label']]}{ref}] {s['text']}")
    return '\n'.join(out)
def settle(idea_id,experiment_id,supported,reviewer,ledger):
    """An idea is promoted only once, by a reported experiment on one of its own claims, never by its author."""
    if type(supported) is not bool:raise ValueError('supported must be true or false')
    with ledger.transaction():
        row=ledger._get('ideas',idea_id);ex=ledger._get('experiments',experiment_id)
        if row['status']!='open':raise ValueError('idea is not open (settled or stale)')
        if check(row['idea'],ledger):raise ValueError('idea evidence no longer eligible')
        if ex['status']!='reported':raise ValueError('experiment has no reported outcome')
        cited={c for s in row['idea']['statements'] for c in (s.get('claims') or [])}|{v['claim'] for s in row['idea']['statements'] for v in (s.get('inputs') or {}).values()}
        if ex['claim_id'] not in cited:raise ValueError('experiment is not about a claim this idea cites')
        if not reviewer or same_person(reviewer,row['idea']['proposer']) or same_person(reviewer,ex['registered_by']):raise ValueError('distinct reviewer required')
        row.update(status='supported' if supported else 'refuted',experiment=experiment_id,reviewer=reviewer,settled_at=time.time());ledger._put('ideas',row)
