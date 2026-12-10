import datetime
import streamlit as st
from lunar_python import Solar
from lunar_python.util import LunarUtil

GAN = "甲乙丙丁戊己庚辛壬癸"
ZHI = "子丑寅卯辰巳午未申酉戌亥"
COLOR = {"木": "#4caf50", "火": "#ef5350", "土": "#e0a040", "金": "#e8c630", "水": "#4a90e2"}
SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
SEASONS = [("立春", 1, 20), ("立夏", 4, 20), ("立秋", 7, 20), ("立冬", 10, 20)]

GROUP = {"申":"申子辰","子":"申子辰","辰":"申子辰","寅":"寅午戌","午":"寅午戌","戌":"寅午戌",
         "巳":"巳酉丑","酉":"巳酉丑","丑":"巳酉丑","亥":"亥卯未","卯":"亥卯未","未":"亥卯未"}
TAOHUA = {"申子辰":"酉","寅午戌":"卯","巳酉丑":"午","亥卯未":"子"}
YIMA   = {"申子辰":"寅","寅午戌":"申","巳酉丑":"亥","亥卯未":"巳"}
HUAGAI = {"申子辰":"辰","寅午戌":"戌","巳酉丑":"丑","亥卯未":"未"}
TIANYI = {"甲":"丑未","戊":"丑未","庚":"丑未","乙":"子申","己":"子申",
          "丙":"亥酉","丁":"亥酉","辛":"寅午","壬":"卯巳","癸":"卯巳"}
WENCHANG = {"甲":"巳","乙":"午","丙":"申","丁":"酉","戊":"申","己":"酉","庚":"亥","辛":"子","壬":"寅","癸":"卯"}


def shensha(ec):
    names = ["年柱", "月柱", "日柱", "時柱"]
    zhis = [ec.getYearZhi(), ec.getMonthZhi(), ec.getDayZhi(), ec.getTimeZhi()]
    res = []

    def scan(title, targets):
        hit = [f"{names[i]}({z})" for i, z in enumerate(zhis) if z in targets]
        if hit:
            res.append(f"**{title}**:{'、'.join(hit)}")

    for base in dict.fromkeys([ec.getYearZhi(), ec.getDayZhi()]):
        g = GROUP[base]
        scan("桃花", TAOHUA[g]); scan("驛馬", YIMA[g]); scan("華蓋", HUAGAI[g])
    for base in dict.fromkeys([ec.getYearGan(), ec.getDayGan()]):
        scan("天乙貴人", TIANYI[base]); scan("文昌", WENCHANG[base])
    return list(dict.fromkeys(res))


def relation(g, z):
    s, b = LunarUtil.WU_XING_GAN[g], LunarUtil.WU_XING_ZHI[z]
    if s == b: return "="
    if SHENG[s] == b: return "↓生"
    if SHENG[b] == s: return "↑生"
    if KE[s] == b: return "↓剋"
    return "↑剋"


def card(label, gz, cls=""):
    g, z = gz[0], gz[1]
    cg, cz = COLOR[LunarUtil.WU_XING_GAN[g]], COLOR[LunarUtil.WU_XING_ZHI[z]]
    return (f'<div class="c {cls}"><div class="l">{label}</div>'
            f'<div class="g" style="color:{cg}">{g}</div>'
            f'<div class="r">{relation(g, z)}</div>'
            f'<div class="g" style="color:{cz}">{z}</div></div>')


def season_card(name, t, gz):
    g, z = gz[0], gz[1]
    cg, cz = COLOR[LunarUtil.WU_XING_GAN[g]], COLOR[LunarUtil.WU_XING_ZHI[z]]
    return (f'<div class="c"><div class="l">{name}</div>'
            f'<div class="r">{t.month}/{t.day}<br>{t:%H:%M}</div>'
            f'<div class="g" style="color:{cg}">{g}</div>'
            f'<div class="g" style="color:{cz}">{z}</div></div>')


def to_dt(s):
    return datetime.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute(), 0)


def to_solar(dt):
    return Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, 0)


def shift_year(dt, n):
    y = dt.year + n
    try:
        return dt.replace(year=y)
    except ValueError:
        return dt.replace(year=y, day=28)


def shift_month(dt, n):
    cur = to_solar(dt)
    jie = cur.getLunar().getNextJie(True) if n > 0 else cur.getLunar().getPrevJie(True)
    base = to_dt(jie.getSolar())
    return base + datetime.timedelta(days=1) if n > 0 else base - datetime.timedelta(days=1)


def pillars_text(dt):
    e = to_solar(dt).getLunar().getEightChar()
    return f"{e.getYear()}年 {e.getMonth()}月 {e.getDay()}日 {e.getTime()}時"


def jie_time(y, m, d):
    s = Solar.fromYmdHms(y, m, d, 0, 0, 0).getLunar().getNextJie(False).getSolar()
    return datetime.datetime(s.getYear(), s.getMonth(),
