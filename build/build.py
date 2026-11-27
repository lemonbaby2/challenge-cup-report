# -*- coding: utf-8 -*-
"""按原始 docx 的样式骨架重建正文，输出挑战杯作品报告。"""
import copy
import os
import re
import sys

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from content import BLOCKS  # noqa: E402

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "原始_智农宝商业计划书_备份.docx")
OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "..", "熙春昭夏——智农宝挑战杯作品报告(科技发明制作类).docx"))

doc = Document(SRC)
body = doc.element.body
ch = list(body.iterchildren())

TPL = {
    "h1": ch[25], "h2": ch[26], "h3": ch[66], "p": ch[27],
    "f": ch[68], "cap": ch[37], "abs": ch[20], "blank": ch[3],
}
TBL_TPL = {3: ch[38], 4: ch[64], 5: ch[55]}


def set_par_text(p_el, text):
    """保留 pPr 与首个 run 的 rPr，只换文字。"""
    r_tpl = None
    for c in p_el.iterchildren():
        if c.tag == qn("w:r"):
            r_tpl = copy.deepcopy(c)
            break
    for c in list(p_el.iterchildren()):
        if c.tag != qn("w:pPr"):
            p_el.remove(c)
    if r_tpl is None:
        r_tpl = OxmlElement("w:r")
    for c in list(r_tpl.iterchildren()):
        if c.tag != qn("w:rPr"):
            r_tpl.remove(c)
    if text:
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r_tpl.append(t)
        p_el.append(r_tpl)


W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"


def scrub(el):
    """去掉克隆带来的重复 paraId / textId，避免 Word 修复提示。"""
    for e in [el] + list(el.iter()):
        for a in ("paraId", "textId"):
            k = W14 + a
            if k in e.attrib:
                del e.attrib[k]


# ---------------------------------------------------------------- 三线表与插图
CAP_SZ = "21"          # 五号：图表题注统一 10.5 pt


def _rPr(r):
    e = r.find(qn("w:rPr"))
    if e is None:
        e = OxmlElement("w:rPr")
        r.insert(0, e)
    return e


def style_caption(p_el):
    """图表题注：五号加粗居中，去掉首行缩进，收紧段前段后。"""
    pPr = _pPr(p_el)
    for tag in ("w:ind", "w:jc", "w:spacing"):
        e = pPr.find(qn(tag))
        if e is not None:
            pPr.remove(e)
    jc = OxmlElement("w:jc")
    jc.set(qn("w:val"), "center")
    pPr.append(jc)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), "120")
    sp.set(qn("w:after"), "60")
    sp.set(qn("w:line"), "240")
    sp.set(qn("w:lineRule"), "auto")
    pPr.append(sp)
    for r in p_el.iter(qn("w:r")):
        rPr = _rPr(r)
        for tag in ("w:sz", "w:szCs"):
            e = rPr.find(qn(tag))
            if e is not None:
                rPr.remove(e)
        for tag in ("w:sz", "w:szCs"):
            e = OxmlElement(tag)
            e.set(qn("w:val"), CAP_SZ)
            rPr.append(e)
        if rPr.find(qn("w:b")) is None:
            rPr.insert(0, OxmlElement("w:b"))


def _bd(tag, sz=None):
    e = OxmlElement(tag)
    if sz is None:
        e.set(qn("w:val"), "nil")
    else:
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "000000")
    return e


def _tbl_borders(tbl):
    tblPr = tbl.find(qn("w:tblPr"))
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    b = OxmlElement("w:tblBorders")
    for tag, sz in (("w:top", 12), ("w:left", None), ("w:bottom", 12),
                    ("w:right", None), ("w:insideH", None), ("w:insideV", None)):
        b.append(_bd(tag, sz))
    tblPr.append(b)


def three_line(tbl):
    """三线表：顶线、表头下线、底线；无竖线、无内部横线。"""
    _tbl_borders(tbl)
    trs = tbl.findall(qn("w:tr"))
    n = len(trs)
    for i, tr in enumerate(trs):
        for tc in tr.findall(qn("w:tc")):
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                tc.insert(0, tcPr)
            old = tcPr.find(qn("w:tcBorders"))
            if old is not None:
                tcPr.remove(old)
            tb = OxmlElement("w:tcBorders")
            tb.append(_bd("w:top", 12 if i == 0 else None))
            tb.append(_bd("w:left", None))
            if i == 0 and n > 1:
                tb.append(_bd("w:bottom", 8))     # 表头下线（1 pt）
            elif i == n - 1:
                tb.append(_bd("w:bottom", 12))    # 底线（1.5 pt）
            else:
                tb.append(_bd("w:bottom", None))
            tb.append(_bd("w:right", None))
            tcPr.insert(0, tb)
            if i == 0:                            # 表头加粗
                for p in tc.iter(qn("w:p")):
                    for r in p.iter(qn("w:r")):
                        rPr = _rPr(r)
                        if rPr.find(qn("w:b")) is None:
                            rPr.insert(0, OxmlElement("w:b"))


def style_ref(p_el):
    """参考文献条目：五号宋体，悬挂缩进，行距固定 16 磅。"""
    pPr = _pPr(p_el)
    for tag in ("w:ind", "w:spacing"):
        e = pPr.find(qn(tag))
        if e is not None:
            pPr.remove(e)
    ind = OxmlElement("w:ind")
    ind.set(qn("w:left"), "482")
    ind.set(qn("w:hanging"), "482")
    pPr.append(ind)
    sp = OxmlElement("w:spacing")
    sp.set(qn("w:before"), "0")
    sp.set(qn("w:after"), "0")
    sp.set(qn("w:line"), "300")
    sp.set(qn("w:lineRule"), "exact")
    pPr.append(sp)
    for r in p_el.iter(qn("w:r")):
        rPr = _rPr(r)
        for tag in ("w:sz", "w:szCs"):
            e = rPr.find(qn(tag))
            if e is not None:
                rPr.remove(e)
        for tag in ("w:sz", "w:szCs"):
            e = OxmlElement(tag)
            e.set(qn("w:val"), "21")
            rPr.append(e)


def mk_img(path, width_cm):
    """插图：居中段落，图题另起一行，与图同页。"""
    from docx.shared import Cm

    if not os.path.isabs(path):
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figs", path)
    assert os.path.exists(path), path
    p = doc.add_paragraph()
    p.alignment = 1
    pf = p.paragraph_format
    pf.space_before = 6
    pf.space_after = 3
    pf.line_spacing = 1.0
    p.add_run().add_picture(path, width=Cm(width_cm))
    el = p._p
    body.remove(el)
    scrub(el)
    keep_next(el)
    return [el]



def mk_par(key, text):
    p = copy.deepcopy(TPL[key])
    set_par_text(p, text)
    if key in ("h2", "h3"):
        keep_next(p)          # 二级/三级标题不与下文分离
    if key == "h1":
        # 章标题不再强制分页：避免每章末尾出现只有两三行的空页，改由标题自身间距与
        # keepNext 保证不与下文分离。
        pPr = _pPr(p)
        pb = pPr.find(qn("w:pageBreakBefore"))
        if pb is None:
            pb = OxmlElement("w:pageBreakBefore")
            pos = 1 if pPr.find(qn("w:pStyle")) is not None else 0
            pPr.insert(pos, pb)
        pb.set(qn("w:val"), "0")
    scrub(p)
    return p


def set_cell_text(tc, text):
    paras = tc.findall(qn("w:p"))
    first = paras[0]
    for extra in paras[1:]:
        tc.remove(extra)
    r_tpl = None
    for c in first.iterchildren():
        if c.tag == qn("w:r"):
            r_tpl = copy.deepcopy(c)
            break
    for c in list(first.iterchildren()):
        if c.tag != qn("w:pPr"):
            first.remove(c)
    if text:
        r = r_tpl if r_tpl is not None else OxmlElement("w:r")
        for c in list(r.iterchildren()):
            if c.tag != qn("w:rPr"):
                r.remove(c)
        t = OxmlElement("w:t")
        t.set(qn("xml:space"), "preserve")
        t.text = text
        r.append(t)
        # 表格文字统一五号（10.5 pt）：三线表的常规字号，同时显著减少换行
        rPr = _rPr(r)
        for tag in ("w:sz", "w:szCs"):
            e = rPr.find(qn(tag))
            if e is not None:
                rPr.remove(e)
        for tag in ("w:sz", "w:szCs"):
            e = OxmlElement(tag)
            e.set(qn("w:val"), "21")
            rPr.append(e)
        first.append(r)



def disp_len(s):
    return sum(2 if ord(c) > 127 else 1 for c in str(s))


def _pPr(p):
    pPr = p.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        p.insert(0, pPr)
    return pPr


def keep_next(p_el):
    """在 pPr 中合法位置插入 keepNext（pStyle 之后）。"""
    pPr = _pPr(p_el)
    if pPr.find(qn("w:keepNext")) is not None:
        return
    el = OxmlElement("w:keepNext")
    pos = 1 if pPr.find(qn("w:pStyle")) is not None else 0
    pPr.insert(pos, el)


def fit_columns(tbl, data):
    """按内容长度开方分配列宽：让每列换行数尽量均衡，避免首列被挤成一两个字。"""
    import math
    ncol = len(data[0])
    total = 8302                      # 正文区宽度（twips）
    unit = 185                        # 一个半角字符 ≈ 185 twips
    total_u = total / unit
    needs = []
    for j in range(ncol):
        m = max(disp_len(r[j]) for r in data)
        needs.append(max(m, 10))
    ws = [n ** 0.72 for n in needs]   # 0.72：长列表头获得更多宽度，减少三行换行
    ssum = sum(ws)
    widths = []
    for w in ws:
        u = max(total_u * w / ssum, 20)
        widths.append(int(u * unit))
    # 若最小值把总宽撑爆，按比例压缩
    over = sum(widths) - total
    if over > 0:
        shrink = total / sum(widths)
        widths = [int(w * shrink) for w in widths]
    widths[ws.index(max(ws))] += total - sum(widths)
    grid = tbl.find(qn("w:tblGrid"))
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(w))
    for tr in tbl.findall(qn("w:tr")):
        for tc, w in zip(tr.findall(qn("w:tc")), widths):
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is None:
                tcPr = OxmlElement("w:tcPr")
                tc.insert(0, tcPr)
            tcw = tcPr.find(qn("w:tcW"))
            if tcw is None:
                tcw = OxmlElement("w:tcW")
                tcPr.insert(0, tcw)
            tcw.set(qn("w:type"), "dxa")
            tcw.set(qn("w:w"), str(w))


def keep_table_together(tbl):
    trs = tbl.findall(qn("w:tr"))
    for tr in trs[:-1]:
        for p in tr.iter(qn("w:p")):
            keep_next(p)


def repeat_header(tbl):
    """长表允许跨页，但表头必须在续页重复。"""
    tr = tbl.findall(qn("w:tr"))[0]
    trPr = tr.find(qn("w:trPr"))
    if trPr is None:
        trPr = OxmlElement("w:trPr")
        tr.insert(0, trPr)
    el = OxmlElement("w:tblHeader")
    trPr.append(el)
    for p in tr.iter(qn("w:p")):
        keep_next(p)


def mk_table(data):
    ncol = len(data[0])
    for i, row in enumerate(data):
        assert len(row) == ncol, "第 %d 行列数不一致" % i
    tbl = copy.deepcopy(TBL_TPL[ncol])
    trs = tbl.findall(qn("w:tr"))
    hdr_tpl = copy.deepcopy(trs[0])
    dat_tpl = copy.deepcopy(trs[1])
    for tr in trs:
        tbl.remove(tr)

    for idx, row in enumerate(data):
        tr = copy.deepcopy(hdr_tpl if idx == 0 else dat_tpl)
        trPr = tr.find(qn("w:trPr"))
        if trPr is not None:
            h = trPr.find(qn("w:trHeight"))
            if h is not None:
                trPr.remove(h)
            trPr.append(OxmlElement("w:cantSplit"))
        tcs = tr.findall(qn("w:tc"))
        while len(tcs) > ncol:
            tr.remove(tcs[-1])
            tcs = tr.findall(qn("w:tc"))
        while len(tcs) < ncol:
            tr.append(copy.deepcopy(tcs[-1]))
            tcs = tr.findall(qn("w:tc"))
        for j, tc in enumerate(tcs):
            tcPr = tc.find(qn("w:tcPr"))
            if tcPr is not None:
                for tag in ("w:vMerge", "w:gridSpan"):
                    e = tcPr.find(qn(tag))
                    if e is not None:
                        tcPr.remove(e)
            set_cell_text(tc, row[j])
        tbl.append(tr)
    fit_columns(tbl, data)
    three_line(tbl)
    keep_table_together(tbl)   # 全部表格不跨页：宁可整表下移，也不留一行孤行
    repeat_header(tbl)
    scrub(tbl)
    return tbl


# ---------------------------------------------------------------- 封面
set_par_text(ch[0], "第十八届“挑战杯”全国大学生课外学术科技作品竞赛")


def not_in_toc(p_el):
    """封面标题虽是 Heading 1，但不能进目录：outlineLvl=9 视为正文层级。"""
    pPr = p_el.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr")
        p_el.insert(0, pPr)
    e = pPr.find(qn("w:outlineLvl"))
    if e is None:
        e = OxmlElement("w:outlineLvl")
        pPr.append(e)
    e.set(qn("w:val"), "9")


not_in_toc(ch[0])
kicker = copy.deepcopy(ch[0])
set_par_text(kicker, "科技发明制作类（B 类）")
for rpr in list(kicker.iter(qn("w:rPr"))):
    for tag in ("w:sz", "w:szCs"):
        e = rpr.find(qn(tag))
        if e is not None:
            rpr.remove(e)
pPr = kicker.find(qn("w:pPr"))
if pPr is not None and pPr.find(qn("w:pageBreakBefore")) is None:
    pb = OxmlElement("w:pageBreakBefore")
    pb.set(qn("w:val"), "0")
    pPr.insert(0, pb)
else:
    pb = pPr.find(qn("w:pageBreakBefore"))
    pb.set(qn("w:val"), "0")
not_in_toc(kicker)
scrub(kicker)
ch[0].addnext(kicker)
set_par_text(ch[1], "熙春昭夏·智农宝")
sub = copy.deepcopy(ch[1])
set_par_text(sub, "作物健康“识别—定量—归因—决策”智能诊断系统")
for rpr in list(sub.iter(qn("w:rPr"))):
    sz = rpr.find(qn("w:sz"))
    if sz is not None:
        sz.set(qn("w:val"), "32")
    szc = rpr.find(qn("w:szCs"))
    if szc is not None:
        szc.set(qn("w:val"), "32")
scrub(sub)
ch[1].addnext(sub)
set_par_text(ch[2], "——一张照片，一份处方")
set_par_text(ch[14], "作品完成日期：2026 年 11 月")

# ---------------------------------------------------------------- 正文
sectPr = ch[-1]
for c in ch[20:194]:
    body.remove(c)

anchor = sectPr
prev = None
for kind, payload in BLOCKS:
    if kind == "tbl":
        el = mk_table(payload)
        if prev is not None and prev.tag == qn("w:p"):
            keep_next(prev)
        anchor.addprevious(el)
        prev = el
    elif kind == "img":
        path, wcm = payload
        for e in mk_img(path, wcm):
            anchor.addprevious(e)
            prev = e
    else:
        el = mk_par("p" if kind == "ref" else kind, payload)
        if kind == "cap":
            style_caption(el)
        elif kind == "ref":
            style_ref(el)
        anchor.addprevious(el)
        prev = el

# ---------------------------------------------------------------- 目录
sdt = ch[17]
content = sdt.find(qn("w:sdtContent"))
paras = content.findall(qn("w:p"))
title_par = paras[0]
tpl_h1 = paras[2]   # TOC10
tpl_h2 = paras[3]   # TOC2
tpl_h3 = paras[13]  # TOC3


def strip_to_pPr(p_el, keep_runs=0):
    runs = [r for r in p_el.iter() if r.tag == qn("w:r")]
    keep = runs[:keep_runs]
    for c in list(p_el.iterchildren()):
        if c.tag != qn("w:pPr"):
            p_el.remove(c)
    for r in keep:
        p_el.append(copy.deepcopy(r))


def entry_par(tpl, text):
    p = copy.deepcopy(tpl)
    rsrc = None
    for r in p.iter():
        if r.tag == qn("w:r"):
            rsrc = copy.deepcopy(r)
            break
    for c in list(p.iterchildren()):
        if c.tag != qn("w:pPr"):
            p.remove(c)
    if rsrc is None:
        rsrc = OxmlElement("w:r")
    for c in list(rsrc.iterchildren()):
        if c.tag != qn("w:rPr"):
            rsrc.remove(c)
    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = text
    rsrc.append(t)
    p.append(rsrc)
    scrub(p)
    return p


def field_run(kind):
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    if kind != "begin":
        rPr.append(OxmlElement("w:webHidden"))
    r.append(rPr)
    if kind == "instr":
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = ' TOC \\o "1-2" \\h \\z \\u '
        r.append(it)
    else:
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), kind)
        r.append(fc)
    return r


# 清空旧目录条目，只留标题行
for p in paras[1:]:
    content.remove(p)

head = copy.deepcopy(tpl_h1)
strip_to_pPr(head)
head.append(field_run("begin"))
head.append(field_run("instr"))
head.append(field_run("separate"))
content.append(head)

entries = [("abs", "摘  要")]
for kind, payload in BLOCKS:
    if kind in ("h1", "h2"):
        entries.append((kind, payload))

last = None
for kind, text in entries:
    tpl = tpl_h1 if kind in ("h1", "abs") else tpl_h2
    p = entry_par(tpl, text)
    content.append(p)
    last = p
last.append(field_run("end"))

# ---------------------------------------------------------------- 打开即更新域
settings = doc.settings.element
for tag in ("w:updateFields",):
    e = settings.find(qn(tag))
    if e is not None:
        settings.remove(e)
uf = OxmlElement("w:updateFields")
uf.set(qn("w:val"), "true")
pos = 0
for i, c in enumerate(list(settings.iterchildren())):
    if c.tag in (qn("w:zoom"), qn("w:proofState"), qn("w:defaultTabStop")):
        pos = i + 1
settings.insert(pos, uf)

doc.save(OUT)
print("saved:", OUT, os.path.getsize(OUT), "bytes")
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
