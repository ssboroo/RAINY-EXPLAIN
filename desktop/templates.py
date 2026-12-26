"""Curated ready-made explainer templates with locked art direction.

Includes original RAINY templates and Mongolian localizations of recent
MIT/BSD GitHub motion templates. Visual recipes are adapted into RAINY's
own Canvas, HyperFrames, Motion Canvas and Manim engines.
"""
from copy import deepcopy
import re

COLORS = ["#ffad65", "#71e5d1", "#bea5ff", "#83baff", "#f897a8"]

SOURCES = {
    "rainy": dict(name="RAINY EXPLAIN", license="project", url=""),
    "shutter": dict(name="shutter-motion/shutter", license="MIT",
                    copyright="Copyright (c) 2026 Bruce玩AI (@yort-feng)",
                    url="https://github.com/shutter-motion/shutter"),
    "blindtech": dict(name="Kun88-kh/blindtech-free-templates", license="MIT",
                      copyright="Copyright (c) 2026 BlindTech",
                      url="https://github.com/Kun88-kh/blindtech-free-templates"),
    "reelanvil": dict(name="promadhur/reelanvil", license="MIT",
                      copyright="Copyright (c) 2026 Madhur Prabhakar",
                      url="https://github.com/promadhur/reelanvil"),
    "justship": dict(name="JustShip/motion-template", license="MIT",
                     copyright="Copyright (c) 2026 JustShip contributors",
                     url="https://github.com/JustShip/motion-template"),
    "manim-talk": dict(name="davidackerman/manim-talk-kit", license="BSD-3-Clause",
                       copyright="Copyright (c) 2026, Howard Hughes Medical Institute",
                       url="https://github.com/davidackerman/manim-talk-kit"),
    "editorial": dict(name="mengyuyuan/editorial-documentary-skill", license="MIT",
                      copyright="Copyright (c) 2026 mengyuyuan",
                      url="https://github.com/mengyuyuan/editorial-documentary-skill"),
}


def _tpl(**kwargs):
    kwargs.setdefault("accents", COLORS)
    kwargs.setdefault("source", "rainy")
    kwargs.setdefault("recipe", "rainy")
    return kwargs


CATALOG = (
    _tpl(id="tech-saas", name="Технологи · SaaS бүтээгдэхүүн", category="Технологи",
         format="16:9  •  1080p", size=[1920, 1080], fade=12, mood="bright",
         recipe="bento-grid",
         blurb="Бүтээгдэхүүний асуудал, шийдэл, урсгал, уриалгыг цэвэр SaaS өнгөөр харуулна.",
         title="Ажлын урсгалаа нэг дор",
         lines=["Багууд өдөр бүр тархай мэдээлэлд цаг алддаг.",
                "Манай платформ даалгавар, файл, яриаг нэг апп-д нэгтгэнэ.",
                "Эхлээд ажлын самбар үүсгээд, дараа нь багаа урина.",
                "Дунджаар тайлан гаргах хугацаа 40% багасна.",
                "Яг одоо үнэгүй бүртгүүлээрэй."],
         accents=["#83baff", "#71e5d1", "#bea5ff", "#ffad65", "#f897a8"],
         effects=["phone", "product", "flow", "chart", "action"],
         layouts=["intro", "phone", "process", "metric", "action"]),
    _tpl(id="business-kpi", name="Бизнес · Санхүү ба KPI", category="Бизнес",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="serious",
         recipe="bento-grid",
         blurb="Орлого, ашиг, өсөлтийг тод KPI самбар, богино тайлбартайгаар үзүүлнэ.",
         title="Улирлын гүйцэтгэл",
         lines=["Энэ улиралд борлуулалт 1.8 сая төгрөгт хүрлээ.",
                "Шинэ харилцагч 26%-иар өссөн.",
                "Зардал өмнөх улирлаас 8%-иар буурсан.",
                "Ашгийн түвшин 18% болж тогтворжсон.",
                "Дараагийн зорилго бол бүс нутгийн өсөлт."],
         accents=["#ffad65", "#71e5d1", "#83baff", "#bea5ff", "#f897a8"],
         effects=["chart", "chart", "chart", "chart", "flow"],
         layouts=["metric", "metric", "compare", "metric", "process"]),
    _tpl(id="history-timeline", name="Түүх · Он цагийн хэлхээс", category="Түүх",
         format="16:9  •  1080p", size=[1920, 1080], fade=12, mood="serious",
         recipe="motion-timeline",
         blurb="Он, үйл явдал, үр дагаврыг хэлхээсээр өгүүлэх баримтат өнгө.",
         title="Их Монгол Улсын эхэн үе",
         lines=["1206 онд Их Монгол Улс байгуулагдсан.",
                "Нүүдэлчин аймгууд нэгдсэн төрийн дор цугларсан.",
                "Дараагийн арван жилд худалдааны зам өргөссөн.",
                "Энэ үе тив дамнасан солилцооны эхлэл болсон."],
         accents=["#ffad65", "#f897a8", "#bea5ff", "#83baff"],
         effects=["flow", "orbit", "route", "particles"],
         layouts=["timeline", "story", "process", "story"]),
    _tpl(id="science-process", name="Шинжлэх ухаан · Үйл явц", category="Шинжлэх ухаан",
         format="16:9  •  1080p", size=[1920, 1080], fade=12, mood="calm",
         recipe="motion-timeline",
         blurb="Шалтгаан, алхам, үр дүнг диаграм, долгион, молекулын хэмнэлээр тайлбарлана.",
         title="Фотосинтез хэрхэн явагддаг вэ",
         lines=["Ургамал нарны гэрлийг навчныхаа эсэд шингээнэ.",
                "Эхлээд ус, нүүрсхүчлийн хий навчинд орж ирнэ.",
                "Дараа нь гэрлийн энергиэр глюкоз үүснэ.",
                "Эцэст нь хүчилтөрөгч агаарт ялгарна."],
         accents=["#71e5d1", "#83baff", "#ffad65", "#bea5ff"],
         effects=["waves", "flow", "orbit", "particles"],
         layouts=["diagram", "process", "process", "process"]),
    _tpl(id="education-lesson", name="Боловсрол · Ангийн хичээл", category="Боловсрол",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="bright",
         recipe="kinetic-type",
         blurb="Тодорхойлолт, жишээ, дасгал, дүгнэлттэй хичээлийн бүтэц.",
         title="Бутархай гэж юу вэ",
         lines=["Бутархай бол бүхэл зүйлийн нэг хэсгийг илэрхийлнэ.",
                "Жишээ нь бялууны 3/4 нь гурван хэсгийг авсан гэсэн үг.",
                "Хуваарь хэдэн тэнцүү хэсэгт хуваасныг хэлнэ.",
                "Одоо өөрийн жишээгээр нэг бутархай зохиогоорой."],
         accents=["#83baff", "#71e5d1", "#ffad65", "#f897a8"],
         effects=["particles", "chart", "flow", "action"],
         layouts=["intro", "diagram", "process", "action"]),
    _tpl(id="comparison", name="Харьцуулалт · Өмнө ба дараа", category="Харьцуулалт",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="bright",
         recipe="editorial-split",
         blurb="Хуучин ба шинэ байдлыг хоёр баганаар зэрэгцүүлэн харуулна.",
         title="Гараар vs автомат тайлан",
         lines=["Өмнө нь тайланг гараар нэгтгэхэд бүтэн өдөр ордог байсан.",
                "Харин одоо өгөгдөл автоматаар шинэчлэгдэнэ.",
                "Алдаа өмнөхөөс 70% багассан.",
                "Баг шийдвэрээ илүү хурдан гаргадаг болсон."],
         accents=["#f897a8", "#71e5d1", "#ffad65", "#83baff"],
         effects=["product", "product", "chart", "flow"],
         layouts=["compare", "compare", "metric", "story"]),
    _tpl(id="story-editorial", name="Өгүүлэмж · Баримтат өнгө", category="Өгүүлэмж",
         format="16:9  •  1080p", size=[1920, 1080], fade=24, mood="warm",
         source="editorial", recipe="kinetic-type",
         blurb="Удаан шилжилт, өргөн кадр, хүний өнцөгтэй редакцын өгүүлэмж.",
         title="Тал нутгийн нэг өглөө",
         lines=["Үүрээр малчин өрхийн гэрээс утаа суунаглана.",
                "Хүүхдүүд адуугаа услахаар гол руу алхана.",
                "Нар мандахад тал бүхэлдээ алтан өнгөтэй болно.",
                "Энэ хэмнэл өнөөг хүртэл тасраагүй үргэлжилсээр."],
         accents=["#ffad65", "#f897a8", "#71e5d1", "#bea5ff"],
         effects=["particles", "route", "waves", "orbit"],
         layouts=["story", "story", "story", "story"]),
    _tpl(id="vertical-short", name="Босоо шорт · 9:16", category="Босоо",
         format="9:16  •  1080p", size=[1080, 1920], fade=6, mood="urgent",
         source="reelanvil", recipe="hook-core-payoff",
         blurb="Гар утасны босоо кадрт зориулсан богино, хурдан хэмнэлтэй шорт.",
         title="Нэг минутад ойлгоё",
         lines=["Өнөөдөр нэг санааг л авч үлдье.",
                "Асуудал нь цаг их иддэг жижиг алхмууд.",
                "Шийдэл нь нэг товчоор давтагдах ажлыг хаах.",
                "Яг одоо туршаад үзээрэй."],
         accents=["#71e5d1", "#ffad65", "#83baff", "#f897a8"],
         effects=["particles", "flow", "phone", "action"],
         layouts=["intro", "process", "phone", "action"]),
    _tpl(id="widescreen-brief", name="Өргөн дэлгэц · 16:9 товч", category="Өргөн",
         format="16:9  •  720p", size=[1280, 720], fade=12, mood="calm",
         blurb="Хурлын нээлт, бүтээгдэхүүний товч танилцуулгад зориулсан өргөн кадр.",
         title="Долоо хоногийн товч",
         lines=["Энэ долоо хоногт гурван гол ажил дууссан.",
                "Хэрэглэгчийн сэтгэл ханамж 92% хүрсэн.",
                "Дараагийн алхам бол шинэ зах зээлд гарах."],
         accents=["#83baff", "#71e5d1", "#ffad65"],
         effects=["flow", "chart", "route"],
         layouts=["intro", "metric", "process"]),
    _tpl(id="shutter-liquid-kpi", name="Шаттер · Шингэн KPI", category="Өгөгдөл",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="bright",
         source="shutter", recipe="liquid-fill",
         blurb="Хувийг том тоон дотор хоёр долгионоор дүүргэж харуулна.",
         title="Хэрэглэгчийн сэтгэл ханамж",
         lines=["Энэ сард сэтгэл ханамж 96% хүрсэн.",
                "Өмнөх сард 81% байсан.",
                "Өсөлт 15 нэгжээр нэмэгдсэн."],
         accents=["#ffad65", "#83baff", "#71e5d1"],
         effects=["chart", "chart", "chart"],
         layouts=["metric", "compare", "metric"]),
    _tpl(id="shutter-before-after", name="Шаттер · Өмнө ба дараа гулсагч", category="Харьцуулалт",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="bright",
         source="shutter", recipe="before-after",
         blurb="Гэрэлтсэн гол шугамаар өмнөх ба одоогийн байдлыг зэрэгцүүлнэ.",
         title="Гараар ба автомат урсгал",
         lines=["Өмнө нь тайланг гараар нэгтгэдэг байсан.",
                "Харин одоо самбар өөрөө шинэчлэгдэнэ.",
                "Баг шийдвэрээ илүү хурдан гаргана."],
         accents=["#f897a8", "#71e5d1", "#83baff"],
         effects=["product", "product", "flow"],
         layouts=["compare", "compare", "story"]),
    _tpl(id="shutter-three-step", name="Шаттер · Гурван алхамт гинж", category="Үйл явц",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="calm",
         source="shutter", recipe="three-step",
         blurb="Холбоос шугам асах тусам гурван алхам дараалан тодорно.",
         title="Гурван алхмаар эхлэх",
         lines=["Эхлээд зорилгоо нэг өгүүлбэрээр бичнэ.",
                "Дараа нь үзэгдэл бүрийн зургаа сонгоно.",
                "Эцэст нь яриа, хадмалтайгаа экспортлоно."],
         accents=["#83baff", "#71e5d1", "#ffad65"],
         effects=["flow", "flow", "action"],
         layouts=["process", "process", "action"]),
    _tpl(id="blindtech-atom", name="Блайндтек · Гэрэлт атом", category="Шинжлэх ухаан",
         format="16:9  •  1080p", size=[1920, 1080], fade=12, mood="calm",
         source="blindtech", recipe="3d-orbit",
         blurb="Цөм, электрон давхарга, валентын электроныг гэрэлт тойрог замаар үзүүлнэ.",
         title="Натрийн атом",
         lines=["Натрийн цөмд 11 протон бий.",
                "Электронууд 2, 8, 1 гэсэн давхаргаар байрлана.",
                "Гаднах нэг электрон салбал эерэг ион үүснэ."],
         accents=["#83baff", "#71e5d1", "#ffad65"],
         effects=["orbit", "orbit", "particles"],
         layouts=["diagram", "diagram", "diagram"]),
    _tpl(id="blindtech-bars", name="Блайндтек · 3D баганан график", category="Өгөгдөл",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="serious",
         source="blindtech", recipe="bars-3d",
         blurb="Жилийн орлогыг өсөн нэмэгдэх баганаар харуулна.",
         title="Таван жилийн орлого",
         lines=["2022 онд орлого 0.8 сая төгрөг байлаа.",
                "2024 онд 1.9 сая төгрөгт хүрэв.",
                "2026 онд 3.2 сая төгрөг болж өссөн."],
         accents=["#ffad65", "#71e5d1", "#83baff"],
         effects=["chart", "chart", "chart"],
         layouts=["metric", "metric", "metric"]),
    _tpl(id="blindtech-isometric", name="Блайндтек · Изометр тайлбар", category="Технологи",
         format="16:9  •  1080p", size=[1920, 1080], fade=12, mood="bright",
         source="blindtech", recipe="3d-showcase",
         blurb="Сүлжээ, төхөөрөмж, өгөгдлийн урсгалыг изометр бүтэцтэйгээр тайлбарлана.",
         title="Интернэт утсанд хэрхэн хүрдэг вэ",
         lines=["Өгөгдөл эхлээд үүлэн серверээс гарна.",
                "Дараа нь сүлжээний зангилаагаар дамжина.",
                "Эцэст нь утасны апп дээр харагдана."],
         accents=["#83baff", "#71e5d1", "#bea5ff"],
         effects=["orbit", "route", "phone"],
         layouts=["diagram", "process", "phone"]),
    _tpl(id="reelanvil-hook", name="Рийлэнвил · Босоо дэгээ, цөм, төгсгөл", category="Босоо",
         format="9:16  •  1080p", size=[1080, 1920], fade=6, mood="urgent",
         source="reelanvil", recipe="hook-core-payoff",
         blurb="Босоо шортын дэгээ, гол санаа, төгсгөлийн гурван цохилт.",
         title="Код яаж богино видео бүтээдэг вэ",
         lines=["Нэг санааг эхний хоёр секундэд хэл.",
                "Дараа нь гол алхмаа нэг дэлгэцэд багтаа.",
                "Төгсгөлд үзэгчийг яг одоо туршихыг урь."],
         accents=["#83baff", "#71e5d1", "#f897a8"],
         effects=["particles", "flow", "action"],
         layouts=["intro", "process", "action"]),
    _tpl(id="justship-focus", name="Жастшип · Төвлөрлийн долоо хоног", category="Бүтээгдэхүүн",
         format="9:16  •  1080p", size=[1080, 1920], fade=12, mood="calm",
         source="justship", recipe="focus-week",
         blurb="Утасны дэлгэц, долоо хоногийн багана, тайван ландшафттай бүтээгдэхүүний шорт.",
         title="Долоо хоногийн төвлөрөл",
         lines=["Өдөр бүр нэг зорилгодоо төвлөр.",
                "Энэ долоо хоногт 300 минут төвлөрсөн.",
                "Жижиг хэмнэл том үр дүн авчирна."],
         accents=["#ffad65", "#bea5ff", "#71e5d1"],
         effects=["phone", "chart", "particles"],
         layouts=["phone", "metric", "story"]),
    _tpl(id="manim-explainer", name="Маним · Хичээлийн слайд", category="Боловсрол",
         format="16:9  •  1080p", size=[1920, 1080], fade=6, mood="calm",
         source="manim-talk", recipe="3d-orbit",
         blurb="Хар хөх дэвсгэр, нэг тод өнгө, алхамт самбартай хичээлийн слайд.",
         title="Шугаман функц гэж юу вэ",
         lines=["Шугаман функц тогтмол хурдаар өөрчлөгдөнө.",
                "График нь шулуун шугам болж харагдана.",
                "Налуу нь нэг алхамд хэрхэн өөрчлөгдөхийг хэлнэ."],
         accents=["#71e5d1", "#83baff", "#ffad65"],
         effects=["flow", "chart", "particles"],
         layouts=["diagram", "metric", "diagram"]),
)

BY_ID = {item["id"]: item for item in CATALOG}


def catalog():
    rows = []
    for item in CATALOG:
        source = SOURCES[item["source"]]
        rows.append(dict(id=item["id"], name=item["name"], category=item["category"],
                         format=item["format"], size=list(item["size"]), blurb=item["blurb"],
                         mood=item["mood"], scenes=len(item["lines"]), recipe=item["recipe"],
                         accent=item["accents"][0], source=source["name"],
                         license=source["license"], url=source["url"]))
    return rows


def apply(template_id):
    from mongolian import understand
    from workspace import fresh

    item = BY_ID.get(template_id)
    if not item:
        raise ValueError("Загвар олдсонгүй.")
    doc = fresh(item["title"], item["lines"])
    doc.update(size=list(item["size"]), fade=item["fade"], template=item["id"],
               mood=item["mood"], recipe=item["recipe"])
    for i, scene in enumerate(doc["scenes"]):
        understood = understand(item["title"], item["lines"][i], i, len(item["lines"]))
        scene.update(
            title=_heading(item, i, understood),
            subtitle=item["lines"][i],
            effect=item["effects"][i],
            accent=item["accents"][i] if i < len(item["accents"]) else COLORS[i % len(COLORS)],
            layout=item["layouts"][i],
            mood=item["mood"],
            template=item["id"],
            recipe=item["recipe"],
            metric=understood["metric"],
            year=understood["year"],
            steps=understood["steps"],
            icon=understood["icon"] if understood["icon"] != "chart" else "coin",
        )
    return deepcopy(doc)


def _heading(item, index, understood):
    title = str(understood.get("title") or "").strip()
    metric = str(understood.get("metric") or "").strip()
    year = str(understood.get("year") or "").strip()
    layout = item["layouts"][index]
    numeric = bool(re.fullmatch(r"[\d\s.,%]+", title or ""))
    if layout not in ("metric", "timeline") and not numeric and title not in {metric, year}:
        return (metric or year or title)[:80]
    line = item["lines"][index]
    label = line
    if metric:
        label = re.sub(re.escape(metric) + r"\S*", " ", label)
    if year:
        label = re.sub(re.escape(year) + r"\s*он(?:д|ы)?", " ", label)
    label = re.sub(r"\d+(?:[.,]\d+)?\s*%?\S*", " ", label)
    words = [word.strip(".,!?:;-") for word in label.split()
             if any("\u0400" <= ch <= "\u04ff" for ch in word) and not word.startswith("-")]
    heading = " ".join(words[:5]).strip(" .,!?:;")
    if heading:
        heading = heading[0].upper() + heading[1:]
    if year and heading:
        heading = year + " · " + heading
    return (heading or item["title"])[:80]
