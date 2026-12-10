from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_THEME_COLOR

OUT = "text_summarization/text_summarization_factuality_reranking.pptx"

NAVY = RGBColor(15, 31, 56)
TEAL = RGBColor(0, 137, 145)
ORANGE = RGBColor(235, 133, 54)
INK = RGBColor(28, 38, 52)
MUTED = RGBColor(92, 108, 126)
LIGHT = RGBColor(243, 247, 250)
WHITE = RGBColor(255, 255, 255)
GREEN = RGBColor(31, 130, 93)
RED = RGBColor(177, 64, 64)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

def tx(slide, text, x, y, w, h, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
       font="Aptos", valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear(); tf.word_wrap = True; tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.alignment = align
    run = p.add_run(); run.text = text
    run.font.name = font; run.font.size = Pt(size); run.font.bold = bold; run.font.color.rgb = color
    return box

def rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape

def bullet_box(slide, items, x=0.85, y=1.55, w=11.7, h=5.1, size=19, color=INK, accent=TEAL):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item; p.level = 0; p.font.name = "Aptos"; p.font.size = Pt(size); p.font.color.rgb = color
        p.space_after = Pt(11); p.bullet = True
    return box

def footer(slide, n):
    rect(slide, 0, 7.18, 13.333, 0.32, NAVY)
    tx(slide, "NLP | Solomon Shekpami Kyauta | 20253812", 0.55, 7.20, 8, 0.2, 9, WHITE)
    tx(slide, str(n), 12.35, 7.20, 0.45, 0.2, 9, WHITE, align=PP_ALIGN.RIGHT)

def slide(title, subtitle=None, dark=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = NAVY if dark else WHITE
    if not dark:
        rect(s, 0, 0, 13.333, 0.18, TEAL)
        tx(s, title, 0.7, 0.48, 12, 0.55, 27, NAVY, True)
        if subtitle: tx(s, subtitle, 0.72, 1.08, 12, 0.32, 12, MUTED)
    else:
        tx(s, title, 0.78, 1.45, 11.8, 1.4, 33, WHITE, True)
        if subtitle: tx(s, subtitle, 0.82, 3.1, 11.5, 0.8, 19, RGBColor(205, 225, 233))
    return s

def table(slide, headers, rows, x, y, w, h, font_size=11):
    shape = slide.shapes.add_table(len(rows)+1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    t = shape.table; t.first_row = True
    for j, head in enumerate(headers):
        c=t.cell(0,j); c.text=head; c.fill.solid(); c.fill.fore_color.rgb=NAVY
        for p in c.text_frame.paragraphs: p.font.bold=True; p.font.size=Pt(font_size); p.font.color.rgb=WHITE; p.font.name="Aptos"
    for i,row in enumerate(rows,1):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.text=str(val); c.fill.solid(); c.fill.fore_color.rgb=LIGHT if i%2 else WHITE
            for p in c.text_frame.paragraphs: p.font.size=Pt(font_size); p.font.color.rgb=INK; p.font.name="Aptos"
    return shape

def tag(slide, text, x, y, w, fill=TEAL):
    rect(slide,x,y,w,0.42,fill,radius=True); tx(slide,text,x+0.08,y+0.08,w-0.16,0.22,11,WHITE,True,PP_ALIGN.CENTER)

# 1
s=slide("Improving factual consistency in abstractive summarization", "Factuality-aware candidate reranking", True)
tx(s,"Solomon Shekpami Kyauta",0.85,4.55,7,0.4,22,WHITE,True)
tx(s,"Student number: 20253812  |  Course: Natural Language Processing",0.85,5.08,9,0.35,16,RGBColor(205,225,233))
rect(s,9.85,4.35,2.25,1.15,TEAL,radius=True); tx(s,"50\nTEST\nDOCUMENTS",10.05,4.53,1.85,0.8,18,WHITE,True,PP_ALIGN.CENTER)
footer(s,1)

# 2
s=slide("Research at a glance","A small, reproducible inference-time experiment")
for i,(head,body,col) in enumerate([("PROBLEM","Abstractive models can introduce unsupported facts",ORANGE),("METHOD","Generate four candidates and rerank with source-support proxies",TEAL),("DATA","CNN/DailyMail 3.0.0; 50 test documents; seed 42",NAVY),("HEADLINE","Entity support: 0.9298 → 0.9562",GREEN)]):
    x=0.75+i*3.1; rect(s,x,1.75,2.72,2.55,col,radius=True); tx(s,head,x+0.18,1.98,2.35,0.25,12,WHITE,True); tx(s,body,x+0.18,2.42,2.35,1.35,18,WHITE,True)
tx(s,"Interpretation: improvement was observed on the implemented proxy; this is not a human factuality claim.",0.9,5.15,11.4,0.55,18,NAVY,True,PP_ALIGN.CENTER)
footer(s,2)

# 3
s=slide("Problem and motivation","Why factual consistency matters beyond overlap")
bullet_box(s,["Abstractive summarization can generate fluent statements that are not supported by the source.","Observed error types of interest: entities, numerical values, dates, relations, and event descriptions.","ROUGE measures similarity to a reference summary; it does not by itself establish source-grounded truth.","The practical question is whether a low-cost inference-time selection rule can reduce unsupported information."])
footer(s,3)

# 4
s=slide("Research question, hypotheses, and objectives")
rect(s,0.8,1.55,11.8,0.92,LIGHT,radius=True); tx(s,"RQ: Can factuality-aware candidate reranking reduce unsupported information while maintaining summarization quality and reasonable computational efficiency?",1.05,1.78,11.3,0.46,18,NAVY,True,PP_ALIGN.CENTER)
table(s,["Element","Operational statement"],[
    ["H0","Reranking does not improve factual consistency."],["H1","Reranking reduces unsupported information."],["Secondary","ROUGE remains competitive with measurable overhead."],["Objectives","Compare Lead-3, standard DistilBART, and reranked DistilBART on quality, proxy factuality, and timing."]],0.85,2.85,11.7,2.75,14)
footer(s,4)

# 5
s=slide("Focused literature review: foundations and factuality","Eight verified ACL Anthology records informed the design")
table(s,["Paper","Role in this study"],[
 ["Lewis et al. (2020), BART — ACL","Encoder-decoder Transformer foundation; DistilBART is BART-family."],
 ["Liu & Lapata (2019) — EMNLP-IJCNLP","Pretrained encoder baseline motivation; extractive/abstractive comparison."],
 ["Maynez et al. (2020) — ACL","Shows overlap can coexist with unsupported content; motivates factuality metrics."],
 ["Falke et al. (2019) — ACL","Closest precedent for ranking generated summaries by correctness."],
 ["Kryscinski et al. (2020) — EMNLP","Supports entailment-oriented factual consistency evaluation."],
],0.7,1.55,12.0,4.65,13)
tx(s,"Links: aclanthology.org/2020.acl-main.703 | D19-1387 | 2020.acl-main.173 | P19-1494 | 2020.emnlp-main.750",0.8,6.45,11.7,0.35,10,MUTED)
footer(s,5)

# 6
s=slide("Focused literature review: evaluation and factuality-aware modeling")
table(s,["Paper","Finding and limitation relevant here"],[
 ["Durmus et al. (2020), FEQA — EMNLP","Question-answering evaluation gives stronger semantic coverage but adds model cost and QA error."],
 ["Goyal & Durrett (2021), NAACL","Faithfulness includes relations, quantities, and event claims—not only copying entities."],
 ["Nan et al. (2021), NAACL","Factuality can be incorporated into model objectives/decoding; this prevents a novelty claim for reranking."],
],0.8,1.6,11.8,3.35,15)
rect(s,0.9,5.35,11.5,0.85,RGBColor(235,243,246),radius=True); tx(s,"Literature synthesis: pretrained models are useful but imperfect; ROUGE is insufficient; ranking is recognized; learned NLI/QA approaches are stronger but costlier.",1.15,5.57,11.0,0.4,16,NAVY,True,PP_ALIGN.CENTER)
tx(s,"Links: 2020.emnlp-main.623 | 2021.naacl-main.135 | 2021.naacl-main.220",0.9,6.45,11.6,0.3,10,MUTED)
footer(s,6)

# 7
s=slide("Research gap and contribution")
rect(s,0.85,1.65,5.3,3.75,RGBColor(245,248,251),radius=True); tx(s,"What prior work establishes",1.15,1.95,4.7,0.35,18,NAVY,True); bullet_box(s,["Factual errors are common and multidimensional.","Candidate ranking is a known strategy.","NLI, QA, and learned methods add semantic power and computational cost."],1.15,2.55,4.55,2.3,15)
rect(s,7.15,1.65,5.3,3.75,RGBColor(235,246,244),radius=True); tx(s,"Narrow empirical question",7.45,1.95,4.7,0.35,18,GREEN,True); bullet_box(s,["Can four existing candidates be ranked by a fixed transparent proxy?","Can it improve measured source support without fine-tuning?","This is an engineering evaluation—not a claim of general novelty."],7.45,2.55,4.55,2.3,15)
tx(s,"Contribution: a reproducible, lightweight baseline for studying factuality/quality trade-offs under limited compute and time.",1.0,6.0,11.3,0.45,17,NAVY,True,PP_ALIGN.CENTER)
footer(s,7)

# 8
s=slide("Dataset and experimental design","CNN/DailyMail news articles and human-written highlights")
table(s,["Design item","Choice"],[
 ["Dataset","CNN/DailyMail, configuration 3.0.0"],["Seed","42; selected indices saved"],["Smoke / pilot","5 / 10 validation documents"],["Main evaluation","50 test documents"],["Reference","Human-written highlights"],["Access caveat","Canonical identifier returned HTTP 401 in Colab; verified public abisee/cnn_dailymail mirror used."]],0.9,1.55,11.6,3.9,15)
rect(s,1.15,5.85,10.95,0.62,TEAL,radius=True); tx(s,"No test-document tuning: scoring weights were fixed before the main run.",1.35,6.04,10.55,0.25,16,WHITE,True,PP_ALIGN.CENTER)
footer(s,8)

# 9
s=slide("Environmental setup and reproducibility","The final measurements were executed in Colab")
table(s,["Layer","Recorded setup"],[
 ["Runtime","Google Colab Python 3 runtime with GPU-backed notebook environment"],["Source control","GitHub-hosted script and notebook"],["Libraries","PyTorch; Datasets; Transformers; spaCy + en_core_web_sm; rouge-score; sentencepiece; pandas; matplotlib"],["Local diagnostic","Python 3.14.4/no-CUDA dependency path was not used for final results"],["Cost","No paid APIs"],["Re-run path","Clone/download text_summarization, install requirements, run smoke then main"]],0.78,1.5,11.85,4.4,14)
tx(s,"Repository: github.com/Solomonskywalker/customer-intelligence-platform/tree/main/text_summarization",0.8,6.35,11.8,0.35,11,TEAL,True,PP_ALIGN.CENTER)
footer(s,9)

# 10
s=slide("Model and decoding configuration","DistilBART: a distilled BART-family encoder-decoder")
rect(s,0.85,1.7,3.1,3.0,NAVY,radius=True); tx(s,"SOURCE ARTICLE",1.2,2.0,2.4,0.3,15,WHITE,True,PP_ALIGN.CENTER); tx(s,"Tokenizer\n↓\nEncoder",1.2,2.6,2.4,1.1,21,WHITE,True,PP_ALIGN.CENTER)
rect(s,5.0,1.7,3.1,3.0,TEAL,radius=True); tx(s,"CONTEXT",5.35,2.0,2.4,0.3,15,WHITE,True,PP_ALIGN.CENTER); tx(s,"Cross-attention\n+ latent representation",5.35,2.75,2.4,0.9,18,WHITE,True,PP_ALIGN.CENTER)
rect(s,9.15,1.7,3.1,3.0,ORANGE,radius=True); tx(s,"SUMMARY",9.5,2.0,2.4,0.3,15,WHITE,True,PP_ALIGN.CENTER); tx(s,"Autoregressive\nDecoder\n→ tokens",9.5,2.65,2.4,1.1,19,WHITE,True,PP_ALIGN.CENTER)
tx(s,"Checkpoint: sshleifer/distilbart-cnn-12-6 | already fine-tuned for news summarization",1.0,5.15,11.3,0.35,16,NAVY,True,PP_ALIGN.CENTER)
tx(s,"1024 input | 128 max new | 30 min new | 4 beams | 4 sequences | no sampling | no-repeat 3-gram",1.0,5.7,11.3,0.4,14,MUTED,False,PP_ALIGN.CENTER)
footer(s,10)

# 11
s=slide("Training versus inference","A critical scope clarification")
rect(s,1.0,1.8,4.9,2.8,RGBColor(245,248,251),radius=True); tx(s,"NOT DONE",1.3,2.15,4.3,0.4,20,RED,True,PP_ALIGN.CENTER); tx(s,"No model training\nNo fine-tuning\nNo learned reranker\nNo parameter updates",1.35,2.85,4.2,1.3,19,INK,True,PP_ALIGN.CENTER)
rect(s,7.35,1.8,4.9,2.8,RGBColor(235,246,244),radius=True); tx(s,"DONE",7.65,2.15,4.3,0.4,20,GREEN,True,PP_ALIGN.CENTER); tx(s,"Pretrained checkpoint inference\nFour candidate generation\nFixed proxy scoring\nCandidate selection",7.7,2.85,4.2,1.3,19,INK,True,PP_ALIGN.CENTER)
tx(s,"Therefore, the study tests inference-time factuality-aware reranking—not a new trained summarizer.",1.0,5.55,11.3,0.45,19,NAVY,True,PP_ALIGN.CENTER)
footer(s,11)

# 12
s=slide("Baselines","A fair comparison uses the same documents and references")
table(s,["System","Mechanism","Purpose"],[
 ["Lead-3","Select first three sentences","Traditional extractive news baseline; transparent and fast."],
 ["Standard DistilBART","Use top-ranked candidate from beam pool","Abstractive pretrained baseline."],
 ["Factuality-reranked","Select highest fixed proxy score from same four candidates","Test whether source-support signals alter selection."],
],0.8,1.75,11.8,2.5,16)
tx(s,"The standard and reranked systems share the underlying model and candidate pool, reducing a major source of comparison confounding.",1.0,5.35,11.3,0.6,19,NAVY,True,PP_ALIGN.CENTER)
footer(s,12)

# 13
s=slide("Proposed factuality-aware pipeline","Inference-time candidate generation and reranking")
steps=[("1","SOURCE\nARTICLE"),("2","DISTILBART\n4 CANDIDATES"),("3","PROXY\nSCORING"),("4","RERANK\nCANDIDATES"),("5","FINAL\nSUMMARY")]
for i,(num,label) in enumerate(steps):
    x=0.65+i*2.52; rect(s,x,2.3,1.95,1.55,[NAVY,TEAL,ORANGE,TEAL,GREEN][i],radius=True); tx(s,num,x+0.15,2.48,0.35,0.3,19,WHITE,True); tx(s,label,x+0.35,2.78,1.35,0.55,14,WHITE,True,PP_ALIGN.CENTER)
    if i<4: tx(s,"→",x+2.03,2.82,0.42,0.35,28,MUTED,True,PP_ALIGN.CENTER)
tx(s,"Candidate 0 is the standard baseline. The reranked summary is the candidate with the maximum fixed weighted proxy score.",1.0,5.05,11.3,0.55,18,NAVY,True,PP_ALIGN.CENTER)
footer(s,13)

# 14
s=slide("Factuality proxy components","Transparent, cheap, and intentionally limited")
parts=[("ENTITY\nSUPPORT","0.40",TEAL,"Normalized spaCy NER matching; regex fallback"),("NUMBER\nSUPPORT","0.25",ORANGE,"Integers, decimals, %, currency, dates"),("LEXICAL\nGROUNDING","0.35",NAVY,"Normalized source content-word presence")]
for i,(a,b,c,d) in enumerate(parts):
    x=0.85+i*4.15; rect(s,x,1.8,3.45,2.5,c,radius=True); tx(s,a,x+0.2,2.1,3.05,0.6,18,WHITE,True,PP_ALIGN.CENTER); tx(s,b,x+0.2,2.85,3.05,0.45,28,WHITE,True,PP_ALIGN.CENTER); tx(s,d,x+0.25,3.55,2.95,0.5,12,WHITE,False,PP_ALIGN.CENTER)
tx(s,"Proxy = 0.40(entity support) + 0.25(number support) + 0.35(lexical grounding)",1.0,5.05,11.3,0.42,18,NAVY,True,PP_ALIGN.CENTER)
tx(s,"Exact matching cannot verify relations, context, aliases, coreference, paraphrases, or event correctness.",1.0,5.75,11.3,0.4,15,RED,True,PP_ALIGN.CENTER)
footer(s,14)

# 15
s=slide("Evaluation protocol and metrics")
table(s,["Metric family","What it measures","Interpretive boundary"],[
 ["ROUGE-1/2/L F-measure","N-gram/sequence overlap with human highlights","Quality/coverage proxy, not factuality."],
 ["Entity / number support","Generated expressions matched to source","Source presence, not correct context."],
 ["Lexical grounding","Normalized content-word presence","Can reward irrelevant copying."],
 ["Composite proxy","Fixed weighted combination","Useful diagnostic; not human truth judgment."],
 ["Inference seconds","Mean recorded runtime","Lead-3 recorded as 0.000 because not timed separately."],
],0.75,1.55,11.95,4.25,14)
footer(s,15)

# 16
s=slide("Main results on 50 test documents","Exact values from the completed main run")
table(s,["System","R-1","R-2","R-L","Entity","Number","Lexical","Proxy","Seconds"],[
 ["Lead-3",".4036",".1828",".2497","1.0000","1.0000","1.0000","1.0000",".000"],
 ["Standard",".4522",".2301",".3223",".9298","1.0000",".9793",".9647","6.009"],
 ["Reranked",".4513",".2306",".3215",".9562","1.0000",".9825",".9763","6.009"],
],0.35,1.8,12.65,2.35,13)
rect(s,0.9,4.75,11.5,0.92,RGBColor(235,246,244),radius=True); tx(s,"Headline: reranking improved entity support and the composite proxy while keeping ROUGE nearly unchanged.",1.15,5.03,11.0,0.4,19,GREEN,True,PP_ALIGN.CENTER)
tx(s,"R = ROUGE; support and proxy values are proportions. Results are means over 50 documents.",1.0,6.15,11.3,0.3,12,MUTED,False,PP_ALIGN.CENTER)
footer(s,16)

# 17
s=slide("Findings and discussion","Conservative interpretation of the observed deltas")
table(s,["Comparison: reranked − standard","Observed change"],[
 ["Entity support","+0.0264"],["Number support","0.0000"],["Lexical grounding","+0.0032"],["Factuality proxy","+0.0116"],["ROUGE-1 / ROUGE-L","−0.0009 / −0.0008"],["ROUGE-2","+0.0005"]],0.9,1.6,5.4,3.75,16)
rect(s,6.85,1.6,5.3,3.75,RGBColor(245,248,251),radius=True); tx(s,"What the evidence supports",7.15,1.9,4.7,0.35,18,NAVY,True); bullet_box(s,["H1 is supported for this implemented proxy.","Summarization quality was approximately maintained.","Secondary hypothesis is only partially testable: separate reranking overhead was not isolated.","No claim of human-judged factuality is justified."],7.15,2.55,4.45,2.3,15)
footer(s,17)

# 18
s=slide("Error analysis, limitations, and threats to validity")
bullet_box(s,["Exact matching misses aliases, abbreviations, paraphrases, coreference, and contextual relation errors.","A number can occur in the source but still be assigned to the wrong entity or event.","Lexical grounding may reward irrelevant copying; NER and regex extraction can also err.","Only 50 main documents: no confidence intervals, significance tests, or broad generalization.","Input truncation at 1024 tokens may omit source evidence; the public mirror is a reproducibility caveat.","No human, NLI, or QA-based evaluation was run; Lead-3 runtime was not measured separately."])
footer(s,18)

# 19
s=slide("Conclusion and future work")
rect(s,0.9,1.65,5.3,3.65,RGBColor(235,246,244),radius=True); tx(s,"Conclusion",1.25,1.95,4.6,0.35,21,GREEN,True,PP_ALIGN.CENTER); tx(s,"On 50 CNN/DailyMail test documents, fixed proxy-based reranking improved measured entity support and the composite proxy while preserving ROUGE approximately.",1.25,2.7,4.6,1.45,20,INK,True,PP_ALIGN.CENTER)
rect(s,7.15,1.65,5.3,3.65,RGBColor(245,248,251),radius=True); tx(s,"Next experiments",7.5,1.95,4.6,0.35,21,NAVY,True,PP_ALIGN.CENTER); tx(s,"Larger test sample\nConfidence intervals/significance tests\nSeparate reranking timing\nNLI/QA and human factuality judgments\nBetter contextual number/relation checking",7.5,2.65,4.6,1.65,17,INK,True,PP_ALIGN.CENTER)
tx(s,"Defensible takeaway: promising lightweight diagnostic, preliminary evidence, not proof of factual truth.",1.0,5.9,11.3,0.4,18,ORANGE,True,PP_ALIGN.CENTER)
footer(s,19)

# 20
s=slide("References and reproducibility","Verified sources and project materials")
refs=[
 "Lewis et al. (2020), BART — aclanthology.org/2020.acl-main.703/",
 "Liu & Lapata (2019), pretrained encoders — aclanthology.org/D19-1387/",
 "Maynez et al. (2020), faithfulness — aclanthology.org/2020.acl-main.173/",
 "Falke et al. (2019), ranking correctness — aclanthology.org/P19-1494/",
 "Kryscinski et al. (2020), factual consistency — aclanthology.org/2020.emnlp-main.750/",
 "Durmus et al. (2020), FEQA — aclanthology.org/2020.emnlp-main.623/",
 "Goyal & Durrett (2021), faithfulness annotation — aclanthology.org/2021.naacl-main.135/",
 "Nan et al. (2021), factuality-aware summarization — aclanthology.org/2021.naacl-main.220/",
]
bullet_box(s,refs,0.75,1.45,7.1,4.75,13)
rect(s,8.35,1.55,3.95,3.75,RGBColor(235,246,244),radius=True); tx(s,"REPOSITORY",8.65,1.9,3.35,0.3,13,GREEN,True,PP_ALIGN.CENTER); tx(s,"GitHub\ncustomer-intelligence-platform\n\ntext_summarization/\n• notebook\n• Python script\n• literature review\n• results summary\n• requirements",8.72,2.45,3.2,2.35,16,NAVY,True,PP_ALIGN.CENTER)
tx(s,"https://github.com/Solomonskywalker/customer-intelligence-platform/tree/main/text_summarization",0.8,6.45,11.8,0.28,10,TEAL,True,PP_ALIGN.CENTER)
footer(s,20)

prs.save(OUT)
print(OUT)
