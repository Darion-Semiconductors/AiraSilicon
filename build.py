"""Run python3 build.py to regenerate the static site."""
from pathlib import Path
from datetime import date, datetime
from zoneinfo import ZoneInfo
import re
from shutil import copyfile

import hashlib
import json
from html import escape, unescape

copyfile('brand/icons/favicon.ico', 'favicon.ico')

linkedin = 'https://www.linkedin.com/company/airasilicon/'
github = 'https://github.com/AiraSilicon'
template = Path('source/home.tpl').read_text().replace(' id=""','').replace('@linkedin', linkedin).replace('@github', github)
def block(tag, key=''):
    return re.search(f'<{tag}{key}>.*?</{tag}>', template, re.S)[0]

navigation = {
    'Capabilities': ('Engineering capabilities', [
        ('fpga','FPGA prototyping','Run firmware before silicon arrives.'),
        ('rtl','RTL verification','Check design behavior and coverage.'),
        ('lab','Post-silicon validation','Investigate faults on the bench.'),
        ('firmware','Embedded firmware','Bring up drivers and test error recovery.'),
        ('teams','Dedicated teams','Add specialists to your team.')]),
    'Solutions': ('Compare engagement models', [
        ('solutions#milestones','Milestone delivery','Agree on a defined result and acceptance tests.'),
        ('solutions#dedicated','Dedicated team','Plan ongoing work across releases.'),
        ('solutions#kickoff','Project kickoff','Set priorities and review the first results.')]),
    'Insights': ('Engineering insights', [
        ('prototype-plan','FPGA readiness','Assess the driver integration path.'),
        ('coverage-review','RTL coverage review','Track gaps and verification decisions.'),
        ('bring-up-log','Board bring-up','Investigate cold-start failures.')]),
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
page_hashes = {}
base = 'https://www.airasilicon.in/'
topics = {
    'index':'AiraSilicon – Semiconductor & Systems Engineering',
    'capabilities':'Engineering Capabilities',
    'solutions':'VLSI Engineering Engagement Models',
    'about':'About AiraSilicon',
    'careers':'Careers at AiraSilicon',
    'contact':'Contact Us',
    'teams':'Dedicated VLSI Engineering Teams',
    'firmware':'Embedded Firmware Development & Driver Testing',
    'fpga':'FPGA Prototyping & Emulation for ASIC Designs',
    'rtl':'RTL Design & UVM Verification Services',
    'lab':'Post-Silicon Validation & Board Bring-Up',
    'insights':'Engineering Insights',
}
company = 'AiraSilicon is a semiconductor and systems engineering company in Hyderabad, India. We design digital circuits, develop firmware and test hardware.'
def metadata(slug,title,description,url,group,job=None):
    topic = topics.get(slug,title)
    headline = topic if 'AiraSilicon' in topic else topic+' | AiraSilicon'
    org = {'@type':'Organization','@id':base+'#organization','logo':base+'logo.svg','description':company,'sameAs':[linkedin, github],'name':'AiraSilicon','url':base}
    org['email']='contact@airasilicon.in'
    org['address']={'@type':'PostalAddress','addressLocality':'Hyderabad','addressRegion':'Telangana',
                    'streetAddress':'T-Works, Plots 1/D, 1/E, 1/F, Survey No. 83/1, Raidurgam, Ranga Reddy District',
                    'postalCode':'500081','addressCountry':'IN'}
    site = {'@type':'WebSite','@id':base+'#website','name':'AiraSilicon','url':base,'publisher':{'@id':org['@id']}}
    kind = {'about':'AboutPage','contact':'ContactPage','insights':'CollectionPage','capabilities':'CollectionPage'}.get(slug,'WebPage')
    current = {'@type':kind,'@id':url+'#page','url':url,'name':headline,'description':description,'isPartOf':{'@id':site['@id']}}
    current['inLanguage']='en'
    if slug in ('capabilities','insights'):
        entries = services if slug=='capabilities' else articles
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
        current['mainEntity']['dateModified']=article_dates[slug]
    if job:
        current['mainEntity'] = {
            '@type':'JobPosting', '@id':url+'#job', 'url':url, 'title':title,
            'hiringOrganization':{'@id':org['@id']},
            'employmentType':'FULL_TIME',
            'jobLocation':{'@type':'Place','address':{
                '@type':'PostalAddress','addressLocality':'Hyderabad',
                'addressRegion':'Telangana','addressCountry':'IN'}},
            **job,
        }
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

def page(slug, title, description, body, group=None, job=None):
    url = base + (slug if slug!='index' else '')
    pages.append(url)
    head = metadata(slug,title,description,url,group,job)
    # Track substantive content and metadata, independent of deployment time.
    page_hashes[url] = hashlib.sha256((head + body).encode()).hexdigest()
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
'Skills required, collaboration hours, expected duration and the first work package.'),
('firmware','Embedded firmware development','AiraSilicon develops low-level drivers and startup code for embedded systems. We test register access, interrupts and error recovery on prototypes and boards.',
'Why does a driver read the device ID but miss a transfer?', 'A device ID read exercises the register bus. A transfer also depends on descriptor setup, completion status and interrupt delivery. If the driver times out, we compare the peripheral status with the interrupt observed by the processor before changing the timeout.',
'Target processor, peripheral interface, board or FPGA availability and the first operation your driver must complete. Keep proprietary files out of the initial inquiry.')]
articles = [
    ('prototype-plan', 'FPGA readiness for driver integration',
     'A driver can read a device ID while the interrupt path is still disconnected. Which parts of the SoC must an FPGA prototype preserve for firmware integration?', 0, [
        ('The first register read', 'A valid device ID establishes that one read reached a responding address. A driver that submits work and sleeps until an interrupt depends on a longer path. The command must reach the peripheral, the peripheral must signal completion, and the interrupt controller must route that event to the processor.'),
        ('Where the model ends', 'Consider an illustrative DMA prototype. The FPGA implements the register bank and interrupt controller, but a memory model returns every request immediately. The driver can exercise descriptor setup and completion handling. The same build leaves queue pressure and delayed write responses largely untested.'),
        ('A race at completion', 'Suppose the driver clears an interrupt and submits a second descriptor. If the first clear reaches the peripheral after the second completion, the driver may wait indefinitely. Whether that sequence is legal depends on the ordering rules for the bus and the register semantics. A console trace alone cannot resolve the order at the peripheral.'),
        ('Evidence for firmware handoff', 'Capture the clear write, descriptor acceptance, completion status and processor interrupt on the same timeline. A useful handoff pairs that trace with the bitstream, register map revision and driver commit. It names the transactions the model can delay and identifies any remaining tests that require a different memory system or target silicon.')]),
    ('coverage-review', 'RTL coverage closure and sign-off risk',
     'An empty coverage bin can point to missing stimulus, a sampling error or an unreachable state. Each finding calls for a different sign-off decision.', 1, [
        ('What did the regression exercise?', 'A passing regression says little about an error path that no test entered. For a requirement that a controller recover after a timeout, the review needs evidence of the timeout, the recovery sequence and a successful subsequent transaction. A counter that records entry into the timeout state covers only the first event.'),
        ('When a coverage bin stays empty', 'In an illustrative review, the missing cross is a read timeout with two requests outstanding. The test sequence issues two reads, but the bus trace shows the first response arriving before the second request is accepted. The sequence generated two requests without creating the overlap the requirement calls for.'),
        ('Stimulus or sampling?', 'Delaying the first response can create the overlap if the interface permits it. If the trace already shows two outstanding reads at timeout, inspect the sampling event instead. A monitor that decrements the count before sampling may report only one. Changing the stimulus again would leave that discrepancy unresolved.'),
        ('The basis for an exclusion', 'A single-entry configuration may make the same cross unreachable. An exclusion should cite the depth parameter, the applicable build and the design constraint that prevents a second acceptance. Carrying that exclusion into a deeper configuration would hide a valid scenario.'),
        ('What belongs in sign-off', 'For each open requirement, the review record links the configuration and test seed to a waveform and a checker result. A reviewer can then distinguish a demonstrated recovery from a coverage model correction and identify any residual risk that still needs an owner.')]),
    ('bring-up-log', 'Board bring-up and cold-start failures',
     'A board boots after a warm reset but intermittently fails from power-off. Power sequencing, reset timing and boot traffic can narrow the fault before firmware logs begin.', 2, [
        ('What changes on a warm reset?', 'A warm reset may leave supply rails regulated, oscillators running and external devices configured. Which state survives depends on the reset tree. The schematic and reset-domain definitions establish which parts of the cold-start sequence a successful retry bypasses.'),
        ('The first observable difference', 'Consider an illustrative board with a shared power-good signal (PGOOD) and an active-low processor reset (RESET_N). Both captures start when the input supply crosses 2.5 V. On the passing boot, PGOOD rises at 8 ms and reset releases at 12 ms. The first UART byte follows at 54 ms.'),
        ('Reset releases before power-good', 'On the failed boot, reset releases at the same 12 ms point. PGOOD rises at 15 ms and UART TX remains idle for another 500 ms. The order of the two edges has reversed. The first measured difference is already present before the expected console output.'),
        ('Which rail matters?', 'An aggregate PGOOD signal can include a peripheral supply that the processor does not need at reset. The relevant comparison is between the processor’s documented supply and clock requirements and the signals at its pins. Probing the rail alongside its supervisor output separates a late voltage ramp from a delayed indication.'),
        ('Where the boot path diverges', 'If the required rails and clock meet specification, boot-source traffic becomes the next useful observation. On a board configured for external flash, a chip-select pulse followed by repeated reads points to a different investigation from a bus that never leaves idle. A decode of the command and address helps locate the last transaction shared by both runs.'),
        ('Evidence for a board change', 'Before changing the reset circuit, repeat the cold starts with a controlled reset delay and the same power-off interval. Record failures per attempt for each setting, board revision and firmware build. A delay that improves boot reliability narrows the timing window. A design change still needs a measured margin against the device limits across the intended operating conditions.')]),
    ('ready-valid-stalls', 'Ready/valid monitoring under backpressure',
     'Run a Python experiment with 256 ready patterns to see when a transaction monitor duplicates transfers or drops identical words.', 1, [
        ('The transaction boundary', 'For a synchronous ready/valid channel with a stable payload requirement, a transfer occurs on each rising edge where both signals are high. Once valid is asserted, the sender holds the word and its associated control fields until acceptance. A checker needs to observe stalled cycles even though the scoreboard receives no new transaction.'),
        ('One word, three samples', 'In an illustrative trace, the sender presents 0x35 with valid high on edges 10, 11 and 12. Ready is low for the first two edges and high on the third. A monitor that publishes a word whenever valid is high queues three entries. The receiver accepts one.'),
        ('A defect the word count misses', 'Now suppose the payload changes to 0x36 on edge 12. The transfer count is still one. A stability assertion that checks only cycles with ready low misses the change at acceptance. The obligation from edge 11 extends through edge 12 and includes sideband fields such as byte enables and the end-of-packet flag.'),
        ('Regression coverage', 'The complementary case is a continuous stream with ready and valid high. Two identical words on consecutive edges are two transfers. A monitor that suppresses repeated values would lose data. A regression covering both patterns can check the monitor against accepted edges while a separate assertion checks the sender throughout each stall.')]),
    ('boot-time-measurement', 'Boot latency from power-on to service readiness',
     'A faster boot banner can conceal a slower product start. Measuring the first successful service request shows where startup time goes and what the user experiences.', 2, [
        ('The product milestone', 'For a networked controller, the first useful event may be a valid response to a status request. The UART banner measures an earlier point in firmware execution. Power application, reset release and the first response belong on one timeline so a change in the reset circuit remains visible in the product measurement.'),
        ('A gain that disappears at startup', 'In an illustrative comparison, two builds run on the same board. The first prints its banner at 180 ms and answers a request at 900 ms. The second prints at 120 ms and answers at 940 ms. Both measurements start at the same input voltage threshold. The banner advances by 60 ms while the first response slips by 40 ms.'),
        ('Where the extra time went', 'The interval from banner to response grew from 720 to 820 ms. Link negotiation, address acquisition and application initialization can overlap. Correlating a firmware marker with link status and packet timestamps shows which prerequisite finished last. Adding the duration of every task would count overlapping work twice.'),
        ('Resolution of the measurement', 'A client that polls every 100 ms can miss the instant a service becomes available by almost a full polling interval. A 40 ms difference in first response deserves a closer look at request timing. A device-side marker and a packet capture can separate service initialization from the wait for the next request.'),
        ('Release comparison', 'Keep cold starts and warm resets in separate populations. Report the build, board revision, network conditions, polling interval and number of attempts alongside the latency distribution. Include timeouts in the failure count so a build that fails on its slowest starts cannot appear faster simply because those runs disappeared.')])
]

article_dates = {
    'prototype-plan': '2026-12-15',
    'coverage-review': '2026-12-15',
    'bring-up-log': '2026-12-15',
    'ready-valid-stalls': '2026-12-16',
    'boot-time-measurement': '2026-12-15',
}
handoffs = {
    'firmware': ('Driver acceptance test', 'Submit two transfers with distinct payloads. Check that each completion reaches the correct buffer exactly once. Then suppress one completion in the test model. The driver must report a timeout within the agreed limit and complete the next transfer after recovery. Record the firmware commit, board revision and event trace for each run.'),
    'fpga': ('Driver handoff note', 'The driver reads the device ID and receives a completion interrupt. The memory model responds immediately. Release this build for register and interrupt tests. Keep timeout testing open until the model can delay a response.'),
    'rtl': ('Coverage review decision', 'A test issues two reads, but the first response arrives before the second request is accepted. Leave the coverage gap open. Rerun with a delayed response and check that both reads are outstanding when the timeout occurs.'),
    'lab': ('Cold-start finding', 'Reset releases 4 ms after power good on a passing boot and 3 ms before it on a failed boot. Capture the individual supply rails before deciding whether to change the reset circuit.'),
    'teams': ('Weekly engineering handoff', 'Firmware reaches its startup banner earlier, but the first service response arrives later. The firmware owner will log network readiness. The validation owner will repeat the run with a shorter polling interval before the release review.')
}
article_checks = {
    'prototype-plan': 'Ask the firmware lead which driver paths still depend on behaviour the prototype cannot reproduce.',
    'coverage-review': 'Ask the verification lead to trace one open bin back to a requirement, an observed transaction and a decision owner.',
    'bring-up-log': 'Ask the board designer to compare the measured sequence with the required voltage and clock limits for this device revision.',
    'ready-valid-stalls': 'Ask the interface owner which clock edge commits a transfer and when the payload must remain stable.',
    'boot-time-measurement': 'Ask the product owner which service must be usable and what timing resolution the acceptance test needs.'
}
catalog=''.join(item(*s[:3]) for s in services)
library=''.join(item(*g[:3]) for g in articles)
home=template.split('<main>')[1].split('<section id="capabilities">')[0]
home+= '<div id="capabilities">'+split('How we support your engineering team',catalog,'Capabilities')+'</div>'
home+=split('Why did one board boot and the other stall?',item('bring-up-log#trace','Compare two cold-start traces','See how the order of reset and power good changes the next measurement.'),'Illustrative lab report')
home+=split('Engineering insights',library,'Technical articles')+split('Work with us',item('solutions','Plan an engagement','Compare milestone delivery and dedicated teams.')+item('about','About AiraSilicon','See how our hardware and firmware engineers work together.')+item('careers','Careers','Explore open engineering roles.'))
page('index','AiraSilicon','Explore AiraSilicon’s semiconductor and systems engineering services in Hyderabad, India, from RTL verification and FPGA prototyping to firmware and silicon validation.',home)
def landing(slug,title,desc,content):
    page(slug,title,desc,hero(slug.title(),title,desc,photo=slug if slug in photos else None)+content)
service_choices = split('Where should we investigate a failed register write?',
    item('rtl','The write fails in simulation','Use RTL verification to check whether the controller accepts a write during reset and when the register should change.')+
    item('fpga','The driver needs a hardware target','Run the driver on an FPGA prototype and compare the bus transactions with the simulated sequence before silicon arrives.')+
    item('firmware','The write succeeds but the driver times out','Trace the completion flag and interrupt handler, then test whether the driver recovers after a missed event.')+
    item('lab','Only the physical board fails','During board bring-up, capture the reset signal and clock alongside the first firmware access. Compare a passing boot with a failed one.'),
    'Illustrative example')
landing('capabilities','Engineering capabilities','Compare embedded firmware development, FPGA prototyping, RTL verification, post-silicon validation and dedicated engineering teams.',split('Our services',catalog)+service_choices+split('Choosing a starting point',item('solutions','Compare project options','Match a delivery model to your next milestone.')))
examples = [
    ('rtl-verification', 'Check a ready/valid monitor', 'Run SystemVerilog assertions across 256 backpressure patterns and compare two Python monitors.'),
    ('fpga-prototyping', 'Trace an FPGA interrupt', 'Simulate an interrupt while masked and test what happens when a new event coincides with a clear.'),
    ('embedded-firmware', 'Test a sensor driver in C', 'Use a simulated peripheral to check whether a sample arriving on the last allowed poll is accepted.'),
    ('silicon-validation', 'Measure boot latency with Python', 'Compare synthetic boot captures and report timeouts separately from successful runs.'),
]
example_links = ''.join(
    f'<a class="item" href="{github}/{repo}"><div><h3>{label}</h3><p>{summary}</p></div><i aria-hidden="true">↗</i></a>'
    for repo,label,summary in examples)
example_intro = f'<p>Each repository includes tests you can run without a board.</p><a class="resource-link" href="{github}">Browse AiraSilicon on GitHub ↗</a>'
landing('insights','Engineering insights','Technical articles from AiraSilicon on driver integration, RTL verification and system behavior during board bring-up.',split('Design and validation',library)+split('Run the engineering examples',example_intro+example_links))
for i,(slug,title,desc,question,example,inputs) in enumerate(services):
    source=block('details',f' id="{slug}"')
    output=source.split('Deliverables: ')[1].split('</p>')[0]
    inquiry_scope = 'firmware' if slug == 'firmware' else i
    body=hero('Service',title,desc,cta(inquiry_scope),'Capabilities',photo=slug if slug=='teams' else None)
    body+=split(question,f'<p>{example}</p>','Illustrative scenario')
    body+=split('Scope of work',re.search('<ul>.*?</ul>',source,re.S)[0]+f'<h3>What you receive</h3><p>{output}</p>')
    heading,decision=handoffs[slug]
    evidence=['prototype-plan','coverage-review','bring-up-log#trace','boot-time-measurement','prototype-plan'][i]
    body+=split(heading,f'<p>{decision}</p><a href="/{evidence}">Examine the engineering example →</a>','Illustrative deliverable')
    if slug=='rtl':
        body+=split('Verification experiment',item('ready-valid-stalls#monitor-study','Compare two transaction monitors','Run a Python model across 256 backpressure patterns.'))
    body+=split('Start a conversation',f'<p>Include these details in your inquiry.</p><p>{inputs}</p>'+cta(inquiry_scope))
    related = [4,0,4,1,2][i]
    resource = item('solutions','Engagement models','Plan responsibilities and delivery milestones.') if i<3 else item('insights','Engineering articles','See examples of technical decisions across disciplines.')
    body+=split('Explore further',resource+item(*services[related][:3]))
    page(slug,title,desc,body,'capabilities')
def publish_article(slug,title,desc,i,sections):
    body=hero('Technical article',title,desc,parent='Insights')
    article_update=date.fromisoformat(article_dates[slug])
    body+=f'<p class="byline">By AiraSilicon · Updated <time datetime="{article_update}">{article_update.day} {article_update:%B %Y}</time></p>'
    for heading,copy in sections:
        body+=split(heading,f'<p>{copy}</p>')
        if slug=='bring-up-log' and heading=='Reset releases before power-good':
            body+=Path('source/cold-start.tpl').read_text()
    if slug=='ready-valid-stalls':
        code=escape(Path('source/handshake.py').read_text())
        body+=Path('source/monitor-study.tpl').read_text().replace('@source',code).replace('@github',github)
    body+=split('Question for the review',f'<p>{article_checks[slug]}</p>')
    related = next(a for a in articles if a[3] == i and a[0] != slug) if i else articles[2]
    body+=split('Related reading',item(*services[i][:3])+item(*related[:3]))
    if slug in ('prototype-plan','boot-time-measurement'):
        body+=split('Firmware integration',item(*services[4][:3]))
    page(slug,title,desc,'<article>'+body+'</article>','insights')

for article in articles[:3]:
    publish_article(*article)
landing('solutions','Engagement models','Choose a defined milestone or a dedicated engineering team based on how often your priorities change.',
split('Milestone delivery','<p>Choose this model when you can define a testable result, such as a working FPGA image or a validation report for a board revision. We agree on the inputs, acceptance tests and review dates in a statement of work.</p>'+item('capabilities','Explore services','Compare technical deliverables.'))+
split('Dedicated team','<p>Choose this model when multiple releases share a changing backlog. Your technical lead sets priorities and our engineers track progress, blockers and test results in your team’s tools.</p>'+item(*services[3][:3]))+
split('Kickoff and review','<ol><li>Describe the next engineering decision and its deadline.</li><li>Agree on confidentiality, access boundaries, deliverables and ownership before sharing design files.</li><li>Review the first test evidence together and agree on the next milestone.</li></ol>'+cta()))
about=block('section',' id="about"')
landing('about','About AiraSilicon','Learn how AiraSilicon’s engineering team in Hyderabad, India reviews designs, tests hardware and handles confidentiality and intellectual property.',about+split('What goes into a technical review?', '<p>For a startup failure, a validation engineer records the board revision, firmware build and measured signals. A design reviewer checks the sequence against the device requirements. The handoff identifies the next measurement and who will make the release decision.</p>'+item('bring-up-log#trace','Read an illustrative lab report','Compare the evidence from a passing and a failed cold start.'))+split('How we work',item('capabilities','Semiconductor engineering services','Compare RTL verification, FPGA prototyping and post-silicon validation.')+item('solutions','Client partnerships','See how we organize a project and define ownership.')+item('careers','Join the team','Explore engineering roles.')))
jobs=block('section',' id="careers"').replace('Build Real Hardware With Us.','Open engineering roles')
# Earliest public website postings, including the original combined careers page.
# Remove a closed role from both this mapping and the template's open vacancies.
posted_dates = {
    'fpga-verification': '2026-12-14',
    'post-silicon-validation': '2026-12-14',
    'embedded-firmware-test': '2026-12-14',
    'graduate-silicon-verification': '2026-12-15',
}
# Keep the original fragment IDs for previously shared links.
def role_page(match):
    anchor,name,intro,body,apply,email=match.groups()
    assert apply == 'https://hiring.airasilicon.in/application?role='+anchor, anchor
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
    posted = date.fromisoformat(posted_dates[anchor])
    details = 'Hyderabad, Telangana, India · Full-time, permanent'
    if anchor != 'graduate-silicon-verification':
        details += ' · On-site · 4–8 years of experience'
    facts = f'<p>{details}</p><p>Posted <time datetime="{posted}">{posted:%d %B %Y}</time></p>'
    mast=hero('Open role',name,intro,facts+actions,'Careers')
    job = {'datePosted':posted.isoformat(),
           'description':f'<p>{intro}</p><p>{details}</p>'+body.strip()}
    article=(f'<div class="role-layout"><aside><small>On this page</small>'
             f'<nav aria-label="Job description">{"".join(menu)}</nav>'
             f'<a href="/careers#careers">← All openings</a></aside>'
             f'<article>{"".join(copy)}<div class="role-end">{actions}'
             '<p>Sign in with your email to apply and track your application. You can attach a PDF résumé up to 2 MB.</p>'
             '</div></article></div>')
    page(slug,unescape(name),unescape(intro.split('. ')[0])+'.',mast+article+split('Explore the engineering work',
        item('about','About AiraSilicon','Learn how design, firmware and lab engineers review a hardware issue together.')+
        item('capabilities','Engineering services','Follow a register write from simulation to a physical board.')),'careers',job=job)
    return (f'<div class="opening" id="{anchor}"><h3><a href="/{slug}">{name} ↗</a></h3>'
            f'<p>{intro}</p><a href="/{slug}">View job description →</a></div>')
jobs,n_roles=re.subn(r'<details id="([^"]+)">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*<div class="job-description">(.*?)</div>\s*<div class="actions"><a class="cta" href="([^"]+)">Apply online ↗</a>\s*<a href="([^"]+)">Apply by email ↗</a></div>\s*</details>',role_page,jobs,flags=re.S)
assert n_roles == len(posted_dates)
careers_title = 'Careers at AiraSilicon'
careers_intro = 'Explore our graduate trainee role in silicon verification and openings in FPGA verification, post-silicon validation and embedded firmware.'
careers_nav = '<div class="actions"><a class="cta" href="#careers">View open roles ↓</a><a href="https://hiring.airasilicon.in/track">My applications ↗</a><a id="life" href="/life-at-airasilicon">Life at AiraSilicon →</a></div>'
careers_body = hero('Open positions',careers_title,careers_intro,careers_nav,photo='careers')+jobs
careers_body += split('Learning and support',
    item('masters-sponsorship','Proposed master’s sponsorship','See how full-time engineers could combine work with postgraduate study.')+
    item('shecare#learning','Professional development through SheCare','Explore course support for eligible women and the proposed additional study benefits.'))
page('careers',careers_title,careers_intro,careers_body+split('What to include','<p>Choose a hardware problem you can discuss publicly. Describe the symptom, the evidence you collected and how you verified your fix. Leave out proprietary designs and client data.</p>'+item('insights','Read our engineering articles','Explore the kinds of problems we work on.')))
contact=block('section',' id="contact"').replace("Let's Build & Validate Together.",'Project inquiries').replace('<form>','<form id="project"><p>Please leave confidential design files and proprietary specifications out of your first message.</p>')
contact_nav = '<div class="actions"><a class="cta" href="#project">Write an inquiry ↓</a><a href="#billing">Billing ↓</a><a href="/careers">Careers →</a></div>'
contact_intro = 'Reach the engineering team in Hyderabad, ask about billing or find T-Works. Send a project inquiry directly or prepare an email draft.'
page('contact','Contact AiraSilicon',contact_intro,hero('Contact','Contact AiraSilicon',contact_intro,contact_nav)+contact)
page('life-at-airasilicon','Life at AiraSilicon','Explore your first week at AiraSilicon, see how engineers investigate a board fault and learn about proposed master’s sponsorship.',block('article',' class="life-story"').replace('@workshop',stock_photo('workshop')),'careers')
page('womens-accommodation','Women’s Accommodation in Hyderabad','Learn about optional women’s accommodation in Hyderabad, including housing choices, rent subsidies, refundable deposit advances and relocation support.',Path('source/accommodation.tpl').read_text(),'careers')
page('shecare','SheCare Support for Women in Engineering','Discover how AiraSilicon’s SheCare programme supports eligible women through housing, relocation, health, professional learning and daily travel.',Path('source/shecare.tpl').read_text(),'careers')
for article in articles[3:]:
    publish_article(*article)
page('masters-sponsorship','Master’s Sponsorship for Working Engineers','Explore AiraSilicon’s proposed master’s sponsorship for full-time engineers, including tuition, study leave, mentoring and how to prepare.',Path('source/masters.tpl').read_text().replace('@workshop',stock_photo('workshop')),'careers')

site_date = datetime.now(ZoneInfo('Asia/Kolkata')).date()
history = Path('source/page-revisions.json')
previous = json.loads(history.read_text()) if history.exists() else {}
revisions = {}
for url, digest in page_hashes.items():
    old = previous.get(url, {})
    modified = old['lastmod'] if old.get('hash') == digest else site_date.isoformat()
    revisions[url] = {'hash': digest, 'lastmod': modified}
history.write_text(json.dumps(revisions, indent=2) + '\n')
entries = ''.join(f'<url><loc>{url}</loc><lastmod>{revisions[url]["lastmod"]}</lastmod></url>\n' for url in pages)
Path('sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+entries+'</urlset>\n')
Path('robots.txt').write_text(f'User-agent: *\nContent-Signal: search=yes, ai-train=no\nAllow: /\n\nSitemap: {base}sitemap.xml\n')

def markdown_links(items):
    return '\n'.join(f'- [{title}]({base}{slug}) — {desc}' for slug,title,desc,*_ in items)

example_guide = '\n'.join(f'- [{title}]({github}/{repo}) — {summary}' for repo,title,summary in examples)
guide = f"""# AiraSilicon

> {company}

## Company

- [Homepage]({base})
- [About AiraSilicon]({base}about)
- [AiraSilicon on GitHub]({github})
- [Engagement models]({base}solutions)
- [Contact the engineering team]({base}contact) or email [contact@airasilicon.in](mailto:contact@airasilicon.in).
- [Careers and current openings]({base}careers)

## [Engineering capabilities]({base}capabilities)

{markdown_links(services)}

## [Engineering insights]({base}insights)

{markdown_links(articles)}

## Runnable engineering examples

{example_guide}
"""
Path('llms.txt').write_text(guide)
Path('home.md').write_text(guide.replace('# AiraSilicon\n', '# AiraSilicon — Semiconductor and systems engineering\n'))
card = {
    'version':'1.0', 'protocolVersion':'2025-06-18',
    'serverInfo':{'name':'airasilicon','title':'AiraSilicon Engineering','version':'1.0.0'},
    'description':'Read public AiraSilicon engineering services, articles and contact information.',
    'transport':{'type':'streamable-http','endpoint':base+'api/mcp'},
    'capabilities':{'resources':{'subscribe':False,'listChanged':False}},
    'authentication':{'required':False},
    'resources':[{'uri':base+'llms.txt','name':'AiraSilicon public guide','mimeType':'text/markdown'}]
}
for path in (Path('.well-known/mcp/server-card.json'), Path('.well-known/mcp.json')):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(card,indent=2)+'\n')
