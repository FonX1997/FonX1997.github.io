"""Generate a buildless, bilingual academic website from publication metadata."""
import html
import hashlib
import json
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPERS = json.loads((ROOT/'data/publications.json').read_text())
PAPER_COUNT = len(PAPERS)
# These counts cover the first- and corresponding-author list only.
# Fundamental Research is listed separately from the SCI total in both CVs.
SCI_LEAD = [p for p in PAPERS if p['id'] != 'fr']
FIRST_COUNT = sum(p['role'] == 'first' for p in SCI_LEAD)
CORRESPONDING_COUNT = sum(p['role'] == 'corresponding' for p in SCI_LEAD)
Q1_COUNT = sum(p['quartile'] == 'Q1' for p in PAPERS)
TOP_COUNT = sum(p['top'] for p in PAPERS)
ESI_COUNT = sum(p['esi'] for p in PAPERS)
# Includes both coauthored papers recorded in data/coauthored_publications.json.
# Count each article only once, including during the transition from Early Access to print.
SCI_PAPER_COUNT = 24
PUBLICATION_SUMMARY_EN = f'{SCI_PAPER_COUNT} SCI-indexed journal articles published or accepted.'
PUBLICATION_SUMMARY_ZH = f'已发表及接收 SCI 期刊论文 {SCI_PAPER_COUNT} 篇。'
seal_data = base64.b64encode((ROOT/'assets/beihang-seal.jpg').read_bytes()).decode('ascii')
(ROOT/'assets/favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 451 451"><title>Beihang University</title><image width="451" height="451" href="data:image/jpeg;base64,'+seal_data+'"/></svg>\n')

def esc(value):
    return html.escape(str(value), quote=True)

def bi(en, zh, block=False):
    tag = 'div' if block else 'span'
    return f'<{tag} data-lang="en">{en}</{tag}><{tag} data-lang="zh">{zh}</{tag}>'

def link(url, text, external=False, **attrs):
    extra = ' target="_blank" rel="noopener noreferrer"' if external else ''
    extra += ''.join(f' {key.rstrip("_").replace("_", "-")}="{esc(value)}"' for key,value in attrs.items())
    return f'<a href="{esc(url)}"{extra}>{text}</a>'

def authors(paper, full=False):
    result = []
    records = paper['authors']
    shown = records if full or len(records) <= 6 else records[:4]
    for author in shown:
        name = esc(author['given']+' '+author['family'])
        if author['given']=='Feng' and author['family']=='Li':
            name = f'<strong>{name}</strong>'
            if paper['role']=='corresponding':
                name += '<sup>*</sup>'
        result.append(f'<span class="author">{name}</span>')
    return ', '.join(result) + (', et al.' if len(shown)<len(records) else '')

def bibtex(paper):
    names = ' and '.join(a['family']+', '+a['given'] for a in paper['authors'])
    fields = [('author', names), ('title', '{'+paper['title']+'}'), ('journal', paper['journal']), ('year', str(paper['year']))]
    for field in ('volume', 'number', 'pages'):
        if paper.get(field):
            fields.append((field, str(paper[field]).replace('-', '--') if field=='pages' else str(paper[field])))
    if paper.get('articleNumber') and paper['articleNumber'] != paper.get('pages'):
        fields.append(('eid' if paper.get('pages') else 'pages', paper['articleNumber']))
    if paper.get('doi'):
        fields.append(('doi', paper['doi']))
    if paper.get('url'):
        fields.append(('url', paper['url']))
    if paper['accepted']:
        fields.append(('note', 'Accepted for publication'))
    return '@article{Li'+str(paper['year'])+'_'+paper['id']+',\n'+',\n'.join(f'  {key:<7} = {{{value}}}' for key,value in fields)+'\n}\n'

for p in PAPERS:
    p['bibtex'] = bibtex(p)
    (ROOT/'assets/bibtex'/f'{p["id"]}.bib').write_text(p['bibtex'])
(ROOT/'assets/bibtex/Feng-Li-publications.bib').write_text('\n'.join(p['bibtex'] for p in PAPERS))
(ROOT/'assets/publications.js').write_text('window.PUBLICATIONS = '+json.dumps(PAPERS, ensure_ascii=False).replace('<', '\\u003c')+';\n')

def icon(name):
    paths = {
        "mail": '<rect x="2.5" y="5" width="19" height="14" rx="2"/><path d="m3.5 6.5 8.5 6 8.5-6"/>',
        "location": '<path d="M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.7"/>',
        "external": '<path d="M5 19 18 6M6 6h12v12"/>',
        "search": '<circle cx="10" cy="10" r="6.7"/><path d="m15 15 6 6"/>',
    }
    return (f'<svg class="icon icon-{name}" aria-hidden="true" width="16" height="16" '
            f'viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linejoin="round" stroke-linecap="round">{paths[name]}</svg>')

def publication(p):
    badges = ''
    if p['top']:
        badges += '<span class="badge top">'+bi('CAS Tier 1 · Top', '中科院一区 Top')+'</span>'
    if p.get('ccf'):
        badges += '<span class="badge">CCF-'+esc(p['ccf'])+'</span>'
    if p['esi']:
        badges += '<span class="badge cited">'+bi('ESI Highly Cited', 'ESI 高被引')+'</span>'
    if p['accepted']:
        badges += '<span class="badge accepted">'+bi('Accepted', '已录用')+'</span>'
    role = bi('Corresponding author', '通讯作者') if p['role']=='corresponding' else bi('First author', '第一作者')
    title = link(p['url'],esc(p['title']),True) if p.get('url') else esc(p['title'])
    journal = f'<i>{esc(p["journal"])}</i>'
    issue = f', {p["year"]}'
    if p.get('volume'):
        issue += ', '+esc(p['volume'])
    if p.get('number'):
        issue += f'({esc(p["number"])})'
    if p.get('articleNumber') and p.get('pages') and p['pages'] != p['articleNumber']:
        issue += ', Art. '+esc(p['articleNumber'])+', pp. '+esc(p['pages']).replace('-', '–')
    elif p.get('articleNumber'):
        issue += ': '+esc(p['articleNumber'])
    elif p.get('pages'):
        issue += (': ' if p.get('volume') else ', pp. ')+esc(p['pages']).replace('-', '–')
    issue += '.'
    doi_url = 'https://doi.org/'+p['doi'] if p.get('doi') else None
    if doi_url:
        paper_link = link(doi_url, 'DOI: '+esc(p['doi'])+icon('external'), True, class_='paper-button publication-doi')
    elif p.get('url'):
        paper_link = link(p['url'], bi('Paper','论文')+icon('external'), True, class_='paper-button')
    else:
        paper_link = ''
    cite = f'<button class="text-button" type="button" data-bibtex="{p["id"]}" aria-label="BibTeX — {esc(p["title"])}">BibTeX</button>'
    metrics = f'<span class="metrics">(JCR {p["quartile"]}, IF {p["impact"]:.1f})</span>'
    return f'''<article class="publication" id="paper-{p['id']}" data-year="{p['year']}" data-search="{esc(p['title']+' '+p['journal']+' '+p['role']+' '+' '.join(p['tags']))}">
      <span class="publication-year">{p['year']}</span>
      <div class="publication-detail">
        <h3>{title}</h3>
        <p class="authors">{authors(p,True)}</p>
        <p class="journal">{journal}{issue} {metrics}</p>
      </div>
      <div class="publication-meta"><span class="role">{role}</span>{badges}</div>
      <div class="publication-actions">{paper_link}{cite}</div>
    </article>'''

def section(en, zh, content, id='', extra='', level=2):
    return f'<section{(" id="+chr(34)+id+chr(34)) if id else ""}><div class="section-title"><h{level}>{bi(en,zh)}</h{level}>{extra}</div>{content}</section>'

def university_brand():
    return '''<div class="institution-brands" role="group" aria-label="所属单位 / Affiliated institutions">
        <img class="institution-logo" src="assets/beihang-hzii-logo.png" width="2745" height="416" alt="">
        <a class="institution-link university-brand" href="https://www.buaa.edu.cn/" target="_blank" rel="noopener noreferrer" aria-label="北京航空航天大学 / Beihang University"></a>
        <a class="institution-link institute-brand" href="https://hzii.buaa.edu.cn/" target="_blank" rel="noopener noreferrer" aria-label="北京航空航天大学杭州创新研究院 / Beihang University Hangzhou Innovation Institute"></a>
      </div>'''

def sidebar():
    return f'''<aside class="profile" aria-label="Researcher profile"><div class="profile-inner">
      <a class="portrait-link" href="index.html" aria-label="Feng Li homepage"><img class="portrait" src="assets/portrait.jpg" width="180" height="237" alt="Feng Li / 李峰"></a>
      <a class="profile-name" href="index.html">{bi('Feng Li <span class="alternate-name">李峰</span>','李峰 <span class="alternate-name">Feng Li</span>')}</a>
      <p class="profile-role">{bi('Assistant Research Fellow<span class="role-divider"> · </span><br> Postdoctoral Researcher','助理研究员（博士后）')}</p>
      <p class="profile-affiliation">{bi('Hangzhou Innovation Institute<span class="role-divider">,</span><br> Beihang University','<span class="unit-name">北京航空航天大学</span><span class="unit-name">杭州创新研究院</span>')}</p>
      <p class="location">{icon('location')} {bi('Hangzhou, China','中国 · 杭州')}</p>
      <div class="profile-links">
        {link('mailto:buaalf@buaa.edu.cn',icon('mail')+'buaalf@buaa.edu.cn')}
        {link('https://scholar.google.com.hk/citations?hl=zh-CN&user=TNCvefQAAAAJ&view_op=list_works&sortby=pubdate','<img class="scholar-icon" src="assets/google-scholar.png" width="16" height="16" alt="">'+bi('Google Scholar','谷歌学术')+icon('external'),True,class_='scholar-link')}
      </div>
    </div></aside>'''

def shell(page, content):
    title = {'home':'Feng Li | Beihang University', 'research':'Research | Feng Li', 'publications':'Publications | Feng Li'}[page]
    style_version = hashlib.sha256((ROOT/'assets/style.css').read_bytes()).hexdigest()[:10]
    script_version = hashlib.sha256((ROOT/'assets/main.js').read_bytes()).hexdigest()[:10]
    icon_version = hashlib.sha256((ROOT/'assets/favicon.svg').read_bytes()).hexdigest()[:10]
    publications_version = hashlib.sha256((ROOT/'assets/publications.js').read_bytes()).hexdigest()[:10]
    nav = ''.join(f'<a href="{filename}" data-nav="{name}"'+(' aria-current="page"' if name==page else '')+'>'+bi(en,zh)+'</a>' for name,filename,en,zh in [('home','index.html','Home','首页'),('research','research.html','Research','研究方向'),('publications','publications.html','Publications','学术论文')])
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="Feng Li (李峰), Assistant Research Fellow and Postdoctoral Researcher at Beihang University Hangzhou Innovation Institute. AI, intelligent control, and quantum precision sensing.">
<link rel="icon" href="assets/beihang-seal.jpg?v={icon_version}" type="image/jpeg" sizes="451x451"><link rel="icon" href="assets/favicon.svg?v={icon_version}" type="image/svg+xml" sizes="any"><link rel="stylesheet" href="assets/style.css?v={style_version}">
<script>try{{document.documentElement.lang=localStorage.getItem('feng-li-language')==='zh'?'zh':'en'}}catch{{}}</script>
<script defer src="assets/publications.js?v={publications_version}"></script><script defer src="assets/main.js?v={script_version}"></script>
<meta property="og:title" content="Feng Li | Beihang University"><meta property="og:description" content="Artificial intelligence, intelligent control, and quantum precision sensing."><meta property="og:type" content="website"><meta property="og:image" content="https://fonx1997.github.io/assets/portrait.jpg">
<link rel="canonical" href="https://fonx1997.github.io/{'' if page=='home' else page+'.html'}"></head>
<body data-page="{page}"><a class="skip-link" href="#main">{bi('Skip to content','跳转到正文')}</a>
<header class="site-header"><div class="header-inner">{university_brand()}<nav aria-label="Main navigation">{nav}<a href="index.html#service" data-nav="service">{bi('Service','学术服务')}</a></nav>
<div class="language-switch" role="group" aria-label="Website language"><button type="button" data-set-language="en" aria-label="Read in English">EN</button><button type="button" data-set-language="zh" aria-label="切换为中文">中文</button></div></div></header>
<div class="site-layout">{sidebar()}<div class="content-column">
<main id="main">{content}</main><footer><span>© 2026 Feng Li</span><span>{bi('Last updated: December 2026','更新于 2026 年 12 月')}</span></footer></div></div>
<dialog id="bibtex-dialog" aria-labelledby="bibtex-title"><div class="dialog-heading"><h2 id="bibtex-title">BibTeX</h2><button id="close-bibtex" class="close-button" type="button" aria-label="Close BibTeX">×</button></div><p id="bibtex-paper-title"></p><pre id="bibtex-code" tabindex="0"></pre><div class="dialog-actions"><a id="download-bibtex" download>Download .bib</a><button class="primary-button" id="copy-bibtex" type="button">{bi('Copy BibTeX','复制 BibTeX')}</button></div><p id="copy-status" class="copy-status" role="status" aria-live="polite"></p></dialog>
</body></html>'''

INTRO_EN = '''I am an Assistant Research Fellow and Postdoctoral Researcher at <strong>Beihang University Hangzhou Innovation Institute</strong>, working with Academician <strong>Jiancheng&nbsp;Fang</strong> and Prof. <strong>Jianli&nbsp;Li</strong>. I received my Ph.D. in Electronic Information from Beihang University in 2025, supervised by Prof. <strong>Zhuo&nbsp;Wang</strong>.'''
INTRO_ZH = '''我现任<strong>北京航空航天大学杭州创新研究院助理研究员（博士后）</strong>，合作导师为<strong>房建成院士、<wbr>李建利教授</strong>。2025 年获北京航空航天大学电子信息博士学位，博士生导师为<strong>王卓教授</strong>。'''
FOCUS_EN = '''My research connects <strong>artificial intelligence and intelligent control</strong> with <strong>atomic spin inertial sensing and quantum precision measurement</strong>. I develop physics-informed learning, reinforcement learning, adaptive dynamic programming, and digital-twin parallel control for system modeling, state estimation, and multiphysics disturbance compensation.'''
FOCUS_ZH = '''我的研究围绕<strong>人工智能与智能控制算法</strong>及其在<strong>原子自旋惯性测量、量子精密测量</strong>中的应用展开，重点研究物理约束深度学习、强化学习、自适应动态规划与数字孪生平行控制，开展系统建模、状态估计及多物理场耦合扰动补偿。'''
Q1_SUMMARY_EN = (f'All {PAPER_COUNT}' if Q1_COUNT == PAPER_COUNT else f'{Q1_COUNT} of the {PAPER_COUNT}')
Q1_SUMMARY_ZH = ('均' if Q1_COUNT == PAPER_COUNT else f'中有 {Q1_COUNT} 篇')
ABOUT_PUBLICATION_SUMMARY_EN = f'''Of my <strong>{SCI_PAPER_COUNT}</strong> published or accepted SCI-indexed articles, I am first author on <strong>{FIRST_COUNT}</strong> and corresponding author on <strong>{CORRESPONDING_COUNT}</strong>. I also published a first-author article in <i>Fundamental Research</i>. <strong>{Q1_SUMMARY_EN}</strong> first- or corresponding-author articles have been published or accepted in journals ranked <strong>JCR Q1</strong> in at least one category. These include <strong>{TOP_COUNT}</strong> papers in CAS Tier 1 Top journals and <strong>{ESI_COUNT}</strong> ESI Highly Cited Paper.'''
ABOUT_PUBLICATION_SUMMARY_ZH = f'''已发表及接收 SCI 期刊论文 <strong>{SCI_PAPER_COUNT} 篇</strong>，其中第一作者 <strong>{FIRST_COUNT} 篇</strong>、通讯作者 <strong>{CORRESPONDING_COUNT} 篇</strong>。另以第一作者在 <i>Fundamental Research</i> 发表论文 1 篇。按期刊最高学科分区统计，上述 <strong>{PAPER_COUNT} 篇</strong>第一或通讯作者论文{Q1_SUMMARY_ZH}为 <strong>JCR Q1</strong>，含中科院一区 Top 期刊论文 <strong>{TOP_COUNT} 篇</strong>、ESI 高被引论文 <strong>{ESI_COUNT} 篇</strong>。'''

about = bi(f'<p>{INTRO_EN}</p><p>{FOCUS_EN}</p><p>{ABOUT_PUBLICATION_SUMMARY_EN}</p>',
           f'<p>{INTRO_ZH}</p><p>{FOCUS_ZH}</p><p>{ABOUT_PUBLICATION_SUMMARY_ZH}</p>',True)
home = section('About me','学术简介',about,id='about',level=1)
home_directions = '<ul class="home-directions">'+''.join('<li>'+bi(en,zh)+'</li>' for en,zh in [('AI & intelligent control','人工智能与智能控制'),('Atomic spin inertial sensing','原子自旋惯性测量'),('Quantum precision measurement','量子精密测量')])+'</ul>'
home += section('Research areas','研究方向',home_directions,id='research-areas')
selected_order = ('scis', 'tsmcs', 'tfs', 'tim', 'asc')
selected_by_id = {p['id']: p for p in PAPERS if p['selected']}
selected = ''.join(publication(selected_by_id[paper_id]) for paper_id in selected_order)
home += section('Selected publications','代表性论文',selected, id='selected', extra=link('publications.html',bi('View all →','全部论文 →'),aria_label='View all publications / 全部论文'))

education = '''<ol class="timeline">
<li><span class="timeline-date">2026.01 — '''+bi('present','至今')+'''</span><div><h3>'''+bi('Beihang University Hangzhou Innovation Institute','北京航空航天大学杭州创新研究院')+'''</h3><p>'''+bi('Assistant Research Fellow · Postdoctoral Researcher','助理研究员（博士后）')+'''</p></div></li>
<li><span class="timeline-date">2020.09 — 2025.11</span><div><h3>'''+bi('Beihang University','北京航空航天大学')+'''</h3><p>'''+bi('Ph.D. in Electronic Information','电子信息 · 工学博士')+'''</p></div></li>
<li><span class="timeline-date">2016.09 — 2020.07</span><div><h3>'''+bi('Shandong University of Science and Technology','山东科技大学')+'''</h3><p>'''+bi('B.Eng. in Measurement and Control Technology and Instrumentation','测控技术与仪器 · 工学学士')+'</p></div></li></ol>'
home += section('Education & appointments','教育及工作经历',education,id='education')

honors = '''<ol class="timeline">
<li><span class="timeline-date">2026.11</span><div><h3>'''+bi('Best Peer Reviewer','最佳审稿人奖')+'''</h3><p>'''+bi('3rd International Symposium on AI and Cybersecurity (IEEE ISAICS 2026)','2026 年 IEEE 第三届人工智能与网络安全国际会议（IEEE ISAICS 2026）')+'''</p></div></li>
<li><span class="timeline-date">2026.11</span><div><h3>'''+bi('Best Track Organization Award','最佳分论坛组织奖')+'''</h3><p>'''+bi('3rd International Symposium on AI and Cybersecurity (IEEE ISAICS 2026)','2026 年 IEEE 第三届人工智能与网络安全国际会议（IEEE ISAICS 2026）')+'''</p></div></li></ol>'''
home += section('Honors & awards','荣誉与奖励',honors,id='honors')

# Keep activities under short bilingual labels so the journals stay easy to scan.
def service_row(en, zh, content):
    return f'<div><dt>{bi(en,zh)}</dt><dd>{content}</dd></div>'

service = '<dl class="service-list">'
service += service_row('Editorial board', '编委', '<i>International Journal of Intelligent Control and Systems</i> (IJICS)')
service += service_row('Youth editorial boards', '青年编委',
                       '<i>Advanced Information and Communication</i> (AIC)<br>'
                       '<i>Embodied and Biomimetic Intelligence</i> (EBI)')
service += service_row('Track co-chair', '分论坛主席', bi(
    '2026 IEEE 3rd International Symposium on AI and Cybersecurity (IEEE ISAICS 2026)',
    '2026 年 IEEE 第三届人工智能与网络安全国际会议（IEEE ISAICS 2026）'))
service += service_row('Memberships', '学会任职', bi(
    'Member, Chinese Association of Automation<br>Committee Member, CAA Technical Committee on Adaptive Dynamic Programming and Reinforcement Learning (TC-ADPRL)',
    '中国自动化学会会员<br>中国自动化学会自适应动态规划与强化学习（ADPRL）专业委员会委员'))
service += service_row('Journal reviewer', '期刊审稿', bi(
    '<i>IEEE Transactions on Industrial Informatics</i> (IEEE TII), <i>IEEE Transactions on Instrumentation and Measurement</i> (IEEE TIM), <i>IEEE Transactions on Aerospace and Electronic Systems</i> (IEEE TAES), and <i>ISA Transactions</i>',
    '<i>IEEE Transactions on Industrial Informatics</i>（IEEE TII）、<i>IEEE Transactions on Instrumentation and Measurement</i>（IEEE TIM）、<i>IEEE Transactions on Aerospace and Electronic Systems</i>（IEEE TAES）、<i>ISA Transactions</i>'))
service += service_row('Conference reviewer', '会议审稿', bi('IEEE ISAICS, CCC, IACOP', 'IEEE ISAICS、CCC、IACOP'))
service += '</dl>'
home += section('Academic service','学术服务',service,id='service')
(ROOT/'index.html').write_text(shell('home',home))

research = '<h1>'+bi('Learning, control & quantum sensing','人工智能、控制与量子传感')+'</h1><p class="page-intro">'+bi('Bringing physical models and learning algorithms together to understand and control precision sensing systems.','融合物理模型与学习算法，理解并控制精密测量系统。')+'</p>'
directions = [
('01','Artificial intelligence & intelligent control','人工智能与智能控制',
 'Physics-informed deep learning, reinforcement learning, adaptive dynamic programming, temporal neural networks, and neuro-fuzzy methods for system modeling, state estimation, and control under uncertainty.',
 '研究物理约束深度学习、强化学习、自适应动态规划、时序神经网络和神经模糊方法，面向不确定系统开展建模、状态估计与智能控制。',
 ['Physics-informed learning','Reinforcement learning','Adaptive dynamic programming'],['tfs','tim','tsmcs']),
('02','Digital twins & parallel control','数字孪生与平行控制',
 'Spatial and temporal digital twins connect physical knowledge with data-driven dynamics. Physics-informed neural networks and Transformers support parallel stabilization of local electron spin polarization in optically pumped hybrid spin ensembles.',
 '结合物理知识与数据驱动动力学构建空间、时间数字孪生，利用物理信息神经网络与 Transformer，研究光抽运混合自旋系综中局域电子自旋极化的平行稳定控制。',
 ['Parallel control','Digital twin','PINN','Transformer'],['scis','cep']),
('03','Atomic spin inertial sensing & quantum measurement','原子自旋惯性测量与量子精密测量',
 'Spin dynamics, electron spin polarization, magnetic-noise direction estimation, and coupled magnetic, optical, and thermal disturbances. Learning-assisted inference and calibration improve understanding and stability of atomic sensing systems.',
 '围绕自旋动力学、电子自旋极化、磁噪声方向估计及磁、光、热耦合扰动，研究学习辅助的在线反演、系统校准与协同补偿，提升原子传感系统的稳定性。',
 ['Spin dynamics','Uncertainty-aware inference','Calibration'],['fr','measurement','iscience'])]
for number,en,zh,desc_en,desc_zh,keywords,ids in directions:
    related = ''.join('<li>'+link('publications.html#paper-'+p['id'],esc(p['title']))+'</li>' for id in ids for p in PAPERS if p['id']==id)
    research += f'<section class="research-direction"><span class="direction-number" aria-hidden="true">{number}</span><div><h2>{bi(en,zh)}</h2><p>{bi(desc_en,desc_zh)}</p><div class="research-keywords">'+''.join('<span>'+esc(k)+'</span>' for k in keywords)+'</div><p class="related-label">'+bi('Related work','相关论文')+'</p><ul class="related-work">'+related+'</ul></div></section>'
projects = [
('NSFC Young Scientists Fund (Category C)','国家自然科学基金青年科学基金项目（C 类）','Principal Investigator','主持',
 'Physics-Constrained Deep-Learning Compensation of Multiphysics Coupled Disturbances in Atomic Spin Inertial Measurement. Grant No. 62603043; CNY 300,000.',
 '基于物理约束深度学习的原子自旋惯性测量多物理场耦合扰动补偿研究。项目编号 62603043，资助经费 30 万元。'),
('2026 Hangzhou Soft Science Research Program','2026 年度杭州市软科学研究项目','Principal Investigator · General Project','主持 · 一般项目',
 'Research on Innovation Mechanisms for AI Application Scenarios in Hangzhou.', '面向“人工智能+”的杭州场景应用创新机制研究。'),
('STI 2030 Major Project: Quantum Communication and Quantum Computing','科技创新 2030“量子通信与量子计算机”重大项目','Participant · Prototype lead','参与 · 样机负责人',
 'Ultrahigh-sensitivity atomic spin inertial measurement and high-precision atomic gyroscope prototypes; system identification and closed-loop electron-spin control under multiphysics disturbances.',
 '超高灵敏原子自旋惯性测量装置与高精度原子陀螺仪原理验证样机；承担系统辨识、多物理场扰动下电子自旋闭环控制及指标攻关。'),
('National Key R&D Program of China','国家重点研发计划','Participant · Prototype lead','参与 · 样机负责人',
 'High-precision atomic spin gyroscope technology; active magnetic compensation, vapor-cell temperature control, automated testing, and embedded electronics.',
 '高精度原子自旋陀螺仪技术；承担主动磁场补偿、气室温度控制、自动化测试软件、嵌入式电路及指标攻关。')]
project_html = ''.join('<article class="project"><p class="role">'+bi(role_en,role_zh)+'</p><h3>'+bi(en,zh)+'</h3><p>'+bi(desc_en,desc_zh)+'</p></article>' for en,zh,role_en,role_zh,desc_en,desc_zh in projects)
research += section('Research projects','科研项目',project_html,id='projects')
(ROOT/'research.html').write_text(shell('research',research))

pubpage = '<h1>'+bi('Research publications','主要论著')+'</h1>'
pubpage += '<p class="page-intro">'+bi(
    f'{PUBLICATION_SUMMARY_EN} The {PAPER_COUNT} first- or corresponding-author papers below include {len(SCI_LEAD)} SCI-indexed articles and one in <i>Fundamental Research</i>.',
    f'{PUBLICATION_SUMMARY_ZH} 下列 {PAPER_COUNT} 篇第一或通讯作者论文中，{len(SCI_LEAD)} 篇由 SCI 期刊发表或录用，另 1 篇发表于 <i>Fundamental Research</i>。')+'</p>'
pubpage += '<div class="publication-summary">'+bi(
    f'{Q1_COUNT} JCR Q1 papers', f'JCR Q1 论文 {Q1_COUNT} 篇')+bi(
    f'{TOP_COUNT} CAS Tier 1 Top papers', f'中科院一区 Top 论文 {TOP_COUNT} 篇')+bi(
    f'{ESI_COUNT} ESI Highly Cited Paper', f'ESI 高被引论文 {ESI_COUNT} 篇')+'</div>'
pubpage += '<p class="page-intro metric-note">'+bi(
    'Impact factors and quartiles reflect the latest JCR at first online publication, or at acceptance for papers not yet online. For journals in multiple categories, the highest quartile is shown.',
    '影响因子与分区以论文首次在线发表时的最新版 JCR 为准，尚未上线的论文暂按录用时的 JCR 列示。期刊涉及多个学科时，取最高分区。')+'</p>'
pubpage += '<div class="publication-toolbar"><label class="search-label">'+icon('search')+'<span class="visually-hidden">'+bi('Search publications','检索论文')+'</span><input type="search" id="publication-search" placeholder="Search papers…" autocomplete="off"></label><label class="year-label"><span class="visually-hidden">'+bi('Publication year','发表年份')+'</span><select id="publication-year"><option value="all">All years / 全部年份</option>'+''.join(f'<option value="{year}">{year}</option>' for year in sorted({p['year'] for p in PAPERS},reverse=True))+'</select></label></div>'
pubpage += f'<div class="publication-list-info"><span id="publication-count" role="status">{PAPER_COUNT} papers</span>'+link('assets/bibtex/Feng-Li-publications.bib',bi('Download all BibTeX ↓','下载全部 BibTeX ↓'),download='Feng-Li-publications.bib')+'</div>'
pubpage += '<div id="publication-list">'+''.join(publication(p) for p in PAPERS)+'</div><p id="no-results" hidden>'+bi('No matching papers. Try another term or year.','没有匹配的论文，请尝试其他关键词或年份。')+'</p>'
(ROOT/'publications.html').write_text(shell('publications',pubpage))
print(f'Built three bilingual pages and {PAPER_COUNT+1} BibTeX files from {PAPER_COUNT} publication records.')
