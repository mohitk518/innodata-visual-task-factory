import os
import copy
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
M=1000000
INK=RGBColor(0x0F,0x10,0x16); BLUE=RGBColor(0x1F,0x6F,0xB5); ORG=RGBColor(0xD9,0x82,0x2B); GREY=RGBColor(0x55,0x5F,0x6A); CARD=RGBColor(0xF3,0xF5,0xF8)
HF="League Spartan Medium"; BF="League Spartan"
p=Presentation(os.environ.get('IDEA_TEMPLATE','template.pptx')); S=list(p.slides)

def drop(slide, ids):
    for sh in list(slide.shapes):
        if sh.shape_id in ids: sh._element.getparent().remove(sh._element)

def tb(slide,x,y,w,h,paras,anchor=MSO_ANCHOR.TOP,fill=None,line=None,align=None,margin=0.06):
    shp=slide.shapes.add_textbox(Emu(int(x*M)),Emu(int(y*M)),Emu(int(w*M)),Emu(int(h*M)))
    if fill is not None or line is not None:
        shp.fill.solid() if fill is not None else None
        if fill is not None: shp.fill.fore_color.rgb=fill
        if line is not None: shp.line.color.rgb=line; shp.line.width=Pt(1.25)
    tf=shp.text_frame; tf.word_wrap=True; tf.vertical_anchor=anchor
    for a in ('margin_left','margin_right','margin_top','margin_bottom'): setattr(tf,a,Emu(int(margin*M)))
    first=True
    for item in paras:
        text,size=item[0],item[1]; opt=item[2] if len(item)>2 else {}
        para=tf.paragraphs[0] if first else tf.add_paragraph(); first=False
        r=para.add_run(); r.text=text; f=r.font; f.size=Pt(size); f.bold=opt.get('bold',False)
        f.name=opt.get('font',HF if opt.get('head') else BF); f.color.rgb=opt.get('color',INK)
        if align or opt.get('align'): para.alignment=opt.get('align',align)
        para.space_before=Pt(opt.get('before',0)); para.line_spacing=opt.get('ls',1.05)
    return shp

def link(shape,url):
    for para in shape.text_frame.paragraphs:
        for r in para.runs: r.hyperlink.address=url

def heading(slide,text,y=0.70):
    return tb(slide,0.31,y,8.5,0.5,[(text,18,{'head':True})])

def pic(slide,path,x,y,w=None,h=None):
    kw={}
    if w: kw['width']=Emu(int(w*M))
    if h: kw['height']=Emu(int(h*M))
    return slide.shapes.add_picture(path,Emu(int(x*M)),Emu(int(y*M)),**kw)

def box(slide,x,y,w,h,fill=CARD,line=BLUE,shape=MSO_SHAPE.ROUNDED_RECTANGLE):
    s=slide.shapes.add_shape(shape,Emu(int(x*M)),Emu(int(y*M)),Emu(int(w*M)),Emu(int(h*M)))
    s.fill.solid(); s.fill.fore_color.rgb=fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb=line; s.line.width=Pt(1.25)
    s.shadow.inherit=False
    if shape==MSO_SHAPE.ROUNDED_RECTANGLE: s.adjustments[0]=0.08
    return s

def arrow(slide,x,y,w,h,kind=MSO_SHAPE.RIGHT_ARROW):
    s=slide.shapes.add_shape(kind,Emu(int(x*M)),Emu(int(y*M)),Emu(int(w*M)),Emu(int(h*M)))
    s.fill.solid(); s.fill.fore_color.rgb=ORG; s.line.fill.background(); s.shadow.inherit=False; return s

def card(slide,x,y,w,h,title,body,tsize=13,bsize=11.5):
    box(slide,x,y,w,h)
    tb(slide,x+0.05,y+0.04,w-0.1,h-0.08,[(title,tsize,{'head':True,'color':BLUE}),(body,bsize,{'before':3})],anchor=MSO_ANCHOR.MIDDLE)

# ---- slide 1
s=S[0]
for sh in s.shapes:
    if sh.shape_id in (56,59,57):
        sh.width=Emu(int(6.0*M))
def settext(sh,label,val,size=16,vsize=None):
    tf=sh.text_frame; para=tf.paragraphs[0]
    for r in list(para.runs)[1:]: r._r.getparent().remove(r._r)
    r0=para.runs[0]; r0.text=label+" "; r0.font.size=Pt(size)
    r=para.add_run(); r=copy.deepcopy(r0._r); para._p.append(r); 
    from pptx.text.text import _Run
    rr=_Run(r,para); rr.text=val; rr.font.bold=True; rr.font.size=Pt(vsize or size)
for sh in s.shapes:
    if sh.shape_id==56: sh.top=Emu(int(2.95*M)); settext(sh,"Team Name :","IsoFactory")
    if sh.shape_id==59:
        sh.top=Emu(int(3.4*M)); settext(sh,"Team Leader Name :","Mohit Katara")
        _m=copy.deepcopy(sh._element); _m.nvSpPr.cNvPr.set('id','200'); _m.nvSpPr.cNvPr.set('name','Team Member')
        s.shapes._spTree.append(_m)
    if sh.shape_id==57:
        sh.top=Emu(int(4.3*M)); sh.height=Emu(int(0.62*M)); settext(sh,"Problem Statement :","Can a model read which valves isolate what? No trusted test checks this on diagrams.",12.5,12.5)
for sh in s.shapes:
    if sh.shape_id==200: sh.top=Emu(int(3.85*M)); settext(sh,"Team Member :","Naman Singh Kushwaha")
pic(s,'classic.png',6.5,3.05,w=2.4)
tb(s,6.4,4.74,2.7,0.25,[("Q: flow C-337 to D-380? Verified: yes",9.5,{'color':GREY})],margin=0.02)

# ---- slide 2 Brief
s=S[1]; drop(s,{65,67}); heading(s,"Brief about the Idea")
tb(s,0.31,1.2,8.5,0.7,[("We generate diagram questions whose answers are re-derived from the pixels, so a model's score can be trusted.",16,{'head':True,'color':BLUE})])
bul=["What: three domains (P&ID, single-line, relay ladder); questions about what isolates what; 11 P&ID families","Twin = same picture, opposite legend, so the answer flips. Mutation test = we edit the picture and the checker must notice. Two independent P&ID checkers","How right: checker A 1076/1076, checker B 1074/1076 on unseen seed 101000; demo 25/25 (same author, public legend)","One command, no API key. Coding assistant: Claude (Anthropic)"]
tb(s,0.31,2.0,4.9,2.9,[("• "+b,11.5,{'before':6}) for b in bul])
for i,(n,l) in enumerate([("1131 + 1346 + 90","tasks, pixel verifier = key (3 domains)"),("176 + 2792 + 1260","pixel-edit mutation checks (3 domains)"),("0.407","real Gemini run; blind 0.472, reported as is")]):
    y=2.0+i*0.97; box(s,5.5,y,3.3,0.88)
    tb(s,5.5,y,3.3,0.88,[(n,22,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER}),(l,11,{'color':GREY,'align':PP_ALIGN.CENTER})],anchor=MSO_ANCHOR.MIDDLE)

# ---- slide 3 Opportunity
s=S[2]; drop(s,{73}); heading(s,"Opportunity")
tb(s,0.31,1.2,8.5,0.85,[("Valve state, check-valve direction and the legend change the answer, and every key is re-derived from the pixels. Earlier work we read asks topology questions on a stateless graph.",15,{'head':True,'color':BLUE})])
for x,ttl,items in [(0.31,"Who would use it",["Model teams: test whether a model really reads valve state and legend","Benchmark builders: reuse the generator and the independent checkers"]),(4.66,"Why they would",["Pixel-checked keys: every answer is re-derived from the picture","Twins show who reads the picture: small model gave the same answer to both twins on 90-100% of pairs"])]:
    box(s,x,2.15,4.15,1.5)
    tb(s,x,2.15,4.15,1.5,[(ttl,13,{'head':True,'color':BLUE})]+[("• "+i_,11.5,{'before':4}) for i_ in items],anchor=MSO_ANCHOR.MIDDLE,margin=0.12)
for i,(h,t_) in enumerate([("Unlimited seeded diagrams","P&ID and single-line, 3 palettes"),("Checked answer key","1131 + 1346 tasks, mutation-tested"),("Twins","same picture, opposite legend; scored as a pair")]):
    x=0.31+i*2.89; box(s,x,3.8,2.72,0.8,fill=CARD,line=None)
    tb(s,x,3.8,2.72,0.8,[(h,12,{'head':True,'color':ORG}),(t_,10.5,{'color':INK})],anchor=MSO_ANCHOR.MIDDLE,margin=0.12)
tb(s,0.31,4.72,8.5,0.25,[("Prior work read in full text where available (docs/ORIGINALITY_RESEARCH.md). No \u201cfirst benchmark\u201d claim.",9.5,{'color':GREY})],margin=0.02)

# ---- slide 4 Features
s=S[3]; drop(s,{80}); heading(s,"List of features offered by the solution")
TW=2.72; gap=0.17; x0=0.31; y1=1.15; h1=3.45
TX=[x0+k*(TW+gap) for k in range(3)]
for k in range(3): box(s,TX[k],y1,TW,h1)
x=TX[0]
pic(s,'classic.png',x+0.1,y1+0.08,w=2.52); pic(s,'blueprint.png',x+0.1,y1+1.95,w=1.24); pic(s,'warm.png',x+1.38,y1+1.95,w=1.24)
tb(s,x,y1+2.7,TW,0.75,[("3 visual styles",13,{'head':True,'color':BLUE}),("classic, blueprint, warm; one drawing standard",10.5,{'before':2})])
x=TX[1]
pic(s,'classic.png',x+0.41,y1+0.06,w=1.9); pic(s,'twin.png',x+0.41,y1+1.46,w=1.9)
tb(s,x,y1+2.86,TW,0.55,[("One-symbol twins: one valve differs, the answer flips",11,{'head':True,'color':BLUE})])
x=TX[2]
pic(s,'classic.png',x+0.1,y1+0.08,w=2.52)
tb(s,x,y1+1.95,TW,1.5,[("Legend-flip twins",13,{'head':True,'color':BLUE}),("same image, opposite legend (hollow = CLOSED)",10.5,{'before':2})])
tb(s,0.31,4.7,8.5,0.3,[("11 question families  |  1131/1131 answers re-derived from pixels  |  3 modes: image, blind, step-by-step",11.5,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER})],margin=0.02)

# ---- slide 5 Flow
s=S[4]; drop(s,{87}); heading(s,"Process flow diagram or Use-case diagram")
steps=[("1 Generate","seeded plant graph"),("2 Render","pixels, twins"),("3 Ask","balanced questions"),("4 Solve","graph answer"),("5 Verify","pixels + question only"),("6 Evaluate","any model, image and blind"),("7 Report","CIs, twins, misreadings")]
bw,bh,ag=1.78,1.0,0.5
for i in range(4):
    x=0.31+i*(bw+ag); card(s,x,1.45,bw,bh,steps[i][0],steps[i][1],13,11)
    if i<3: arrow(s,x+bw+0.08,1.8,ag-0.16,0.3)
arrow(s,0.31+3*(bw+ag)+bw/2-0.15,2.55,0.3,0.4,MSO_SHAPE.DOWN_ARROW)
for j,i in enumerate([4,5,6]):
    x=0.31+(3-j)*(bw+ag); card(s,x,3.0,bw,bh,steps[i][0],steps[i][1],13,11)
    if j<2: arrow(s,x-ag+0.08,3.35,ag-0.16,0.3,MSO_SHAPE.LEFT_ARROW)
tb(s,0.31,4.2,8.5,0.7,[("Use case: a model team runs the harness on the task package and reads the report. Deterministic from the seed; no manual fixes. Demo: sh scripts/demo.sh",12,{'color':GREY})])

# ---- slide 6 Wireframes
s=S[5]; drop(s,{94}); heading(s,"Wireframes/Mock diagrams of the proposed solution (optional)")
pic(s,'classic.png',0.31,1.25,w=4.15)
tb(s,0.31,4.2,4.15,0.3,[("Task image (PNG), samples/v2 plant 02000",11,{'bold':True})],margin=0.02)
card(s,4.7,1.25,4.15,1.55,"Task card (real task 02000-07)","Legend text (“hollow = OPEN, solid red = CLOSED”, …), then: With every valve in the position shown, can fluid flow from C-337 to D-380? Reply with JSON only: yes / no.",12,10.5)
card(s,4.7,2.9,4.15,0.62,"Verified answer: yes","graph solver and pixel checker agree",12,10.5)
card(s,4.7,3.62,4.15,0.62,"Twin: one valve changed, answer: no","same question, same legend; scored as a pair",12,10.5)
tb(s,0.31,4.6,8.5,0.35,[("No web UI: the product is the generator, harness and reports. The human-check form is a single HTML page.",11,{'color':GREY})],margin=0.02)

# ---- slide 7 Architecture
s=S[6]; drop(s,{101}); heading(s,"Architecture diagram of the proposed solution")
cols=[("Factory","spec.py (drawing standard), generator, render, questions, solver, pipeline","1131 + 1346 + 90 tasks"),("Independent check","verify_raster.py: SciPy pixel analysis + Tesseract OCR. Never reads the graph, metadata or gold answer","A 1076/1076 (seed 101000)"),("Evaluation","evaluate.py (Anthropic / OpenAI / Gemini adapters), scoring, analysis: CIs, twins, misreading attribution","238 tasks, macro 0.407")]
for i,(t_,b_,n_) in enumerate(cols):
    x=0.31+i*2.95; card(s,x,1.4,2.5,1.85,t_,b_,14,11)
    box(s,x,3.3,2.5,0.5,fill=CARD,line=None)
    tb(s,x,3.3,2.5,0.5,[(n_,13,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER})],anchor=MSO_ANCHOR.MIDDLE)
    if i<2: arrow(s,x+2.55,2.2,0.35,0.3)
tb(s,0.31,4.05,8.5,0.9,[("Second checker: isofactory/verify_b.py (B 1074/1076). Tools: mutation_sweep, leakage_baseline, revalidate, human_check, make_gallery.   Tests: 57 pass, 2 skipped.",12,{}),("Repo layout: docs/TECHNICAL_ARCHITECTURE.md",11,{'color':GREY,'before':4})])

# ---- slide 8 Technologies
s=S[7]; drop(s,{108}); heading(s,"Technologies to be used in the solution")
rows=[("Language","Python 3"),("Rendering","Pillow"),("Verifier","NumPy, SciPy, Tesseract OCR"),("Model access","stdlib urllib; keys from environment only"),("Evaluated model","Gemini 3.5 flash-lite (free tier)"),("Coding assistant","Claude (Anthropic)"),("Tests","pytest: 57 pass, 2 skipped (CI)"),("Packaging","Dockerfile; GitHub Actions: Docker build, fresh clone, tests")]
for i,(a,b) in enumerate(rows):
    y=1.2+i*0.46; box(s,0.31,y,2.2,0.40,fill=CARD,line=None); tb(s,0.31,y,2.2,0.40,[(a,13,{'head':True,'color':BLUE})],anchor=MSO_ANCHOR.MIDDLE,margin=0.12)
    tb(s,2.7,y,6.0,0.40,[(b,13.5,{})],anchor=MSO_ANCHOR.MIDDLE)

# ---- slide 9 Cost
s=S[8]; drop(s,{115}); heading(s,"Estimated implementation cost (optional)")
for i,(n,l) in enumerate([("$0","spent on model APIs: Gemini free tier only"),("~12 min","to generate and verify 100 diagrams (1131 tasks) on a 2-core CPU (696 s measured)"),("~30 min","for one 238-task model run at 10 requests/minute")]):
    x=0.31+i*2.95; box(s,x,1.4,2.7,1.9)
    tb(s,x,1.4,2.7,1.9,[(n,26,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER}),(l,11.5,{'align':PP_ALIGN.CENTER,'before':4})],anchor=MSO_ANCHOR.MIDDLE)
tb(s,0.31,3.55,8.5,1.2,[("Paid-API cost per run was not measured (free tier only). Free-tier quotas capped the stronger-model runs: flash-lite 500 requests/day, gemini-3.5-flash about 20/day.",12.5,{})])

# ---- slide 10 requirements + demo
s=S[9]; drop(s,{122}); heading(s,"Add as per the requirements of the hackathon:")
REPO="https://github.com/mohitk518/innodata-visual-task-factory"; VID="https://drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view"
rows=[("Runnable source code","github.com/mohitk518/innodata-visual-task-factory","public; sh scripts/demo.sh: 25/25 agree; CI builds Docker"),
("Sample task packages","samples/v1 740 tasks; samples/v2 1131 P&ID;","1346 single-line; 90 ladder"),
("Validation test logs","docs/VALIDATION.md: seed 101000, checker A 1076/1076, B 1074/1076;","mutation 176 / 2792 / 1260; human check 1 person, 10/28, not a validation"),
("Technical documentation","README, docs/TECHNICAL_EXPLANATION.md;","more proof: deck/Appendix_evidence.pdf in the repo"),
("Live working prototype demonstration","Video 1 min 20 s, Mohit's own voice and face:","drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view")]
for i,(a_,b_,c_) in enumerate(rows):
    y=1.2+i*0.66; box(s,0.31,y,5.0,0.6,fill=CARD,line=None)
    sh_=tb(s,0.31,y,5.0,0.6,[(a_,11,{'head':True,'color':BLUE}),(b_,9.5,{'color':INK}),(c_,9.5,{'color':INK})],anchor=MSO_ANCHOR.MIDDLE,margin=0.1)
    if i==0: link(sh_,REPO)
    if i==4: link(sh_,VID)
pic(s,'report_crop.png',5.6,1.2,h=2.45)
tb(s,5.5,3.72,3.4,0.9,[("Real run, report as generated: Gemini flash-lite, 238 tasks, macro 0.407, blind 0.472. Twins: both correct 0.0 on all four twin types.",9.5,{'color':GREY}),("Demo (no key): verifier 25/25, always-yes 10/25, random 9/25.",9.5,{'color':GREY,'before':3})],margin=0.02)
tb(s,0.31,4.66,8.5,0.3,[("Limits: one small model, one-person human check (10/28), synthetic only. Coding assistant: Claude (Anthropic).",10,{'bold':True,'color':ORG})],margin=0.02)

# ---- slide 11 thank you
s=S[10]
sh_=tb(s,0.31,4.5,8.5,0.4,[("github.com/mohitk518/innodata-visual-task-factory",14,{'color':RGBColor(255,255,255)})],margin=0.02)
link(sh_,REPO)
for r_ in sh_.text_frame.paragraphs[0].runs: r_.font.color.rgb=RGBColor(255,255,255)

# ---- appendix slides (after closing)
bg=S[1].shapes[0]  # picture shape on slide 2 (white page with header band)
import io
blob=bg.image.blob
layout=S[1].slide_layout
def new_slide():
    ns=p.slides.add_slide(layout)
    for ph in list(ns.placeholders): ph._element.getparent().remove(ph._element)
    ns.shapes.add_picture(io.BytesIO(blob),Emu(-6150),Emu(0),Emu(9144003),Emu(5143493))
    return ns
j_=new_slide(); heading(j_,"60-second summary for judges")
rows=[("What","draws diagrams, asks isolation questions, checks every answer from the pixels"),
("Domains","P&ID, electrical single-line, relay ladder"),
("Working","one command, no key; CI green; 57 tests"),
("Accuracy","key = pixel verifier on 1131 + 1346 + 90 tasks; mutation checks 176 + 2792 + 1260; unseen seeds: checker B 1053/1054 and 1074/1076, main A 1051/1054 and 1076/1076"),
("Variation","3 palettes, seeded, twins"),
("New","legend-flip twins, mutation-tested, two checkers"),
("Impact","model evaluation, drawing-reading practice; not a safety tool"),
("Limits","synthetic; flash-lite only (0.407); human check 10/28, one person")]
tb(j_,0.31,1.2,5.2,3.8,[(("%s: "%a)+b,12,{'before':6}) for a,b in rows])
pic(j_,'vf90.png',5.6,1.3,w=3.3)
tb(j_,5.6,3.0,3.3,0.8,[("Frame from an earlier screen recording (final video: Mohit, 1 min 20 s, link in README)",9.5,{'color':GREY})],margin=0.02)
v_=new_slide(); heading(v_,"Demo video: 1 min 20 s, Mohit's own voice and face")
for k,(im,lab) in enumerate([('vf90.png','twin images'),('vf118.png','mutation test'),('vf165.png','saved model results')]):
    pic(v_,im,0.31+k*2.95,1.4,w=2.75); tb(v_,0.31+k*2.95,2.9,2.75,0.3,[(lab,12,{'bold':True})],margin=0.02)
tb(v_,0.31,3.5,8.5,1.2,[("Recorded by Mohit with his own voice and face, lightly edited. Link: drive.google.com/file/d/1qc4RbUmfogky_9n7n1O7WN8D3Fu6oO8n/view. The three pictures above are from an earlier silent screen recording of the real terminal, report and deck.",13,{})])
a=new_slide(); heading(a,"Appendix A. Finding: the factory caught a real weakness")
for i,(n,l) in enumerate([("9/21 → 14/21","small model, direct answer vs step-by-step, same 21 tasks"),("9/9","stronger model, step-by-step (CI 0.70–1.00)")]):
    x=0.31+i*4.3; box(a,x,1.4,4.1,1.5); tb(a,x,1.4,4.1,1.5,[(n,28,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER}),(l,12,{'align':PP_ALIGN.CENTER,'before':4})],anchor=MSO_ANCHOR.MIDDLE)
tb(a,0.31,3.15,8.5,1.6,[("Why the small model fails (93 wrong yes/no answers): reverses check valves 19, ignores the flipped legend 13, ignores valve state 9.",14,{}),("gemini-3.5-flash-lite and gemini-3.5-flash, free tier. Tiny n, one run: tasks are solvable from the image; this is not a model ranking. First run, all 238 tasks: image 0.407, blind 0.472, random 0.483. docs/MODEL_EXPERIMENTS.md",11,{'color':GREY,'before':8})])
b=new_slide(); heading(b,"Appendix B. Validation and mutation evidence")
rows=[("1131/1131","P&ID tasks: pixel verifier = answer key"),("740/740","classic profile (samples/v1)"),("176","pixel-edit mutations tracked (P&ID)"),("unseen seeds","99000: 2nd checker 1053/1054, main 1051/1054; 101000 (A after tag fix 1076/1076, B 1074/1076); earlier held-out 1604/1621"),("0 of 11","families above null from question text alone")]
for i,(n,l) in enumerate(rows):
    y=1.25+i*0.66; box(b,0.31,y,2.5,0.58,fill=CARD,line=None); tb(b,0.31,y,2.5,0.58,[(n,16,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER})],anchor=MSO_ANCHOR.MIDDLE)
    tb(b,3.0,y,5.8,0.58,[(l,12,{})],anchor=MSO_ANCHOR.MIDDLE)
tb(b,0.31,4.7,8.5,0.4,[("Robustness: Appendix G. Human check: one person, 10 of 28 matched, small sample. docs/VALIDATION.md",10,{'color':GREY})],margin=0.02)
c=new_slide(); heading(c,"Appendix C. Variation: three styles, same drawing standard")
for k,(im,lab) in enumerate([('classic.png','classic'),('blueprint.png','blueprint'),('warm.png','warm')]):
    pic(c,im,0.31+k*2.95,1.4,w=2.75); tb(c,0.31+k*2.95,3.35,2.75,0.3,[(lab,12,{'bold':True})],margin=0.02)
tb(c,0.31,3.8,8.5,1.0,[("Also varied: 100 distinct topologies, locked valves, check valves, crossings, flipped legend, double-block isolation. Second domain (single-line diagrams): Appendix D. Not varied: synthetic drawings only, no real scans.",12.5,{})])
d_=new_slide(); heading(d_,"Appendix D. Second domain: electrical single-line diagrams")
pic(d_,'sld.png',0.31,1.3,w=4.6)
for i,(n,l) in enumerate([("1346 / 1346","pixel checker = answer key: 506 + 458 + 382 tasks (5 families + 2 twin types)"),("2792 / 2792","mutation checks: 1051 + 953 + 788 (repaint, cut, short)")]):
    y=1.3+i*1.05; box(d_,5.1,y,3.7,0.95,fill=CARD,line=None); tb(d_,5.1,y,3.7,0.95,[(n,20,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER}),(l,10.5,{'align':PP_ALIGN.CENTER})],anchor=MSO_ANCHOR.MIDDLE)
tb(d_,5.1,3.45,3.7,1.3,[("Open breakers do NOT isolate; only open isolators do (like check valves in the P&ID domain). Legend-flip twin: same pixels, opposite legend.",11,{})])
tb(d_,0.31,4.1,4.6,0.8,[("Three profiles: v1 single bus, v2 bus chain with ties and bypass isolators, v3 ring main. Clean renders only, no model run yet on this domain. docs/SLD_DOMAIN.md",10,{'color':GREY})],margin=0.02)
l_=new_slide(); heading(l_,"Appendix E. Third domain: relay ladder logic")
pic(l_,'ladder.png',0.31,1.25,w=4.6)
for i,(n,l) in enumerate([("90 / 90","pixel checker = answer key (energized, whatif, flipset, 2 twin types)"),("1260 / 1260","mutation checks: repaint input, slash, short, cut (192 changed the answer)")]):
    y=1.3+i*1.05; box(l_,5.1,y,3.7,0.95,fill=CARD,line=None); tb(l_,5.1,y,3.7,0.95,[(n,20,{'head':True,'color':ORG,'align':PP_ALIGN.CENTER}),(l,10.5,{'align':PP_ALIGN.CENTER})],anchor=MSO_ANCHOR.MIDDLE)
tb(l_,5.1,3.45,3.7,1.3,[("Boolean reasoning, not path tracing: a slash means normally closed or normally open depending on the legend. Legend-flip twin: same pixels, opposite legend.",11,{})])
tb(l_,0.31,4.1,4.6,0.8,[("Small: 10 plants, 90 tasks, no model run yet, no feedback loops. docs/LADDER_DOMAIN.md",10,{'color':GREY})],margin=0.02)
e_=new_slide(); heading(e_,"Appendix F. Why it is new (what we could read of prior work)")
rows=[("","TopoPID-VQA / PIDQA","IsoFactory"),
("Valve state, check valves, locks, double block","not among their families","11 P&ID families"),
("Answer key","one oracle graph","solver + independent pixel checkers"),
("Checker tested by mutations","not seen","176 + 2792 + 1260"),
("Twins, legend flip","not seen","yes, identical-image twins"),
("Drawings","synthetic, 500 sheets","synthetic, seeded, unlimited"),
("They are ahead on","3,000 / 64,000 questions, a method","(we are a benchmark only)")]
tbl=e_.shapes.add_table(len(rows),3,Emu(int(0.31*914400)),Emu(int(1.25*914400)),Emu(int(8.5*914400)),Emu(int(3.0*914400))).table
for r,row in enumerate(rows):
    for c_,txt in enumerate(row):
        cell=tbl.cell(r,c_); cell.text=txt
        for para in cell.text_frame.paragraphs:
            for run in para.runs: run.font.size=Pt(10.5); run.font.bold=(r==0 or c_==0)
tbl.columns[0].width=Emu(int(3.1*914400)); tbl.columns[1].width=Emu(int(2.4*914400)); tbl.columns[2].width=Emu(int(3.0*914400))
tb(e_,0.31,4.4,8.5,0.6,[("Read in full text (TopoPID-VQA except two appendices; PIDQA main text). Not seen is not proven absent. No first claim. docs/PRIOR_WORK.md",9.5,{'color':GREY})],margin=0.02)
g_=new_slide(); heading(g_,"Appendix G. Scan-like damage: what the checker does")
pic(g_,'example_degraded.png',0.31,1.25,w=4.6)
rows=[("degradation (67 tasks)","plain","robust"),("clean","67","67"),("blur 1 px","34","56"),("JPEG q40","30","30"),("rotation 1 deg","65","62"),("Gaussian noise, 1 seed","20","31"),("salt-and-pepper, 3 seeds","32 / 30 / 36","57 / 56 / 61"),("combined scan, 3 seeds","33 / 24 / 25","30 / 30 / 29")]
tbl=g_.shapes.add_table(len(rows),3,Emu(int(5.05*914400)),Emu(int(1.25*914400)),Emu(int(3.8*914400)),Emu(int(2.6*914400))).table
for r,row in enumerate(rows):
    for c_,txt in enumerate(row):
        cell=tbl.cell(r,c_); cell.text=txt
        for para in cell.text_frame.paragraphs:
            for run in para.runs: run.font.size=Pt(10); run.font.bold=(r==0)
tbl.columns[0].width=Emu(int(1.7*914400)); tbl.columns[1].width=Emu(int(1.0*914400)); tbl.columns[2].width=Emu(int(1.1*914400))
tb(g_,0.31,3.7,4.6,1.2,[("Crop of plant 02002: clean, blur, JPEG, scan-like. Robust mode is optional and off by default; it hurts a little on small rotation. Raw: results/v2/verifier_robustness*.json",10,{'color':GREY})],margin=0.02)
h_=new_slide(); heading(h_,"Appendix H. Real model run, saved results (Gemini flash-lite)")
pic(h_,'gem_sum.png',0.31,1.2,w=3.4); pic(h_,'gem_ex.png',4.3,1.2,w=3.9)
tb(h_,0.31,4.6,8.5,0.5,[("results/gemini_report.html: 238 tasks, macro 0.407, blind 0.472; one small model, one run. Also flash-lite: ladder 0.444 (blind 0.500), single-line subset 0.511 (blind 0.553), near chance. Right: top of one wrong-answer card (excerpt). Call time, API model version, run commit: not recorded.",10,{'color':GREY})],margin=0.02)
if os.environ.get('IDEA_SHORT')=='1':
    lst=p.slides._sldIdLst
    for sid in list(lst)[11:]:
        p.part.drop_rel(sid.rId); lst.remove(sid)
p.save(os.environ.get('IDEA_OUT','IsoFactory_Innodata_IDEA_SUBMISSION.pptx'))
print('saved')
