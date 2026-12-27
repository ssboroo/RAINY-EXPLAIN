"""Additional hand-translated source cues; timings match pinned upstream demos."""
EXTRA_CAPTIONS = {
    "exploded-3d": (
        (.18,3.62,"Why does a liquid-cooled node need fans?","Шингэн хөргөлттэй тооцоолох зангилаанд яагаад сэнс хэрэгтэй вэ?"),
        (3.72,7.92,"Coolant carries heat away from the chips.","Хөргөлтийн шингэн чипийн дулааныг зайлуулна."),
        (8.02,12.92,"The blowers cool the rest of the board with air.","Сэнс хавтангийн үлдсэн хэсгийг агаараар хөргөнө."),
        (13.04,15.78,"Eight memory stacks feed two GPU dies.","Найман санах ойн давхарга хоёр график процессорыг тэжээнэ."),
        (15.84,18.46,"Data crosses the silicon interposer.","Өгөгдөл цахиурын завсрын холбоосоор дамжина."),
        (18.56,21.32,"The vapor chamber spreads heat from the dies.","Уурын камер процессорын дулааныг тараана."),
        (21.38,24,"Copper fins transfer that heat to the coolant.","Зэс хавирга дулааныг хөргөлтийн шингэнд дамжуулна."),
    ),
    "civic-infra-exploded": (
        (.18,3.87,"How does a video cross an ocean?","Видео далайг хэрхэн гаталдаг вэ?"),
        (4.08,6.31,"It starts with a pulse of light.","Бүх зүйл гэрлийн импульсээс эхэлнэ."),
        (6.36,8.91,"A buried line takes it to the coast.","Газар доорх шугам түүнийг эрэгт хүргэнэ."),
        (9.10,11.45,"Steel wire protects the cable.","Ган утас кабелийг хамгаална."),
        (11.55,13.91,"Glass fibers carry the light.","Шилэн утас гэрлийг дамжуулна."),
        (14.08,16.42,"The cable runs along the seabed,","Кабель далайн ёроолоор үргэлжилж,"),
        (16.48,18.91,"all the way across the Atlantic.","Атлантын далайг нэвт гатална."),
        (19.08,21.40,"On the far shore, a local network","Нөгөө эрэгт орон нутгийн сүлжээ"),
        (21.46,23.94,"delivers the video to your screen.","видеог таны дэлгэцэд хүргэнэ."),
    ),
    "structural-load-sketch": (
        (.12,3.92,"What keeps a retaining wall upright?","Тулгуур ханыг юу тогтоон барьдаг вэ?"),
        (4.12,7.92,"Soil pushes harder as depth increases.","Гүн нэмэгдэхэд хөрсний даралт ихэснэ."),
        (8.12,11.92,"Shear and bending moment peak at the base.","Хяргах хүч, нугалах момент сууринд хамгийн их байна."),
        (12.12,15.92,"If resistance falls short, the wall slides.","Эсэргүүцэл хүрэлцэхгүй бол хана гулгана."),
        (16.12,19.92,"The wall can also tip about its toe.","Хана мөн суурийн урд ирмэгээрээ хөмөрч болно."),
        (20.12,23.92,"Soil on the heel helps hold the wall down.","Арын суурь дээрх хөрсний жин ханыг тогтоон барина."),
    ),
    "industrial-flow-cutaway": (
        (0,3.6,"How does one tower separate crude oil?","Нэг цамхаг түүхий нефтийг хэрхэн ялгадаг вэ?"),
        (3.6,7.6,"Heated crude enters as a mix of liquid and vapor.","Халаасан нефть шингэн, уурын холимог хэлбэрээр орно."),
        (7.6,11.6,"Vapor bubbles through holes in each tray.","Уур тосгуур бүрийн нүхээр хөөсөрч дээшилнэ."),
        (11.6,15.8,"Higher up, the vapor cools and some condenses.","Дээшлэх тусам уур хөрч, зарим нь шингэрнэ."),
        (15.8,19.9,"A side pipe draws off some of the liquid.","Хажуугийн хоолой шингэний хэсгийг гаргана."),
        (19.9,24,"Lighter fractions collect higher in the tower.","Хөнгөн фракцууд цамхгийн дээд хэсэгт хуримтлагдана."),
    ),
    "clinical-procedure-3d": (
        (0,5,"The surgeon opens the abdomen and then the uterus.","Мэс засалч хэвлийн хөндий, дараа нь умайг нээнэ."),
        (5,8.3,"The baby’s head comes through the opening.","Хүүхдийн толгой нээлхийгээр гарч ирнэ."),
        (8.3,14,"The team supports the baby as they lift the body out.","Баг хүүхдийг түшин, биеийг нь гаргана."),
        (14,19,"The team clamps the umbilical cord before cutting it.","Эмч нар хүйг таслахаас өмнө хавчина."),
        (19,24,"After the placenta is out, the surgeon closes the incisions.","Ихэс гарсны дараа мэс засалч зүслэгүүдийг хаана."),
    ),
    "cosmos-ambient-odyssey": (
        (0,4.15,"Beyond the Observable Universe","Ажиглагдах ертөнцөөс цааш"),
        (6.6,10.8,"Spiral arm","Мушгиа салаа"),
        (13.7,17,"Galaxy cluster","Галактикийн бөөгнөрөл"),
        (17,19.8,"Cosmic void","Сансрын хоосон орон зай"),
        (20.85,24,"The observable universe","Ажиглагдах ертөнц"),
    ),
    "speculative-ship-systems": (
        (0,4.6,"Can the Kestrel’s Q-drive really double its thrust?","Төсөөллийн Кестрелийн Q хөдөлгүүр түлхэлтийг үнэхээр хоёр дахин нэмэх үү?"),
        (4.6,9.4,"Under the armor, one core feeds two separate coils.","Гадна бүрхүүл дор нэг цөм хоёр тусдаа ороомогт энерги өгнө."),
        (9.4,14.4,"In cruise, the coils take turns firing.","Энгийн нислэгт ороомгууд ээлжлэн ажиллана."),
        (14.4,19.6,"Switch to boost and both fire together. That doubles the thrust.","Хурдасгах горимд хоёулаа зэрэг ажиллаж, түлхэлт хоёр дахин нэмэгдэнэ."),
        (19.6,24,"The catch? The same charge lasts half as long.","Гэхдээ ижил цэнэг хоёр дахин богино хугацаанд дуусна."),
    ),
    "canon-ship-turntable": (
        (0,2.8,"Meet the Magpie.","Мэгпайтай танилц."),
        (2.8,5.45,"Why put a cargo tug on stilts?","Ачаа зөөгчид яагаад урт тулгуур хөл хэрэгтэй вэ?"),
        (5.72,7.88,"See that latch under the belly?","Доод талын түгжээг харав уу?"),
        (7.88,9.85,"That’s the entire cargo bay.","Энэ нь ачааны тасалгааг бүхэлд нь эзэлнэ."),
        (10.12,12.65,"The legs give it three metres of clearance.","Хөл нь гурван метрийн зай гаргана."),
        (12.65,15.45,"The pod stands 2.6 metres tall.","Ачааны сав 2.6 метр өндөр."),
        (15.72,18.08,"Slide the pod between the feet.","Савыг тулгуур хөлнүүдийн хооронд байрлуулна."),
        (18.08,20.28,"The tug kneels forty centimetres…","Зөөгч 40 сантиметр доошилно…"),
        (20.48,24,"and takes the whole box with it.","ингээд савыг бүхэлд нь авна."),
    ),
}
EXTRA_LABELS={
    "exploded-3d":{
        "The compute node":"Тооцоолох зангилаа","Coolant path":"Хөргөлтийн зам","Under the blowers":"Сэнсний доор","Thermal cross-section":"Дулааны зүсэлт",
        "Why does a liquid-cooled node":"Шингэн хөргөлттэй зангилаанд","need fans?":"яагаад сэнс хэрэгтэй вэ?",
        "Coolant carries heat":"Хөргөлтийн шингэн дулааныг","away from the chips.":"чипээс зайлуулна.",
        "The blowers cool":"Сэнс хөргөнө","the rest of the board with air.":"хавтангийн үлдсэн хэсгийг агаараар.",
        "Eight memory stacks":"Найман санах ойн давхарга","feed two GPU dies.":"хоёр GPU-д өгөгдөл дамжуулна.",
        "The vapor chamber":"Уурын камер","spreads heat from the dies.":"процессорын дулааныг тараана.",
        "Copper fins transfer that heat":"Зэс хавирга дулааныг","to the coolant.":"хөргөлтийн шингэнд дамжуулна.",
    },
    "civic-infra-exploded":{"How it works":"Хэрхэн ажилладаг вэ?","Under the street":"Гудамжны доор","Inside the cable":"Кабелийн дотор","Across the Atlantic":"Атлантыг гатлах","Back on land":"Дахин газар дээр"},
    "structural-load-sketch":{"RETAINING":"ТУЛГУУР","WALLS":"ХАНА","LATERAL":"ХАЖУУГИЙН","PRESSURE":"ДАРАЛТ","SHEAR &":"ХЯРГАХ ХҮЧ","MOMENT":"МОМЕНТ","SLIDING":"ГУЛСАХ","FAILURE":"ЭВДРЭЛ","OVERTURNING":"ХӨМРӨХ","SOIL":"ХӨРС","WEIGHT":"ЖИН"},
    "industrial-flow-cutaway":{"Separation":"Ялгалт","Hot feed":"Халуун оролт","Vapor":"Уур","Cooling":"Хөргөлт","Side draw":"Хажуугийн гаргалт","Fractions":"Фракцууд"},
    "clinical-procedure-3d":{"The incision":"Зүслэг","Delivery":"Төрөлт","The cord":"Хүй","Closure":"Хаалт",
        "The surgeon opens the abdomen":"Мэс засалч хэвлийг","and then the uterus.":"дараа нь умайг нээнэ.",
        "The baby’s head comes":"Хүүхдийн толгой","through the opening.":"нээлхийгээр гарна.",
        "The team supports the baby":"Баг хүүхдийг түшин,","as they lift the body out.":"биеийг нь гаргана.",
        "The team clamps the umbilical cord":"Эмч нар хүйг хавчиж","before cutting it.":"дараа нь тасална.",
        "After the placenta is out,":"Ихэс гарсны дараа,","the surgeon closes the incisions.":"мэс засалч зүслэгүүдийг хаана."},
    "cosmos-ambient-odyssey":{"The horizon":"Хаяа","A spiral galaxy":"Мушгиа галактик","The cosmic web":"Сансрын тор","≈ 93 billion light-years":"Ойролцоогоор 93 тэрбум гэрлийн жил"},
    "canon-ship-turntable":{"Why the long legs?":"Яагаад урт хөлтэй вэ?","Look underneath.":"Доод талыг хар.","Will it fit?":"Багтах уу?","Down a little…":"Бага зэрэг доош…","Who needs a crane?":"Өргөгч хэрэгтэй юу?"},
    "bio-cellular-micro":{"Behind the stomach":"Ходоодны ард","Pancreatic tissue":"Нойр булчирхайн эд","Inside an acinus":"Ацинусын дотор","Pancreatic duct":"Нойр булчирхайн суваг","Duodenum":"Арван хоёр нугалаа гэдэс","The full route":"Бүрэн зам"},
    "amerra-medical-3d":{"Nasal cavity":"Хамрын хөндий","Metered spray":"Хэмжээст шүршигч","Nasal passage":"Хамрын суваг","Inside the nose":"Хамрын дотор","Mucosal lining":"Салст бүрхүүл"},
    "astrum-space-odyssey":{"Jupiter":"Бархасбадь","Saturn":"Санчир","High-gain antenna":"Өндөр өсгөлттэй антенн","The return signal":"Буцах дохио","Interstellar space":"Од хоорондын орон зай"},
}

# These source scripts specify narration but not exact per-word cue timestamps;
# cue intervals are aligned to the original chapter boundaries. They are
# complete text translations, not claimed as exact timed source subtitles.
EXTRA_UNTIMED = {
    "blackhole-glsl":(
        (0,5,"Falling toward a black hole, would you see the gas behind it?","Хар нүх рүү унахдаа ард нь байгаа хийг харж чадах уу?"),
        (5,11,"The band in front and the arch above belong to the same disk.","Урд талын зурвас, дээрх нум нэг дискний хэсэг юм."),
        (11,16,"Gravity bends light from the far side up and over the black hole.","Таталцал цаад талын гэрлийг хар нүхний дээгүүр нугална."),
        (16,19,"Gas moving toward us looks brighter and bluer than gas moving away.","Бидэн рүү хөдөлж буй хий илүү тод, хөхөвтөр харагдана."),
        (19,24,"At the center, we see a shadow. As we fall, it fills our view.","Төвд сүүдэр харагдана. Унах тусам харах орон зайг дүүргэнэ."),
    ),
    "bio-cellular-micro":(
        (0,4.5,"Behind the stomach lies the pancreas.","Ходоодны ард нойр булчирхай байрлана."),
        (4.5,8.5,"Its surface is divided into small lobules.","Гадаргуу нь жижиг хэсгүүдэд хуваагдсан."),
        (8.5,13.5,"Inside, clusters of cells called acini release digestive secretions into tiny ducts.","Ацинус хэмээх эсийн бөөгнөрөл хоол боловсруулах шүүрлийг жижиг сувгуудад ялгаруулна."),
        (13.5,24,"These join the main pancreatic duct, which delivers the fluid to the first part of the small intestine, the duodenum.","Тэд үндсэн сувагт нийлж, шингэнийг нарийн гэдэсний эхний хэсэг болох арван хоёр нугалаа гэдсэнд хүргэнэ."),
    ),
    "wealth-scale-skyscraper":(
        (0,6.8,"How many cubes make a billion? Each cube stands for a million dollars.","Нэг тэрбумд хэдэн шоо хэрэгтэй вэ? Шоо бүр нэг сая долларыг төлөөлнө."),
        (6.8,13.8,"Ten cubes make ten million. A hundred make a hundred million.","Арван шоо арван сая, зуун шоо зуун сая болно."),
        (13.8,24,"Now stack forty on each floor. Twenty-five floors take a thousand cubes. One billion dollars.","Давхар бүрт 40 шоо өрнө. 25 давхарт 1000 шоо орно. Энэ нь нэг тэрбум доллар."),
    ),
    "hoog-3d-monolith":(
        (0,4.5,"This ship is too tall for the bridge.","Энэ хөлөг гүүрний доогуур гарч чадахааргүй өндөр."),
        (4.5,9,"Watch the cables at the top of each tower.","Цамхаг бүрийн оройн татлагыг ажиглаарай."),
        (9,14,"As the counterweights descend, the whole road rises.","Тэнцвэржүүлэгч жин доошлоход зам бүхэлдээ дээшилнэ."),
        (14,19,"The mast slips beneath the span.","Хөлгийн шураг гүүрний доогуур нэвтэрнэ."),
        (19,24,"Once the stern clears the bridge, the road drops back into place.","Хөлгийн хойд хэсэг өнгөрмөгц зам буцаад байрандаа орно."),
    ),
    "pharma-moa-whiteboard":(
        (0,4,"How does famotidine reduce stomach acid?","Фамотидин ходоодны хүчлийг хэрхэн багасгадаг вэ?"),
        (4,10,"ECL cells release histamine. It binds to H2 receptors on parietal cells.","ECL эс гистамин ялгаруулна. Энэ нь хучаас эсийн H2 рецепторт холбогдоно."),
        (10,14,"That signal raises cyclic AMP and stimulates acid secretion.","Энэ дохио циклик AMP-ийг нэмэгдүүлж, хүчил ялгаруулалтыг идэвхжүүлнэ."),
        (14,18,"Famotidine competes with histamine for the same receptor.","Фамотидин тэр рецепторт холбогдохын тулд гистаминтай өрсөлдөнө."),
        (18,24,"With fewer histamine signals, parietal cells secrete less acid.","Гистамины дохио багасахад хучаас эсүүд бага хүчил ялгаруулна."),
    ),
    "organ-physiology-anim":(
        (0,6,"Red blood cells carry oxygen from the lungs to the tissues.","Цусны улаан эсүүд хүчилтөрөгчийг уушгиас эдүүдэд хүргэнэ."),
        (6,12,"In a separated blood sample, plasma sits above the red cells.","Ялгасан цусны дээжид сийвэн улаан эсийн дээр байрлана."),
        (12,18,"In the leg, blood flows up the saphenous vein.","Хөлөнд цус арьсан доорх венийн судсаар дээш урсана."),
        (18,24,"A valve opens to let blood through, then closes to prevent backflow.","Хавхлага цусыг нэвтрүүлэхээр нээгээд, буцах урсгалыг хаана."),
    ),
}
EXTRA_CAPTIONS["dopamine-brain-spike"]=(
    (0,4,"Dopamine carries signals between nerve cells.","Допамин мэдрэлийн эсүүдийн хооронд дохио дамжуулна."),
    (4,8,"A vesicle fuses with the membrane and releases dopamine.","Цэврүү мембрантай нийлж допамин ялгаруулна."),
    (8,12,"Dopamine binds to receptors on the receiving cell.","Допамин хүлээн авагч эсийн рецепторт холбогдоно."),
    (12,16,"Transporters take dopamine back into the sending cell.","Тээвэрлэгчид допаминыг дамжуулагч эс рүү буцаана."),
    (16,20,"In this model, a reward produces a brief spike and a dip.","Энэ загварт урамшуулал богино өсөлт, дараа нь бууралт үүсгэнэ."),
    (20,24,"The effort curve rises more slowly and stays above baseline longer.","Хүчин чармайлтын муруй удаан өсөж, суурь түвшнээс удаан хугацаанд өндөр байна."),
)
EXTRA_LABELS["dopamine-brain-spike"]={
    "Dopamine Reward Pathway":"Допамины урамшууллын зам","Release":"Ялгаралт","Binding":"Холбогдолт","Reuptake":"Буцаан шингээлт","Reward spike":"Урамшууллын оргил","Effort and reward":"Хүчин чармайлт ба урамшуулал",
    "Dopamine carries signals":"Допамин дохио дамжуулна","between nerve cells.":"мэдрэлийн эсүүдийн хооронд.",
    "A vesicle fuses with the membrane":"Цэврүү мембрантай нийлж","and releases dopamine.":"допамин ялгаруулна.",
    "Dopamine binds to receptors":"Допамин рецепторт холбогдоно","on the receiving cell.":"хүлээн авагч эс дээр.",
    "Transporters take dopamine":"Тээвэрлэгчид допаминыг","back into the sending cell.":"дамжуулагч эс рүү буцаана.",
    "In this model, a reward produces":"Энэ загварт урамшуулал үүсгэнэ","a brief spike and a dip.":"богино өсөлт ба бууралт.",
    "The effort curve rises more slowly":"Хүчин чармайлтын муруй удаан өснө","and stays above baseline longer.":"суурь түвшнээс удаан өндөр байна."
}
