"""Run python3 build.py to regenerate the static site."""
from pathlib import Path
import re
from shutil import copyfile

import json
from html import escape, unescape

copyfile('brand/icons/favicon.ico', 'favicon.ico')

linkedin = 'https://www.linkedin.com/company/airasilicon/'
template = Path('source/home.tpl').read_text().replace(' id=""','').replace('@linkedin', linkedin)
def block(tag, key=''):
    return re.search(f'<{tag}{key}>.*?</{tag}>', template, re.S)[0]

navigation = {
    'Capabilities': ('Engineering capabilities', [
        ('fpga','FPGA prototyping','Run firmware before silicon arrives.'),
        ('rtl','RTL verification','Check design behavior and coverage.'),
        ('lab','Post-silicon validation','Investigate faults on the bench.'),
        ('teams','Dedicated teams','Add specialists to your team.')]),
    'Solutions': ('Compare engagement models', [
        ('solutions#milestones','Milestone delivery','Agree on a defined result and acceptance tests.'),
        ('solutions#dedicated','Dedicated team','Plan ongoing work across releases.'),
        ('solutions#kickoff','Project kickoff','Set priorities and review the first results.')]),
    'Insights': ('Engineering insights', [
        ('prototype-plan','FPGA test plan','Define a repeatable firmware test.'),
        ('coverage-review','RTL coverage review','Track gaps and verification decisions.'),
        ('bring-up-log','Board bring-up log','Compare successful and failed boots.')]),
    'About': ('About AiraSilicon', [
        ('about#about','Our mission','See how hardware and firmware teams collaborate.'),
        ('about#leadership','Technical leadership','Explore engineering responsibilities.'),
        ('about#ip','Intellectual property','Review confidentiality and ownership.')]),
    'Careers': ('Careers at AiraSilicon', [
        ('life-at-airasilicon','Life at AiraSilicon','Learn how engineers work together.'),
        ('shecare','SheCare','Explore support for women in engineering.'),
        ('careers#careers','Open roles','Review roles and apply online or by email.'),
        ('careers#application','Application guidance','Choose a project to share with us.')]),
    'Contact': ('Contact AiraSilicon', [
        ('contact#project','Project inquiries','Describe your goals and timeline.'),
        ('contact#billing','Billing and purchasing','Get help with invoices or purchase orders.'),
        ('contact#location','T-Works, Hyderabad','Find the address and get directions.'),
        ('careers#careers','Recruitment','Contact the team about an opening.')]),
}

def dropdown(label, overview, destinations):
    entries = ''.join(
        f'<a href="/{path}">{title}<span>{description}</span></a>'
        for path, title, description in destinations)
    return (f'<details name="primary" class="group"><summary>{label}</summary>'
            f'<div class="panel"><a href="/{label.lower()}">{overview} <i aria-hidden="true">→</i></a>'
            f'<div class="destinations">{entries}</div></div></details>')

links = ''.join(f'<a href="/{x.lower()}">{x}</a>' for x in navigation)
groups = ''.join(dropdown(label, *data) for label, data in navigation.items())
header = re.sub('<nav.*?</nav>',f'<nav id="links" aria-label="Main">{groups}</nav>',block('header'),flags=re.S)
header = header.replace('#top','/').replace('#contact','/contact')
footer = block('footer').replace('#top','/').replace('<details id="msa">',f'<nav aria-label="Footer">{links}</nav><details id="msa">')
pages = []
base = 'https://www.airasilicon.in/'
topics = {
    'index':'Semiconductor & Systems Engineering in India',
    'capabilities':'Semiconductor Engineering Services',
    'solutions':'VLSI Engineering Engagement Models',
    'about':'About AiraSilicon | Semiconductor Engineering in India',
    'careers':'Careers in Hardware & Embedded Engineering',
    'contact':'Contact AiraSilicon in Hyderabad, India',
    'prototype-plan':'FPGA Prototype Test Plan and CSV Template',
    'coverage-review':'RTL Coverage Review Guide and Worksheet',
    'bring-up-log':'Board Bring-Up Log Template and Example',
    'teams':'Dedicated VLSI Engineering Teams',
    'fpga':'FPGA Prototyping & Emulation for ASIC Designs',
    'rtl':'RTL Design & UVM Verification Services',
    'lab':'Post-Silicon Validation & Board Bring-Up',
    'insights':'Engineering Insights and Field Guides',
}
company = 'AiraSilicon is a semiconductor and systems engineering company in India supporting digital design, embedded firmware, prototyping and hardware testing.'
def metadata(slug,title,description,url,group):
    topic = topics.get(slug,title)
    headline = topic if 'AiraSilicon' in topic else topic+' | AiraSilicon'
    org = {'@type':'Organization','@id':base+'#organization','logo':base+'logo.svg','description':company,'sameAs':[linkedin],'name':'AiraSilicon','url':base}
    org['address']={'@type':'PostalAddress','addressLocality':'Hyderabad','addressRegion':'Telangana',
                    'streetAddress':'T-Works, Plots 1/D, 1/E, 1/F, Survey No. 83/1, Raidurgam, Ranga Reddy District',
                    'postalCode':'500081','addressCountry':'IN'}
    site = {'@type':'WebSite','@id':base+'#website','name':'AiraSilicon','url':base,'publisher':{'@id':org['@id']}}
    kind = {'about':'AboutPage','contact':'ContactPage','insights':'CollectionPage','capabilities':'CollectionPage'}.get(slug,'WebPage')
    current = {'@type':kind,'@id':url+'#page','url':url,'name':headline,'description':description,'isPartOf':{'@id':site['@id']}}
    current['inLanguage']='en'
    if slug == 'about':
        current['mainEntity'] = {'@id': org['@id']}
    if slug in ('capabilities','insights'):
        entries = services if slug=='capabilities' else guides
        current['mainEntity']={'@type':'ItemList','itemListElement':[
            {'@type':'ListItem','position':i,'name':entry[1],'url':base+entry[0]}
            for i,entry in enumerate(entries,1)]}
    if slug in ('index','about'):
        current['mainEntity']={'@id':org['@id']}
    if group=='capabilities':
        current['mainEntity']={'@type':'Service','name':title,'description':description,'provider':{'@id':org['@id']}}
    if group=='insights':
        current['mainEntity']={'@type':'TechArticle','headline':title,'description':description,'publisher':{'@id':org['@id']},'url':url}
        current['mainEntity']['mainEntityOfPage']={'@id':current['@id']}
        current['mainEntity']['author']={'@id':org['@id']}
        current['mainEntity']['associatedMedia']={'@type':'MediaObject','encodingFormat':'text/csv','contentUrl':base+slug+'.csv'}
    if slug!='index':
        trail=[('Home',base)]
        if group:
            trail.append((group.title(),base+group))
        trail.append((title,url))
        current['breadcrumb']={'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i,'name':label,'item':link}
            for i,(label,link) in enumerate(trail,1)]}
    data=json.dumps({'@context':'https://schema.org','@graph':[org,site,current]},ensure_ascii=False).replace('<',r'\u003c')
    return template.split('<header>')[0].format(title=escape(headline),description=escape(description),
        url=url,kind='article' if group=='insights' else 'website',schema=data,
        )

def page(slug, title, description, body, group=None):
    url = base + (slug if slug!='index' else '')
    pages.append(url)
    head = metadata(slug,title,description,url,group)
    if slug == 'index':
        head = head.replace('</head>', '<meta name="google-site-verification" content="p7xaVb0dS2TG4RLPkVjEVs760-naXO0N5voAUX-_k0Q">\n</head>')
        head = head.replace("</head>", '<meta name="ahrefs-site-verification" content="b85d7cb65118af41a6f061c893b61d71757ca9e681fd916caa2d1ef5b6668cdb">\n</head>')
    active = group or slug
    active_url = '/' if active == 'index' else '/'+active
    bar = header.replace(f'href="{active_url}">',f'href="{active_url}" aria-current="{"location" if group else "page"}">')
    if group:
        bar = bar.replace(f'href="/{slug}">', f'href="/{slug}" aria-current="page">')
    Path(slug+'.html').write_text(head+bar+'\n<main id="content">'+body+'</main>\n'+footer+'\n<script src="site.js"></script></body></html>\n')

def artwork(index):
    # Draw vector signal traces over a measurement grid.
    paths=[]
    for row in range(5):
        y=55+row*38
        d=f'M0 {y}'
        for j in range(10):
            x=j*48
            if (index+row*3+j*j+j*row)%7<4:
                d+=f'H{x+8}v-22h28v22'
        paths.append(f'<path d="{d}H480" opacity="{1-row*.12}"/>')
    return '<svg class="signal" aria-hidden="true" viewBox="0 0 480 240" fill="none" stroke="currentColor" stroke-width="2">'+''.join(paths)+'</svg>'

photos={
    'teams':('engineers-using-simulator-3862149',1649,'Engineers working side by side at simulation workstations'),
    'careers':('photo-of-female-engineer-working-on-her-workspace-3862632',734,'Engineer using a computer beside laboratory equipment'),
    'workshop':('engineers-in-workshop-3912369',734,'Two engineers reviewing a project at a workshop bench'),
    'capabilities':('blue-and-silver-circuit-board-6636476',733,'Close-up of a chip and surrounding components on a blue circuit board')
}
def stock_photo(key):
    _,height,alt=photos[key]
    credit='Sergei Starostin' if key=='capabilities' else 'ThisIsEngineering'
    priority='loading="lazy"' if key=='workshop' else 'fetchpriority="high"'
    return (f'<figure class="stock stock-{key}"><img src="photos/{key}.webp" width="1100" height="{height}" '
            f'srcset="photos/{key}-600.webp 600w, photos/{key}.webp 1100w" sizes="(max-width:800px) 88vw, 36vw" '
            f'{priority} alt="{alt}"><figcaption>Stock photo · '
            f'{credit} / Pexels</figcaption></figure>')

def hero(label,title,desc,action='',parent='',photo=None):
    crumb='<a href="/">Home</a> / '
    if parent:
        crumb+=f'<a href="/{parent.lower()}">{parent}</a> / '
    return f'<div class="banner"><div><div class="crumb">{crumb}{label}</div><h1>{title}</h1><p>{desc}</p>{action}</div>{stock_photo(photo) if photo else artwork(len(pages))}</div>'

def cta(i=4):
    return f'<a class="cta" href="/contact?scope={i}">Discuss your project <i>→</i></a>'

def split(title,body,label=''):
    anchors = {'Milestone delivery':'milestones','Dedicated team':'dedicated',
               'Kickoff and review':'kickoff','What to include':'application'}
    anchor = f' id="{anchors[title]}"' if title in anchors else ''
    eyebrow=f'<small>{label}</small>' if label else ''
    return f'<section{anchor}><div>{eyebrow}<h2>{title}</h2></div><div>{body}</div></section>'

def item(slug,title,desc):
    return f'<a class="item" href="/{slug}"><div><h3>{title}</h3><p>{desc}</p></div><i>↗</i></a>'

services=[
('fpga','FPGA prototyping & emulation','AiraSilicon maps ASIC designs onto FPGA boards so firmware teams can test drivers and interfaces before silicon arrives.',
'Which parts of the design need to run on the board?','Start with the firmware path you want to exercise. For a PCIe driver, that might mean enumerating the device, reading a register and completing one transfer. We map the required logic and document where the prototype differs from the target chip.',
'Target device, clock constraints, available boards and the first firmware milestone.'),
('rtl','RTL design & functional verification','Our RTL verification engineers build SystemVerilog and UVM testbenches, check assertions and review coverage gaps before tape-out.',
'What happens when requests overlap?','Consider a peripheral that receives a reset during a pending write. We agree on the expected result, encode the rule in a checker and exercise variations in the timing of both events. Coverage reports show which cases still need attention.',
'Design maturity, interfaces, existing simulation environment and coverage goals.'),
('lab','Post-silicon validation','Our post-silicon validation team brings up boards, investigates intermittent boot failures and measures performance across voltage and temperature ranges.',
'Why does a board boot only some of the time?','We compare successful and failed boots using a shared time reference. Aligning power, reset, clock and firmware events helps narrow the investigation to the first point where traces diverge.',
'Board revision, target operating conditions, observed symptoms and available instruments.'),
('teams','Dedicated engineering teams','Add dedicated VLSI engineers in India to your team for RTL verification, firmware development or laboratory testing.',
'Who owns each handoff?','For a shared validation effort, your design lead may own the acceptance criteria while our engineers own test execution and evidence collection. A named reviewer decides whether each issue is closed or needs another run.',
'Skills required, collaboration hours, expected duration and the first work package.')]
guides=[
('prototype-plan','Planning your first FPGA prototype','Plan an FPGA prototype by choosing a measurable firmware milestone, defining the RTL boundary and documenting a repeatable board test.',0,[
('Choose one observable outcome','“Boot the software” leaves too much open. A sharper first target is to run a driver that reads a known device ID through the intended bus. Write down the expected value and the point where you will capture the transaction.'),
('Set the prototype boundary','List the blocks on that path, from the processor interface to the register file. Mark each as mapped RTL, board hardware or a model. If a peripheral is modeled, record which timing assumptions the model leaves untested.'),
('Make the run repeatable','Bundle the bitstream identifier, board revision, clock settings, firmware commit and expected console output. Ask another engineer to repeat the test from a powered-off board using only those notes.')]),
('coverage-review','Reviewing RTL coverage gaps','Review RTL coverage gaps by tracing each bin to a requirement, checking stimulus and sampling, and recording a test or waiver decision.',1,[
('Trace a gap to a requirement','Suppose the coverage report shows no stalled reads during a burst. Check whether the interface specification allows that combination and whether the monitor samples the stall before or after the transfer completes.'),
('Separate stimulus from observation','Look for a matching transaction in a waveform. If the transaction occurred, inspect sampling conditions. If it never occurred, review constraints and sequences before adding more random seeds.'),
('Document the decision','Record the requirement, coverage point, seed, waveform and owner. For an unreachable case, attach the rationale and reviewer approval. For a missing test, keep the case open until a regression confirms it.')]),
('bring-up-log','How to log an intermittent boot failure','Use a board bring-up log to compare power, reset and UART timing across cold starts. The CSV template includes a passing run and a failed run.',2,[
('Define a passing boot','Pick a milestone you can observe at the bench. In this illustrative test, the bootloader must send the first byte of its banner within 500 ms of reset release. A pass confirms that the board reached this checkpoint. The operating system and peripherals need separate checks.'),
('Record the bench setup','Give each power cycle a run ID. Record the board revision and serial number, silicon stepping, boot source and firmware build. Include the supply voltage, current limit, attached probes and debugger state. For cold starts, record the power-off interval and check that the relevant rails discharge before reapplying power. Log warm resets separately.'),
('Capture the sequence before reset','Trigger the oscilloscope on the rising input supply at the same threshold for both runs. In this example, time zero is the 5 V input crossing 2.5 V. Capture power-good (PGOOD), active-low reset (RESET_N) and UART TX on the same timebase. Save the waveform and serial log under the run ID. Use the waveform to time the first byte. A host terminal can buffer incoming data.'),
('Compare the two cold starts','In run B01, PGOOD rises at 8 ms and RESET_N rises at 12 ms. The first banner byte appears at 54 ms, 42 ms after reset release. In B02, reset still releases at 12 ms, but PGOOD rises at 15 ms. UART TX stays idle for the full 500 ms after reset release.'),
('Check the reset margin','Subtract the PGOOD timestamp from the reset release timestamp. The margin changes from +4 ms to −3 ms. On B02, reset releases while PGOOD is still low. Check the board schematic and device timing requirements to see which rails PGOOD covers and when reset may release. The two captures alone cannot establish why the boot failed.'),
('Plan the next capture','Probe the monitored rail alongside PGOOD and RESET_N. Repeat the cold start with the same supply settings and off-time. Record when the rail enters its specified range and when PGOOD asserts. This separates a slow voltage ramp from a delay in the power-good signal. Keep every run and report the failure count against the total attempts.')])]
guides.extend([
    ('ready-valid-stalls', 'How to check ready/valid stalls in RTL',
     'Trace a stalled transaction cycle by cycle. Use a CSV worksheet to distinguish a changing payload from a monitor that counts the same transfer twice.', 1, [
        ('Write the transfer rule', 'For this illustrative interface, the receiver accepts a word on a rising clock edge when ready and valid are both high. Once the sender asserts valid, it must hold valid and the payload until acceptance. Check your interface specification before applying these rules.'),
        ('Follow one word', 'At edge 10, valid is high, ready is low and the payload is 0x35. At edge 11 the receiver is still busy. At edge 12 ready rises with 0x35 still present. A monitor that records every valid edge reports three words. The receiver accepted one.'),
        ('Separate a duplicate from lost data', 'If the payload changes to 0x36 at edge 11, the sender has broken the hold rule even if the final word count looks right. Compare the stalled payload at each subsequent edge, including the acceptance edge. Record the first mismatch separately from the scoreboard count.'),
        ('Test consecutive transfers', 'Keep both signals high at edge 13 and present 0x35 again. The receiver has now accepted two identical words. A monitor that removes duplicates by value will miss the second transfer. Check both order and count against the input sequence.')]),
    ('boot-time-measurement', 'How to measure board boot time',
     'Compare cold boots using reset release, the first serial byte and application readiness. Download a CSV to isolate where startup time changed.', 2, [
        ('Choose an observable finish', 'A boot banner tells you when logging began. To measure when a board can do useful work, choose a repeatable operation such as returning a valid response to a status request. Record the polling interval because it limits how precisely you can locate readiness.'),
        ('Use a common clock', 'In this illustrative test, one logic analyzer captures reset release and both serial directions. Set reset release to zero. Record the start of the first transmitted byte and the end of the first complete valid status response. This interval excludes time spent powering up before reset release.'),
        ('Compare the intervals', 'Build A emits its first byte at 40 ms and responds at 180 ms. Build B emits at 42 ms and responds at 262 ms. The total increased by 82 ms. The interval after the first byte grew from 140 to 220 ms, accounting for 80 ms of the change.'),
        ('Narrow the next measurement', 'Add a timestamp around one initialization step between the banner and the response. Repeat both builds on the same board with the same power cycle and polling interval. Keep timeouts as separate outcomes. Two example runs can locate an interval to investigate but cannot establish a typical delay.')]),
])
worksheets = {
    'ready-valid-stalls': (
        'Ready/valid trace worksheet',
        'Sample each row on the rising edge. Count accepted words even when adjacent payloads match.',
        'Edge,Valid,Ready,Payload,Accepted,Running count',
        '10,1,0,0x35,No,0\n11,1,0,0x35,No,0\n12,1,1,0x35,Yes,1\n13,1,1,0x35,Yes,2'),
    'boot-time-measurement': (
        'Boot timing worksheet',
        'Use milliseconds relative to reset release. Subtract the first byte time from the response time for each run.',
        'Build,Board,Boot mode,Poll interval ms,First byte ms,Valid response ms,Interval ms',
        'A,Unit 1,Cold,2,40,180,140\nB,Unit 1,Cold,2,42,262,220'),
    'prototype-plan': (
        'FPGA prototype test plan',
        'Use one row per firmware milestone. Replace the sample register value with the value in your specification. Keep the modeled blocks visible when reviewing what the test proves.',
        'Test ID,Milestone,Mapped logic,Modeled blocks,Board,Bitstream,Firmware,Expected result,Observed result,Evidence,Status',
        'P01,Read device ID,Control bus and ID register,External memory,Rev A,build-04,fw-12,ID 0x1234,ID 0x1234,trace-P01,Pass'),
    'coverage-review': (
        'RTL coverage review worksheet',
        'Use one row per coverage gap. In this example the waveform shows a stall but the coverage monitor misses it. Keep the item open until a rerun confirms the fix.',
        'Requirement,Coverage point,Seed,Evidence,Finding,Next action,Owner,Reviewer,Status',
        'BUS-07,Read stall during burst,173,wave-173,Monitor missed stall,Check sampling event,Verification lead,Design lead,Open'),
    'bring-up-log': (
        'Board bring-up log template',
        'Use one row per power cycle. All event times are in milliseconds from the input trigger. Replace the illustrative values with your measurements. If an edge never appears, record the observation window instead of entering zero.',
        'Run ID,Board,Silicon,Firmware,Boot source,Start,Supply,Debugger,Trigger,Probes,PGOOD rise (ms),RESET_N rise (ms),Reset margin (ms),First banner byte (ms),Pass criterion,Outcome,Scope capture,Serial log,Next check',
        'B01,Rev A SN002,A1,fw-12,QSPI,Cold after 10 s off,5 V / 2 A limit,Detached,VIN rising through 2.5 V,VIN / PGOOD / RESET_N / UART TX,8,12,4,54,Banner starts within 500 ms of reset release,Pass,B01.wfm,B01.log,Repeat cold start with same setup\n'
        'B02,Rev A SN002,A1,fw-12,QSPI,Cold after 10 s off,5 V / 2 A limit,Detached,VIN rising through 2.5 V,VIN / PGOOD / RESET_N / UART TX,15,12,-3,TX idle through 512 ms,Banner starts within 500 ms of reset release,Fail,B02.wfm,B02.log,Capture monitored rail alongside PGOOD and RESET_N')
}

def worksheet(slug):
    name, instructions, columns, rows = worksheets[slug]
    Path(slug+'.csv').write_text(columns+'\n'+rows+'\n')
    records = []
    for row in rows.splitlines():
        pairs = zip(columns.split(','),row.split(','),strict=True)
        fields = ''.join(f'<div><dt>{escape(key)}</dt><dd>{escape(value)}</dd></div>' for key,value in pairs)
        records.append(f'<dl class="record">{fields}</dl>')
    return split(name, f'<p>{instructions}</p>{"".join(records)}'
                 f'<a class="download" href="{slug}.csv" download>Download {name} (CSV) ↓</a>', 'Illustrative example')

catalog=''.join(item(*s[:3]) for s in services)
library=''.join(item(*g[:3]) for g in guides)
home=template.split('<main>')[1].split('<section id="capabilities">')[0]
home+= '<div id="capabilities">'+split('How we support your engineering team',catalog,'Capabilities')+'</div>'
home+=split('Engineering insights',library,'Field guides')+split('Work with us',item('solutions','Plan an engagement','Compare milestone delivery and dedicated teams.')+item('about','About AiraSilicon','See how our hardware and firmware engineers work together.')+item('careers','Careers','Explore open engineering roles.'))
page('index','AiraSilicon',company,home)
def landing(slug,title,desc,content):
    page(slug,title,desc,hero(slug.title(),title,desc,photo=slug if slug in photos else None)+content)
landing('capabilities','Semiconductor engineering services','Compare FPGA prototyping, RTL verification, post-silicon validation and dedicated engineering teams by scope and deliverables.',split('Our services',catalog)+split('Choosing a starting point',item('solutions','Compare project options','Match a delivery model to your next milestone.')))
landing('insights','FPGA, RTL and board bring-up guides','Download CSV templates for FPGA prototype tests, RTL coverage reviews and board bring-up. Each guide includes a filled example and explains how to read it.',split('Field guides',library)+split('Which worksheet should I use?',
    '<p>Before hardware is available, use the <a href="/prototype-plan#worksheet">prototype plan</a> to define what a driver must read. During simulation, record unobserved behavior in the <a href="/coverage-review#worksheet">coverage worksheet</a>. Once the board boots, compare runs in the <a href="/bring-up-log#worksheet">bring-up log</a>.</p>'))
for i,(slug,title,desc,question,example,inputs) in enumerate(services):
    source=block('details',f' id="{slug}"')
    output=source.split('Deliverables: ')[1].split('</p>')[0]
    body=hero('Service',title,desc,cta(i),'Capabilities',photo=slug if slug=='teams' else None)
    body+=split(question,f'<p>{example}</p>','Illustrative scenario')
    body+=split('Scope of work',re.search('<ul>.*?</ul>',source,re.S)[0]+f'<h3>What you receive</h3><p>{output}</p>')
    body+=split('Start a conversation',f'<p>Include these details in your inquiry.</p><p>{inputs}</p>'+cta(i))
    related = [2,0,3,1][i]
    resource = item(*guides[i][:3]) if i<3 else item('solutions','Engagement models','Plan responsibilities and delivery milestones.')
    body+=split('Explore further',resource+item(*services[related][:3]))
    page(slug,title,desc,body,'capabilities')
def publish_guide(slug,title,desc,i,steps):
    body=hero('Field guide',title,desc,'<a href="#worksheet">Jump to the CSV template ↓</a>',parent='Insights')
    body+='<p class="byline">By AiraSilicon</p>'
    for n,(heading,copy) in enumerate(steps,1):
        body+=split(heading,f'<p>{copy}</p>',f'0{n}')
    body+='<div id="worksheet">'+worksheet(slug)+'</div>'
    related = guides[(i+1)%len(guides)]
    if slug == 'bring-up-log':
        related = next(g for g in guides if g[0] == 'boot-time-measurement')
    body+=split('Related reading',item(*services[i][:3])+item(*related[:3]))
    page(slug,title,desc,'<article>'+body+'</article>','insights')
for guide in guides[:3]:
    publish_guide(*guide)
landing('solutions','Engagement models','Choose a defined milestone or a dedicated engineering team based on how often your priorities change.',
split('Milestone delivery','<p>Choose this model when you can define a testable result, such as a working FPGA image or a validation report for a board revision. We agree on the inputs, acceptance tests and review dates in a statement of work.</p>'+item('capabilities','Explore services','Compare technical deliverables.'))+
split('Dedicated team','<p>Choose this model when multiple releases share a changing backlog. Your technical lead sets priorities and our engineers track progress, blockers and test results in your team’s tools.</p>'+item(*services[3][:3]))+
split('Kickoff and review','<ol><li>Describe the next engineering decision and its deadline.</li><li>Agree on confidentiality, access boundaries, deliverables and ownership before sharing design files.</li><li>Review the first test evidence together and agree on the next milestone.</li></ol>'+cta()))
about=block('section',' id="about"')
landing('about','About AiraSilicon','Based in India, AiraSilicon works with product teams from the first digital designs through firmware integration and testing on physical hardware.',about+split('How we work',item('solutions','Client partnerships','See how we organize a project and define ownership.')+item('careers','Join the team','Explore engineering roles.')))
jobs=block('section',' id="careers"').replace('Build Real Hardware With Us.','Open engineering roles')
# Keep the original fragment IDs for previously shared links.
def role_page(match):
    anchor,name,intro,body,apply,email=match.groups()
    slug='careers-'+anchor
    parts=re.findall(r'<h3>(.*?)</h3>(.*?)(?=<h3>|$)',body,re.S)
    assert len(parts)>=5
    menu=[]
    copy=[]
    for n,(heading,paragraphs) in enumerate(parts,1):
        key='part-'+str(n)
        menu.append(f'<a href="#{key}"><span>{n:02}</span>{heading}</a>')
        style=' class="example"' if heading.startswith('Example') else ''
        copy.append(f'<div id="{key}"{style}><h2>{heading}</h2>{paragraphs}</div>')
    actions=(f'<div class="actions"><a class="cta" href="{apply}">Apply for this role <i>↗</i></a>'
             f'<a href="{email}">Apply by email</a></div>')
    mast=hero('Open role',name,intro,actions,'Careers')
    article=(f'<div class="role-layout"><aside><small>On this page</small>'
             f'<nav aria-label="Job description">{"".join(menu)}</nav>'
             f'<a href="/careers#careers">← All openings</a></aside>'
             f'<article>{"".join(copy)}<div class="role-end">{actions}'
             '<p>Sign in with your email to apply and track your application. You can attach a PDF résumé up to 2 MB.</p>'
             '</div></article></div>')
    page(slug,unescape(name),unescape(intro.split('. ')[0])+'.',mast+article,'careers')
    return (f'<div class="opening" id="{anchor}"><h3><a href="/{slug}">{name} ↗</a></h3>'
            f'<p>{intro}</p><a href="/{slug}">View job description →</a></div>')
jobs,n_roles=re.subn(r'<details id="([^"]+)">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*<div class="job-description">(.*?)</div>\s*<div class="actions"><a class="cta" href="([^"]+)">Apply online ↗</a>\s*<a href="([^"]+)">Apply by email ↗</a></div>\s*</details>',role_page,jobs,flags=re.S)
assert n_roles==4
careers_title = 'Careers at AiraSilicon'
careers_intro = 'Explore our graduate trainee role in silicon verification and openings in FPGA verification, post-silicon validation and embedded firmware.'
careers_nav = '<div class="actions"><a class="cta" href="#careers">View open roles ↓</a><a id="life" href="/life-at-airasilicon">Life at AiraSilicon →</a></div>'
careers_body = hero('Open positions',careers_title,careers_intro,careers_nav,photo='careers')+jobs
careers_body += split('Learning and support',
    item('masters-sponsorship','Proposed master’s sponsorship','See how full-time engineers could combine work with postgraduate study.')+
    item('shecare#learning','Professional development through SheCare','Explore course support for eligible women and the proposed additional study benefits.'))
page('careers',careers_title,careers_intro,careers_body+split('What to include','<p>Choose a hardware problem you can discuss publicly. Describe the symptom, the evidence you collected and how you verified your fix. Leave out proprietary designs and client data.</p>'+item('insights','Read our field guides','Explore the kinds of problems we work on.')))
contact=block('section',' id="contact"').replace("Let's Build & Validate Together.",'Project inquiries').replace('<form>','<form id="project"><p>Please leave confidential design files and proprietary specifications out of your first message.</p>')
landing('contact','Contact AiraSilicon','Contact our engineering team in Hyderabad about a project, find billing details or get directions to T-Works. The inquiry form opens a draft in your email app.',contact)
page('life-at-airasilicon','Life at AiraSilicon','Explore your first week at AiraSilicon, see how engineers investigate a board fault and learn about proposed master’s sponsorship.',block('article',' class="life-story"').replace('@workshop',stock_photo('workshop')),'careers')
page('womens-accommodation','Women’s Accommodation in Hyderabad','Learn about optional women’s accommodation in Hyderabad, including housing choices, rent subsidies, refundable deposit advances and relocation support.',Path('source/accommodation.tpl').read_text(),'careers')
page('shecare','SheCare Support for Women in Engineering','Discover how AiraSilicon’s SheCare programme supports eligible women through housing, relocation, health, professional learning and daily travel.',Path('source/shecare.tpl').read_text(),'careers')
for guide in guides[3:]:
    publish_guide(*guide)
page('masters-sponsorship','Master’s Sponsorship for Working Engineers','Explore AiraSilicon’s proposed master’s sponsorship for full-time engineers, including tuition, study leave, mentoring and how to prepare.',Path('source/masters.tpl').read_text().replace('@workshop',stock_photo('workshop')),'careers')
Path('sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{url}</loc></url>\n' for url in pages)+'</urlset>')

Path('robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {base}sitemap.xml\n')
