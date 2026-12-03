import sys, re, zipfile, json
from pathlib import Path
from collections import Counter
sys.path.insert(0, '.')
from modules.workflow_generator import WorkflowGeneratorEngine
from modules.generate_docx import create_complete_proposal_docx
from docx import Document

PASS = '[PASS]'; FAIL = '[FAIL]'; WARN = '[WARN]'
SEP = '='*76

TESTS = [
    {
        'id': 1, 'name': 'MERN SaaS Dashboard',
        'job_title': 'Full-Stack MERN Developer for SaaS Dashboard',
        'client_name': 'Alex',
        'jd': 'Build a SaaS customer management dashboard using React.js and TypeScript. Backend must use Node.js and Express.js with REST APIs. Authentication must use JWT access tokens and refresh tokens with Admin and User RBAC. Database must be MongoDB. Testing: unit and integration tests using Jest and Supertest. Deployment: Docker, AWS hosting, and GitHub Actions CI/CD. Do not introduce Next.js, Django, FastAPI, PostgreSQL, Vue, or Python.',
        'required': ['React','TypeScript','Node.js','Express','MongoDB','JWT','RBAC','Jest','Supertest','Docker','AWS','GitHub Actions'],
        'forbidden': ['PostgreSQL','Next.js','Vue','FastAPI','Django','Python','GraphQL'],
        'fn': 'audit_1_mern_saas.docx',
    },
    {
        'id': 2, 'name': 'WordPress WooCommerce',
        'job_title': 'WordPress Developer for WooCommerce Store',
        'client_name': 'Sarah',
        'jd': 'Build a WooCommerce e-commerce store. Requirements: WordPress and WooCommerce, Elementor page builder, Custom theme development, Product catalog and checkout, Payment integration with Stripe and PayPal, PHP and MySQL backend customization, Mobile responsive.',
        'required': ['WordPress','WooCommerce','PHP','MySQL','Stripe'],
        'forbidden': ['MongoDB','Node.js','Express','JWT','FastAPI','Django','PostgreSQL'],
        'fn': 'audit_2_wordpress.docx',
    },
    {
        'id': 3, 'name': 'TradeStation EasyLanguage Python',
        'job_title': 'EasyLanguage and Python Algorithmic Trading Developer',
        'client_name': 'James',
        'jd': 'Build an automated trading system. Requirements: TradeStation platform, EasyLanguage strategy development, Python data models and statistical backtesting, Broker SIM execution and order acknowledgment, State reconciliation, Error recovery and risk controls.',
        'required': ['TradeStation','EasyLanguage','Python'],
        'forbidden': ['WordPress','WooCommerce','React','MongoDB','PostgreSQL','Express','Jest'],
        'fn': 'audit_3_tradestation.docx',
    },
    {
        'id': 4, 'name': 'React Node.js AWS DevOps',
        'job_title': 'Senior Full-Stack and AWS DevOps Engineer',
        'client_name': 'Michael',
        'jd': 'Build and deploy a React and Node.js microservice architecture on AWS. Requirements: React frontend with Vite, Node.js and Express backend API, Docker containerization, Terraform Infrastructure as Code, AWS ECS Fargate ALB Route53 and S3, GitHub Actions CI/CD pipeline.',
        'required': ['React','Node.js','AWS','Docker','Terraform','GitHub Actions'],
        'forbidden': ['WordPress','WooCommerce','ServiceNow','EasyLanguage','Django','FastAPI'],
        'fn': 'audit_4_aws_devops.docx',
    },
    {
        'id': 5, 'name': 'ServiceNow ITSM Development',
        'job_title': 'ServiceNow Developer ITSM and Flow Designer',
        'client_name': 'Rachel',
        'jd': 'Implement ServiceNow ITSM workflows, automate using Flow Designer, and integrate via IntegrationHub. Requirements: ServiceNow ITSM incident change and request workflows, Flow Designer automation flows, IntegrationHub spoke configuration, Script Includes and Business Rules, Service Catalog items, Update Set packaging.',
        'required': ['ServiceNow','ITSM','Flow Designer','IntegrationHub'],
        'forbidden': ['WordPress','WooCommerce','React','MongoDB','EasyLanguage','TradeStation','Jest'],
        'fn': 'audit_5_servicenow.docx',
    },
]

INVENTED = [
    (r'\b99\.?\d*%\s*(?:uptime|availability|sla)\b','SLA guarantee'),
    (r'\b(?:14|30|60|90)[- ]day\s*(?:money[\s-]back|guarantee|warranty)\b','warranty claim'),
    (r'\bsub[- ]?50\s*ms\b','sub-50ms claim'),
    (r'\bautomated\s+rollback\b','automated rollback'),
    (r'github\.com/[a-z0-9_-]+/[a-z0-9_-]+','invented GitHub URL'),
    (r'aws\s+secrets\s+manager\b','AWS Secrets Manager'),
]
PLACEHOLDERS = [r'\[your name\]',r'\[freelancer name\]',r'\[hourly rate\]',
    r'\{fe_label\}',r'\{backend_label\}',r'\{tech_stack\}',r'\bdavid miller\b']
RAW_DUMPS = [
    (r'React,\s*TypeScript,\s*RESTful API','React dump'),
    (r'Node\.js,\s*Express\.js,\s*Express','Node dump'),
    (r'MongoDB,\s*JWT,\s*REST\b','Mongo dump'),
]

def extract(path):
    doc = Document(str(path))
    paras,heads,tbl_rows=[],[],[]
    for p in doc.paragraphs:
        t=p.text.strip()
        if not t: continue
        paras.append(t)
        is_h=(p.style.name.startswith('Heading') or
              (p.runs and p.runs[0].bold and len(t)<80 and not t.startswith(('*','-','bullet','|'))))
        if is_h: heads.append(t)
    for tbl in doc.tables:
        for row in tbl.rows:
            cells=[c.text.strip() for c in row.cells if c.text.strip()]
            if cells: tbl_rows.append(cells)
            for c in row.cells:
                ct=c.text.strip()
                if ct: paras.append(ct)
    return paras,heads,tbl_rows,'\n'.join(paras),doc

def run():
    engine = WorkflowGeneratorEngine()
    all_r=[]
    print(SEP)
    print('FINAL REAL-OUTPUT QUALITY AUDIT')
    print(SEP)
    for t in TESTS:
        print()
        print(SEP)
        print('CATEGORY ' + str(t['id']) + ': ' + t['name'])
        print(SEP)
        cpd=engine.generate_complete_proposal(job_title=t['job_title'],job_description=t['jd'],client_name=t['client_name'])
        p=Path(create_complete_proposal_docx(cpd,t['fn']))
        print('  DOCX: ' + str(p) + ' (' + str(p.stat().st_size//1024) + ' KB)')
        paras,heads,tbl_rows,full,doc=extract(p)
        fl=full.lower()
        cl=getattr(cpd,'cover_letter','')
        cw=len(cl.split())
        results=[]
        def r(lbl,ok,det=''):
            s=PASS if ok is True else (WARN if ok=='warn' else FAIL)
            results.append((s,lbl,det))
        # A
        nh=[re.sub(r'^\d+[\.\)]\s*','',h).strip().lower() for h in heads]
        dh=[h for h,c in Counter(nh).items() if c>1]
        r('A. Duplicate headings',not dh,'Found: '+str(dh) if dh else str(len(heads))+' unique')
        # B
        lp=[p2 for p2 in paras if len(p2)>70 and not p2[0] in ('*','-','|')]
        np2=[re.sub(r'\s+',' ',p2.lower()) for p2 in lp]
        dp=[p2 for p2,c in Counter(np2).items() if c>1]
        r('B. Duplicate paragraphs',not dp,str(len(dp))+' dupes: '+dp[0][:60] if dp else str(len(lp))+' unique')
        # C
        qs=[p2 for p2 in paras if '?' in p2 and len(p2)>20]
        nq=[re.sub(r'\s+',' ',q.lower()) for q in qs]
        dq=[q for q,c in Counter(nq).items() if c>1]
        r('C. Duplicate questions',not dq,str(len(dq))+' dupes' if dq else str(len(qs))+' unique')
        # D
        miss=[t2 for t2 in t['required'] if not re.search(r'\b'+re.escape(t2.lower())+r'\b',fl)]
        r('D. Required technologies',not miss,'Missing: '+str(miss) if miss else 'All '+str(len(t['required']))+' present')
        # E
        leak=[t2 for t2 in t['forbidden'] if re.search(r'\b'+re.escape(t2.lower())+r'\b',fl)]
        r('E. Forbidden technologies',not leak,'Leaked: '+str(leak) if leak else 'All '+str(len(t['forbidden']))+' absent')
        # F
        bc=[lbl for pat,lbl in INVENTED if re.search(pat,full,re.IGNORECASE)]
        r('F. Invented claims',True if not bc else 'warn','Possible: '+str(bc) if bc else 'None')
        # G
        ph=[pat for pat in PLACEHOLDERS if re.search(pat,full,re.IGNORECASE)]
        r('G. Placeholders',not ph,'Found: '+str(ph) if ph else 'None')
        # H
        ul=[]
        if re.search(r'localhost:\d+',full): ul.append('localhost URL')
        if re.search(r'blob:',full,re.IGNORECASE): ul.append('blob URL')
        xml=doc._element.xml.lower()
        if 'localhost:8501' in xml: ul.append('localhost in XML')
        if 'blob:http' in xml: ul.append('blob in XML')
        r('H. Localhost/Blob URLs',not ul,str(ul) if ul else 'None')
        # I
        with zipfile.ZipFile(str(p)) as z:
            mf=[n for n in z.namelist() if n.startswith('word/media/')]
        ic=len(doc.inline_shapes)
        ok_d=len(mf)>=2 and ic>=2
        wd_d=len(mf)>=1 and not ok_d
        r('I. Diagrams embedded',True if ok_d else ('warn' if wd_d else False),str(len(mf))+' files in pkg, '+str(ic)+' inline shapes')
        # J
        rtm=[row for row in tbl_rows if len(row)>=3 and
             not any(h in row[0].lower() for h in ['client req','requirement','proposed','phase','deliverable','acceptance'])]
        if rtm:
            sols=[ro[1] if len(ro)>1 else ro[0] for ro in rtm]
            ns=[re.sub(r'\s+',' ',s.lower()) for s in sols]
            ds=[s for s,c in Counter(ns).items() if c>1]
            r('J. RTM row uniqueness',not ds,str(len(ds))+' dup sols: '+ds[0][:50] if ds else str(len(rtm))+' rows unique')
        else:
            r('J. RTM row uniqueness','warn','No RTM rows parsed')
        # K
        r('K. Cover letter',True if cw<=280 else 'warn',str(cw)+' words')
        # L
        rd=[lbl for pat,lbl in RAW_DUMPS if re.search(pat,full,re.IGNORECASE)]
        r('L. Raw tech dumps',not rd,str(rd) if rd else 'None')
        # M
        dbg=bool(re.search(r'\bgen_[a-z0-9]+\b',full) or re.search(r'\buni_\d\b',full))
        r('M. Debug IDs',not dbg,'Found' if dbg else 'None')
        # N
        secs=['understanding','solution','deliverable','mileston','assumption']
        found=[s for s in secs if s in fl]
        r('N. Structure',len(found)>=4,str(len(found))+'/5 key sections')
        # O
        bt=re.findall(r'\[[A-Z][A-Z\s]{3,}\]',full)
        r('O. Bracket tokens',not bt,str(list(set(bt))[:4]) if bt else 'None')

        for s,lbl,det in results:
            suffix=' -- '+det if det else ''
            print('  '+s+'  '+lbl+suffix)
        fails=sum(1 for s,_,_ in results if s==FAIL)
        warns=sum(1 for s,_,_ in results if s==WARN)
        passes=sum(1 for s,_,_ in results if s==PASS)
        print('  --> '+str(passes)+' PASS  '+str(warns)+' WARN  '+str(fails)+' FAIL  | paragraphs:'+str(len(paras))+' | images:'+str(len(mf)))
        all_r.append({'id':t['id'],'name':t['name'],'docx':str(p),'fails':fails,'warns':warns,'passes':passes,'cl':cl,'mf':mf,'rtm':rtm,'results':results})

    print()
    print(SEP)
    print('FINAL SUMMARY')
    print(SEP)
    for rv in all_r:
        stat='ALL PASS' if rv['fails']==0 else str(rv['fails'])+' FAILURE(S)'
        wn=str(rv['warns'])+' warnings'
        print('  Cat '+str(rv['id'])+': '+rv['name']+' -- '+stat+' ('+wn+')')
        print('    DOCX: '+rv['docx'])
        print('    Diagrams: '+str(len(rv['mf']))+' image files embedded')
        if rv['fails']:
            for s,l,d in rv['results']:
                if s==FAIL:
                    print('    ISSUE: '+l+': '+d)

    print()
    print(SEP)
    print('COVER LETTERS')
    print(SEP)
    for rv in all_r:
        print()
        print('--- Category '+str(rv['id'])+': '+rv['name']+' ---')
        print(rv['cl'][:900])

    print()
    print(SEP)
    print('RTM SOLUTION COLUMN (deliverable-specific per row)')
    print(SEP)
    for rv in all_r:
        print()
        print('  Category '+str(rv['id'])+': '+rv['name'])
        for i,row in enumerate(rv['rtm'][:5],1):
            req=row[0][:52]
            sol=row[1][:88] if len(row)>1 else row[0][:88]
            print('    Row '+str(i)+' REQ: '+req)
            print('    Row '+str(i)+' SOL: '+sol)

    total=sum(r['fails'] for r in all_r)
    print()
    print(SEP)
    if total==0:
        print('ALL 5 CATEGORIES PASSED FULL QUALITY AUDIT - ZERO FAILURES')
    else:
        print('TOTAL FAILURES: '+str(total))
    print(SEP)

run()
