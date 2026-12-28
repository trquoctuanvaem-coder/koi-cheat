"""Catalog tướng / skin Liên Quân Mobile 1.64.1 (nhúng tĩnh, chỉ stdlib).

Nguồn: tools/_agentB_/out/heroskin_catalog.csv (ResHeroSkin 1.64.1).
API:
    get_skins(hero_id) -> list[dict]   # index = tham số skinId của CSkinInfo.GetHeroSkin(heroId, index)
    get_hero_name(hero_id) -> str
    all_skins(hero_id) -> list[dict]   # alias của get_skins
    list_heroes() -> list[dict]        # [{"hero_id", "name", "skin_count"}, ...]

Ghi chú:
- Bỏ skin rỗng / không dịch ([ex], [ex][DNT], [ex]未命名, tên toàn số).
- awake=True được suy ra từ catalog: features ghi "giác tỉnh"/"thức tỉnh"
  hoặc biến thể Thức tỉnh index >= 33 (Butterfly 33-38, Nakroth 33-37); còn lại False.
- Tên tướng lấy từ CSV (tiếng Việt/Anh/Trung có sẵn); mã [ex]/[Thử nghiệm] được
  làm sạch, nếu vẫn không có tên thì fallback "Hero <id>".
"""

from __future__ import annotations

__all__ = [
    "get_skins", "all_skins", "get_hero_name", "list_heroes",
    "HERO_COUNT", "SKIN_COUNT",
]

# Mỗi hero: (hero_name, "index|skin_name|skin_id|awake;...")
_DATA: dict[int, tuple[str, str]] = {
    105: ('Toro', '0|Mặc định|10500|0;1|Đặc cảnh NYPD|10501|0;2|Trung phong cắm|10502|0;3|Thần thoại Hy Lạp|10503|0;4|Ngưu hải vương|10504|0;5|Bạch mao ngưu|10505|0;6|Tử Lôi Thần Ngưu|10506|0;7|Hiểm họa hỗn mang|10507|0;8|Trâu siêu tốc|10508|0;10|Khiêu chiến|10510|0'),
    106: ('Krixi', '0|Mặc định|10600|0;2|Xứ sở thần tiên|10602|0;3|Tiệc bãi biển|10603|0;4|Cô tiên thỏ|10604|0;5|Phó văn nghệ|10605|0;6|Tiểu yêu nữ|10606|0;7|Hồ thiên nga|10607|0;8|Thần thoại Hy Lạp|10608|0;9|Thủy thủ|10609|0;11|Lốc xoáy kinh hoàng Tatsumaki|10611|0;13|Nàng tiên nổi loạn|10613|0;15|Tiểu hồng mai|10615|0;17|Quán quân|10617|0;18|Kimono|10618|0;20|Phù thủy thời không|10620|0;21|Uyên Ương mộng điệp|10621|0;22|Cổ Hoàng Tiên Linh|10622|0'),
    107: ('Zephys', '0|Mặc định|10700|0;1|Oán linh|10701|0;3|Hiệp sĩ bí ngô|10703|0;4|Dung nham|10704|0;5|Siêu việt|10705|0;6|Phi thương|10706|0;7|Tư lệnh viễn chinh|10707|0;8|Hắc vô thường|10708|0;9|Inosuke Hashibira|10709|0;11|Đầu bếp Sashimi|10711|0;12|Nghệ nhân đồ chơi|10712|0;14|Kỷ Nguyên Hổ Phách|10714|0;15|Đại ca đường phố|10715|0;16|Lãnh chúa băng|10716|0'),
    108: ('Gildur', '0|Mặc định|10800|0;1|Tiệc bãi biển|10801|0;2|Phượt thủ|10802|0;3|Đại gia học viện|10803|0;4|Đại võ sư|10804|0;5|Thuyền trưởng râu bạc|10805|0;6|Bác học thiên tài|10806|0;7|Phù thủy Ba Tư|10807|0;9|Xích Long|10809|0;11|PASULOL|10811|0;12|Jiji|10812|0'),
    109: ('Veera', '0|Mặc định|10900|0;1|Cô giáo hắc ám|10901|0;2|Góa phụ giả kim|10902|0;3|Nàng dơi tuyết|10903|0;4|Y tá bạo loạn|10904|0;5|Thiên nga đen|10905|0;6|Vũ hội bóng đêm|10906|0;7|Kimono|10907|0;8|Vũ điệu samba|10908|0;10|Đánh cắp trái tim|10910|0;11|Dơi hắc ám|10911|0;12|A.I love you|10912|0;13|Bách hoa tiên nữ|10913|0;14|Phù thủy Hội họa|10914|0;15|Thất Sát - Thượng Sinh|10915|0;16|My Melody‘s Love|10916|0;17|Momo|10917|0;19|Phù thủy Graffiti|10919|0'),
    110: ('Kahlii', '0|Mặc định|11000|0;1|Cô dâu hắc ám|11001|0;3|Quàng khăn đỏ|11003|0;4|Kim cô giáo chủ|11004|0;5|Siêu đầu bếp|11005|0;6|Vũ hội bóng đêm|11006|0;7|Tử Điệp|11007|0;8|Robot hộ lý|11008|0;9|Rối nước Thủy đình|11009|0;10|Linh Hoa thần nữ|11010|0;11|Oán nữ Tai ương|11011|0'),
    111: ('Violet', '0|Mặc định|11100|0;1|Nữ hoàng pháo hoa|11101|0;2|Nữ đặc cảnh|11102|0;3|Phi công trẻ|11103|0;4|Mèo siêu quậy|11104|0;5|Tiệc bãi biển|11105|0;6|Phó học tập|11106|0;7|Thứ nguyên vệ thần|11107|0;8|Pháo hoa Neon|11108|0;9|Đặc dị|11109|1;10|Vợ người ta|11110|0;11|Tay súng siêu phàm|11111|0;12|Huy chương vàng|11112|0;13|Huyết ma thần|11113|0;14|Lam tước|11114|0;15|Thần Long tỷ tỷ|11115|0;16|DJ Câu hồn|11116|0;17|Hoa thủy tiên|11117|0;19|Vọng nguyệt Long Cơ|11119|0;20|Nobara Kugisaki|11120|0;21|Nữ quản thú|11121|0;22|ECHO|11122|0;23|Cloud Heaven|11123|0'),
    112: ('Yorn', '0|Mặc định|11200|0;1|Cung thủ bóng đêm|11201|0;3|Đặc nhiệm SWAT|11203|0;4|Phá Vân tiễn|11204|0;5|Long thần soái|11205|0;6|Nam thần giáng sinh|11206|0;7|Soái ca học đường|11207|0;8|Thần thoại Hy Lạp|11208|0;9|Lục nguyệt cung|11209|0;11|Soái ca bãi biển|11211|0;12|Vệ Binh ngân hà|11212|0;13|Giao long|11213|0;14|Ký giả diệu kỳ|11214|0;15|Conan Edogawa|11215|0;16|Thương nhân sa mạc|11216|0;17|Thiên Tiễn Phán Quyết|11217|0'),
    113: ('Chaugnar', '0|Mặc định|11300|0;1|Ác mộng sinh hóa|11301|0;2|Quang vinh|11302|0;3|Quang vinh|11303|0;4|Quân cảnh|11304|0;7|Ác mộng Arcade|11307|0;8|Siêu cấp Pizza|11308|0'),
    114: ('Omega', '0|Mặc định|11400|0;1|Hộ vệ ba bích|11401|0;2|Người máy xanh|11402|0;3|Cỗ máy siêu tốc|11403|0;4|Hộ vệ ba bích|11404|0;5|Hộ vệ Carano|11405|0;6|Sứ Thanh Hoa|11406|0;7|Samurai Cơ Hóa|11407|0;8|Khởi Nguyên|11408|0'),
    115: ('Jinna', '0|Mặc định|11500|0;1|Đại tư tế|11501|0;2|Dạ xoa vương|11502|0;3|Hỏa nhãn ma vương|11503|0;4|Kim quang thánh đồ|11504|0;6|Kim giác|11506|0;7|Ma thuật sĩ|11507|0;8|Mafia|11508|0'),
    116: ('Butterfly', '0|Mặc định|11600|0;1|Xuân nữ ngổ ngáo|11601|0;2|Thủy thủ|11602|0;3|Teen nữ công nghệ|11603|0;4|Nữ quái nổi loạn|11604|0;5|Quận chúa đế chế|11605|0;6|Đông êm đềm|11606|0;7|Phượng cửu thiên|11607|0;8|Cẩm y vệ: Chu tước|11608|0;10|Asuna Tia Chớp|11610|0;11|Stacia|11611|0;13|Gánh anh đến cùng|11613|0;14|Kim Ngư thần nữ|11614|0;16|Nữ thần Khởi nguyên|11616|0;18|Tình yêu nổi loạn|11618|0;19|Rockgirl Siêu Đẳng|11619|0;20|Bình Minh Tận Thế|11620|0;21|Ninh Tần|11621|0;22|Thỏ may mắn|11622|0;33|Ánh sáng 1|11633|1;34|Nữ quái nổi loạn|11634|1;35|Nữ quái nổi loạn|11635|1;36|Nữ quái nổi loạn|11636|1;37|Nữ quái nổi loạn|11637|1;38|Nữ quái nổi loạn|11638|1'),
    117: ('Ormarr', '0|Mặc định|11700|0;1|Cựu chiến binh|11701|0;3|Thông thỏa thích|11703|0;4|Giáo viên thể hình|11704|0;5|Ông chủ KFC|11705|0;6|CĐV Cuồng nhiệt|11706|0;7|Quỷ vệ|11707|0;8|Chuyện của nhà nông|11708|0'),
    118: ('Alice', '0|Mặc định|11800|0;1|Nhà chiêm tinh|11801|0;2|Phi hành gia|11802|0;3|Bé gấu tuyết|11803|0;4|Xứ sở thần tiên|11804|0;5|Dạ hội|11805|0;6|Tiểu quỷ bí ngô|11806|0;7|Bé du xuân|11807|0;8|Quân nhạc Athanor|11808|0;9|Tiểu tiên tử|11809|0;10|The\xa0Butterfly\xa0Mansion\xa0Girl|11810|0;11|Phi hành gia|11811|0;12|Eternal Sailor Chibi Moon|11812|0;16|Xứ sở diệu kỳ|11816|0;17|Ốc quế tinh nghịch|11817|0;18|Tiên Nữ Mộng Giới|11818|0'),
    119: ('Mganga', '0|Mặc định|11900|0;1|Hề cung đình|11901|0;2|Tiệc bánh kẹo|11902|0;3|Pháp sư mèo|11903|0;4|Nhà hóa học|11904|0;5|Độc toàn thân|11905|0;6|Quái tặc không gian|11906|0;7|Đèn Thần Hậu Đậu|11907|0;8|Doombot Huỷ diệt|11908|0'),
    120: ('Mina', '0|Mặc định|12000|0;1|Tiểu thư đoạt hồn|12001|0;3|Tiệc bánh kẹo|12003|0;4|Kẹo hay ghẹo|12004|0;5|Lưỡi hái hoàng kim|12005|0;6|Đào tạo siêu sao|12006|0;7|Nữ thần Ai Cập|12007|0;8|Linh xà Yêu vũ|12008|0;11|Xích Huyết Diễm Quỷ|12011|0;12|Cẩm y vệ - Kim Ô|12012|0;13|Tiệc bãi biển|12013|0;14|Y tá máu|12014|0'),
    121: ('Marja', '0|Mặc định|12100|0;1|Lam Hải yêu hậu|12101|0;2|Linh xà tư tế|12102|0;3|Hỏa ngọc nữ vương|12103|0;4|Yêu nữ săn mồi|12104|0;5|Chủ hôn|12105|0;6|Phù Quang Mạc Ảnh|12106|0;7|Hi Phi|12107|0;8|Huyết Mẫu Tà Linh|12108|0'),
    122: ('Hero 122', '0|Mặc định|12200|0'),
    123: ('Maloch', '0|Mặc định|12300|0;1|Ác ma địa ngục|12301|0;2|Tiệc hóa trang|12302|0;3|Samurai tử sĩ|12303|0;4|Đại tướng Rô bốt|12304|0;5|Ông kẹ bí ngô|12305|0;6|Ác nhân vô tuyến|12306|0;7|Vũ hội bóng đêm|12307|0;8|Đại ca Mukbang|12308|0;9|Quỷ nhãn ma thể|12309|0;10|Đao phủ Dạ Ưng|12310|0;11|Đại Thiên Tu La|12311|0;12|Đấu Sĩ Đoạt Thẻ|12312|0;13|Bách Tướng Ma Nhân|12313|0'),
    124: ('Ignis', '0|Mặc định|12400|0;1|Hỏa thuật sư|12401|0;2|Quang vinh|12402|0;3|Bắc băng vương|12403|0;4|Thầy tế mặt trời|12404|0;5|Thần mặt trời|12405|0;6|Nguyệt lão|12406|0;7|Vì sao con khóc|12407|0'),
    125: ('Hero 125', '0|Mặc định|12500|0'),
    126: ('Arduin', '0|Mặc định|12600|0;1|Cận vệ hoàng gia|12601|0;2|Quang vinh|12602|0;3|Tà linh hiệp sỹ|12603|0;4|Chiến binh cổ đại|12604|0;5|Đường vào tim em|12605|0;6|Bạch vệ chiến giáp|12606|0;7|Organ cổ quái|12607|0;8|Ngạo Hổ Hàn Đao|12608|0;9|Nhà vô địch|12609|0;10|Cự thần Biển Mây|12610|0'),
    127: ("Azzen'Ka", '0|Mặc định|12700|0;1|Hoàng tử cát|12701|0;2|Linh hồn lữ khách|12702|0;3|Ghẹo hay Kẹo|12703|0;4|Quỷ diện lãng khách|12704|0;5|Quang vinh 2.0|12705|0;6|Giáng sinh "An lành"|12706|0;7|U hồn sa mạc|12707|0;8|Tông đồ thần miếu|12708|0'),
    128: ('Lữ Bố', '0|Mặc định|12800|0;1|Tiệc bãi biển|12801|0;2|Nam vương|12802|0;3|Long kỵ sĩ|12803|0;4|Kỵ sĩ âm phủ|12804|0;5|Đặc nhiệm SWAT|12805|0;6|Tư lệnh Robot|12806|0;7|Hỏa long chiến thần|12807|0;8|Ichigo Kurosaki|12808|0;9|Thần ngọc|12809|0;10|Vũ điệu samba|12810|0;12|Cửu Thiên Lôi Thần|12812|0'),
    129: ('Triệu Vân', '0|Mặc định|12900|0;1|Tiến sĩ thiên tài|12901|0;2|Đoạt mệnh thương|12902|0;3|Quý công tử|12903|0;4|Dũng sĩ đồ long|12904|0;6|Chiến tướng mùa đông|12906|0;7|Kỵ sĩ tận thế|12907|0;8|Cẩm y vệ: Hỏa long|12908|0;10|Thần tài|12910|0;12|Minh Chung Long Đế|12912|0;13|Chiến Thần Vô Song|12913|0;14|Đấu Sĩ Võ Đài|12914|0;15|Phá ma thương|12915|0'),
    130: ('Airi', '0|Mặc định|13000|0;1|Thích khách|13001|0;2|Ninja xanh lá|13002|0;3|Quái xế công nghệ|13003|0;4|Cấm vệ nguyệt tộc|13004|0;5|Kiemono|13005|0;6|Bạch Kiemono|13006|0;7|Phó kiếm đạo|13007|0;8|Tiệc bãi biển|13008|0;9|Mỵ hồ|13009|0;10|Đặc công tử điệp|13010|0;11|Bích Hải thánh nữ|13011|0;12|Lễ hội mùa xuân|13012|0;13|Thánh nữ Xiêm La|13013|0;15|Thứ nguyên Vệ thần|13015|0;17|Ninja ẩm thực|13017|0;18|Búp bê Mộng mị|13018|0;19|Quản lý tài năng|13019|0'),
    131: ('Murad', '0|Mặc định|13100|0;1|Thợ săn tiền thưởng|13101|0;2|M-TP Thần tượng học đường|13102|0;3|Đồ thần đao|13103|0;4|Siêu việt|13104|0;5|Thiên tài sân cỏ|13105|0;6|Điệp viên Anubis|13106|0;7|Đặc dị|13107|0;8|Siêu việt 2.0|13108|0;9|Chí tôn thần kiếm|13109|0;10|Dược sĩ tình yêu|13110|0;11|Byakuya Kuchiki|13111|0;12|Zenitsu Agatsuma|13112|0;13|Thích khách sa mạc|13113|0;14|S - Quang vinh|13114|0;15|Huyết hỏa cuồng đồ|13115|0;16|Tuyệt thế thần binh|13116|0;17|Chiến binh đồ chơi|13117|0;18|Thiên Luân Kiếm Thánh|13118|0;19|Thần Pháo Hoa|13119|0'),
    132: ('Hayate', '0|Mặc định|13200|0;1|Bạch ảnh|13201|0;2|Chiến binh trăng khuyết|13202|0;3|Ngân lang|13203|0;4|Tử thần vũ trụ|13204|0;5|Quỷ diện|13205|0;6|Kim ưng sát thủ|13206|0;7|Bạch lang|13207|0;8|Bạch vô thường|13208|0;9|Bóng người dưới trăng|13209|0;10|Tu Di thánh đế|13210|0;11|Mãnh hổ kim cang|13211|0;12|Thống soái Dạ Ưng|13212|0;13|Siêu đạo chích Kid|13213|0;14|Đầu bếp Yakitori|13214|0;15|Thứ nguyên vệ thần|13215|0'),
    133: ('Valhein', '0|Mặc định|13300|0;1|Hoàng tử quạ|13301|0;2|Vũ khí tối thượng|13302|0;4|Đại công tước|13304|0;6|Số 7 thần sầu|13306|0;7|Khiêu chiến|13307|0;8|Cá mập "nghiêm túc"|13308|0;9|Hoàng tử Băng|13309|0;10|Thần tài|13310|0;11|Xạ thần Kagutsuchi|13311|0;12|S - Quang vinh|13312|0;13|Đệ nhất thần thám|13313|0;14|Thứ nguyên vệ thần|13314|0;15|AW5|13315|0;16|Mã Hành Vạn Lý|13316|0;17|Chiến thần ẩm thực|13317|0'),
    134: ('Skud', '0|Mặc định|13400|0;2|Sơn tặc|13402|0;3|Quang vinh|13403|0;4|Tà linh ma tướng|13404|0;5|Mafia|13405|0;8|Cứu hộ|13408|0;9|VĐV trượt ván|13409|0;10|Quái thần thủy vực|13410|0;11|Nhà thám hiểm|13411|0'),
    135: ('Thane', '0|Mặc định|13500|0;1|Kẻ hủy diệt|13501|0;2|Hiệp sĩ hoàng kim|13502|0;3|Quang vinh|13503|0;4|Mật vụ|13504|0;5|Bác ong bay vừa|13505|0;6|Khoảnh khắc vinh quang|13506|0;7|Dũng sĩ diệt yêu|13507|0'),
    136: ('Ilumia', '0|Mặc định|13600|0;1|Nữ chúa tuyết|13601|0;2|Thần mặt trời|13602|0;3|Hồng hoa hậu|13603|0;4|Thiên nữ Áo dài|13604|0;5|Nữ hoàng khí giới|13605|0;6|Diva nổi loạn|13606|0;7|Ngược dòng thời gian|13607|0;8|Quý cô nhà hát|13608|0;9|Khải Huyền Thiên Hậu|13609|0;10|Trọng tài|13610|0;11|Thụy Mộc liên hoa|13611|0;12|Nộ hải Thiên ngư|13612|0;13|Lưỡng Nghi Long Hậu|13613|0;14|Hải nữ Oán linh|13614|0;15|Shuna|13615|0'),
    137: ('Paine', '0|Mặc định|13700|0;1|Khúc nhạc tử vong|13701|0;2|Phi vụ thế kỷ|13702|0;3|Công tước máu|13703|0;4|Ô Thước đại hiệp|13704|0;5|Tử xà bá tước|13705|0;6|Megumi Fushiguro|13706|0;7|Cửu Sơn Tương Liễu|13707|0;8|Giấc mơ ngọt ngào|13708|0'),
    138: ('Hero 138', '0|Mặc định|13800|0'),
    139: ("Kil'Groth", '0|Mặc định|13900|0;1|Cảnh vệ biển|13901|0;2|Quang vinh|13902|0;3|Chú lính chì|13903|0;4|Càn Nguyên thủ vệ|13904|0;5|Hung thần biển sâu|13905|0;6|Caesar bão tố|13906|0'),
    140: ('Superman', '0|Mặc định|14000|0;1|Chúa tể công lý|14001|0;2|Bất công lý|14002|0'),
    141: ('Lauriel', '0|Mặc định|14100|0;2|Hỏa phượng hoàng|14102|0;3|Phù thủy bí ngô|14103|0;4|Thánh quang sứ|14104|0;5|Hoa khôi giáng sinh|14105|0;6|Lạc thần|14106|0;7|Tinh vân sứ|14107|0;8|Tiệc bãi biển|14108|0;9|Thiên sứ công nghệ|14109|0;10|Phi Thiên|14110|0;11|Thứ nguyên vệ thần|14111|0;13|Vũ khúc hân hoan|14113|0;14|Nữ vương học đường|14114|0;15|Đôi cánh Nguyệt thực|14115|0;16|Nữ vương học đường|14116|0;17|Vũ khúc miêu ảnh|14117|0;18|Thiên nữ Dạ Ưng|14118|0;20|Mã Đằng Cửu Thế|14120|0'),
    142: ('Natalya', "0|Mặc định|14200|0;1|Mị muốn đi chơi|14201|0;2|Nghệ nhân lân|14202|0;3|Quý cô thủy tề|14203|0;4|Phó nháy nhí nhảnh|14204|0;5|Quà quái quỷ|14205|0;6|Nghiệp hỏa yêu hậu|14206|0;7|Băng tâm thần nữ|14207|0;8|Nữ quái công nghệ|14208|0;9|Nghệ sĩ ma mị|14209|0;10|Thần phú quý|14210|0;12|Băng lam nữ soái|14212|0;13|Nguyệt Ảnh Kiếm Tiên|14213|0;14|Kuromi's Heart|14214|0;15|Phù Thủy Bóng Đêm|14215|0"),
    143: ('Hero 143', '0|Mặc định|14300|0'),
    144: ('Taara', '0|Mặc định|14400|0;1|Đại tù trưởng|14401|0;2|Lam Hải chiến nữ|14402|0;3|Hỏa ngọc nữ đế|14403|0;4|Tiệc bãi biển|14404|0;5|Hồng môn đường chủ|14405|0;6|Tư lệnh hải âu|14406|0;7|Nữ chiến binh|14407|0;8|Tà Thần Huyết Phủ|14408|0;10|Hoa hồng đỏ tươi|14410|0;11|Thần chiến tranh|14411|0;12|Shion|14412|0;13|Huyết Nộ Cấm Vệ|14413|0'),
    145: ('Hero 145', '0|Mặc định|14500|0'),
    146: ('Zill', '0|Mặc định|14600|0;1|Lốc địa ngục|14601|0;2|Dung nham|14602|0;3|Cựu thần thiên hà|14603|0;4|Diệt nguyệt tử sĩ|14604|0;5|Thần Mộng Mị|14605|0;6|Phong thần Tu La|14606|0;10|Quái xế|14610|0;11|Con quay gió|14611|0;12|Siêu việt|14612|0;13|Bậc Thầy Sushi|14613|0'),
    147: ('Hero 147', '0|Mặc định|14700|0'),
    148: ('Preyta', '0|Mặc định|14800|0;1|Không tặc|14801|0;2|Băng hỏa long sư|14802|0;3|Phi cơ F1|14803|0;4|Ma độc huyết long|14804|0;5|Bù nhìn xứ Athanor|14805|0'),
    149: ('Xeniel', '0|Mặc định|14900|0;1|Thiên sứ hủy diệt|14901|0;2|Trung vệ thép|14902|0;3|Kim sí điểu|14903|0;4|Ma sứ tận thế|14904|0;5|Tổng lãnh tinh hệ|14905|0;6|Thần thoại Hy Lạp|14906|0;8|Shipper bánh mỳ|14908|0;9|Hóa thân Tengu|14909|0;10|Tay trống ngang tàng|14910|0;11|Cấm vệ|14911|0;12|Đại chiến đỉnh cao|14912|0'),
    150: ('Nakroth', '0|Mặc định|15000|0;1|Chiến binh hỏa ngục|15001|0;2|Quân đoàn địa ngục|15002|0;3|Bboy công nghệ|15003|0;4|Siêu việt|15004|0;5|Khiêu chiến|15005|0;6|Quán quân|15006|0;7|Lôi quang sứ|15007|0;8|Tiệc bãi biển|15008|0;9|Thứ nguyên vệ thần|15009|0;12|Killua|15012|0;13|Quỷ thương Liệp đế|15013|0;14|Producer Tia chớp|15014|0;15|Bạch Diện chiến thương|15015|0;16|Levi|15016|0;17|Đô Thị Truyền Kỳ|15017|0;18|Thiên Lãng Thủy Thần|15018|0;33|Siêu việt|15033|1;34|Siêu việt|15034|1;35|Siêu việt|15035|1;36|Siêu việt|15036|1;37|Siêu việt|15037|1'),
    151: ('Hero 151', '0|Mặc định|15100|0'),
    152: ('Điêu Thuyền', '0|Mặc định|15200|0;1|Nữ vương anh đào|15201|0;2|Tiệc bãi biển|15202|0;3|Nữ y tá|15203|0;4|WaVe|15204|0;5|Hoa hậu|15205|0;6|Phù thủy bí ngô|15206|0;7|Vũ điệu Nghê Thường|15207|0;8|Tà linh pháp trượng|15208|0;9|Mèo công nghệ|15209|0;10|Thần ngọc|15210|0;11|Thất Tịch tiên tử|15211|0;12|Eternal Sailor Moon|15212|0;13|Mối tình đầu|15213|0;16|Tuế Hàn Đỗ Quyên|15216|0;17|Nhật Nguyệt Thánh Linh|15217|0;18|Nữ hoàng âm nhạc|15218|0'),
    153: ('Kaine', '0|Mặc định|15300|0;1|Đôi cánh đại dương|15301|0;2|Dơi địa ngục|15302|0;3|Người dơi|15303|0;4|Chiến binh kim quang|15304|0;5|Thiếu chủ bóng đêm|15305|0;6|Thợ săn chính nghĩa|15306|0'),
    154: ('Yena', '0|Mặc định|15400|0;1|Khuyên bạc|15401|0;2|Thỏ may mắn|15402|0;3|Chiến binh nguyệt tộc|15403|0;4|Hoạt náo viên|15404|0;5|Nữ hoàng thể thao|15405|0;6|Dạ nguyệt thánh nữ|15406|0;7|Giảng viên tình ái|15407|0;8|Nữ cướp biển|15408|0;9|WaVe|15409|0;10|Vũ điệu Giáng Sinh|15410|0;12|Huyền Cửu Thiên|15412|0;13|Trấn Yêu Thần Lộc|15413|0;14|Thần Sứ kiều diễm|15414|0;15|Hoa tiêu Mộng giới|15415|0'),
    155: ('Hero 155', '0|Mặc định|15500|0'),
    156: ('Aleister', '0|Mặc định|15600|0;1|Thiếu niên hắc ám|15601|0;2|Quang vinh|15602|0;3|Quỷ soái nguyệt tộc|15603|0;4|Siêu sao bóng rổ|15604|0;5|Xứ sở thần tiên|15605|0;6|Tư lệnh viễn chinh|15606|0;7|Âm dương sư|15607|0;8|Ảo thuật gia|15608|0;9|Thống lĩnh hỗn mang|15609|0;10|Mật vụ thần thám|15610|0;11|HLV bất bại|15611|0;12|Ác nhân đồ chơi|15612|0;14|S - Quang vinh|15614|0'),
    157: ('Raz', '0|Mặc định|15700|0;2|Đại tù trưởng|15702|0;3|Băng quyền quán quân|15703|0;4|Chiến thần Muay Thái|15704|0;5|Siêu việt|15705|0;6|Siêu cấp tin tặc|15706|0;7|Saitama Cosplay|15707|0;8|Mãnh lôi thần quyền|15708|0;9|MC võ đài|15709|0;10|Bão vũ Cuồng lôi|15710|0;11|Gon|15711|0;12|Lễ hội té nước|15712|0;14|Đại chiến bùng nổ|15714|0'),
    158: ('Hero 158', '0|Mặc định|15800|0'),
    159: ('EX', '0|Mặc định|15900|0;1|Hoa tiêu đại dương|15901|0;2|Môn đồ tập sự|15902|0;3|Nhật Ký Tình Yêu|15903|0;4|Huyễn Ngọc Nhân Ngư|15904|0;5|Mã Khởi Thiên Ca|15905|0'),
    160: ('Hero 160', '0|Mặc định|16000|0'),
    162: ('Kriknak', '0|Mặc định|16200|0;1|Bọ cánh bạc|16201|0;2|Yêu trùng cổ mộ|16202|0;3|ST.L-162|16203|0;4|Bọ cánh cam|16204|0;5|Tử trùng DDos|16205|0;6|Bọ hoàng kim|16206|0;7|Bọ siêu tốc|16207|0'),
    163: ('Ryoma', '0|Mặc định|16300|0;1|Thợ săn tiền thưởng|16301|0;2|Đại tướng nguyệt tộc|16302|0;3|Thanh long bang chủ|16303|0;4|Samurai huyền thoại|16304|0;5|Dạ hội|16305|0;6|Chiến binh Cyborg|16306|0;7|Ultraman|16307|0;8|Đặc nhiệm Giáng sinh|16308|0;9|Khiêu chiến|16309|0;10|Ailing Samurai|16310|0;11|Maple Frost|16311|0;13|Thống lãnh quỷ binh|16313|0;14|Bá Tước Rừng Đen|16314|0'),
    166: ('Arthur', '0|Mặc định|16600|0;1|Hoàng kim cốt|16601|0;2|Lãnh chúa xương|16602|0;3|Si tình kiếm|16603|0;4|Siêu sao Cricket|16604|0;5|Đặc cảnh băng lôi|16605|0;6|Hiệp sĩ trăng khuyết|16606|0;7|Siêu việt|16607|0;8|Crescent General|16608|0;9|Tôn Hổ vô song|16609|0;10|Hoàng tử Okka|16610|0;11|Băng lam kiếm vệ|16611|0;12|Pompompurin‘s Oath|16612|0;13|Thần Tướng Tróc Quỷ|16613|0'),
    167: ('Ngộ Không', '0|Mặc định|16700|0;1|Đạo tặc|16701|0;2|Hỏa nhãn kim tinh|16702|0;3|Siêu việt|16703|0;4|Ngộ khá trẩu|16704|0;5|Siêu việt 2.0|16705|0;6|Đặc vụ băng hầu|16706|0;7|Nhóc tì bá đạo|16707|0;8|Tề Thiên ma hầu|16708|0;9|Cổ thần Ai Cập|16709|0;10|Tân niên Võ thần|16710|0;11|Thần Giáp Xích Diễm|16711|0;12|Tề Thiên Võ Thánh|16712|0;13|Đại náo văn phòng|16713|0'),
    168: ('Lumburr', '0|Mặc định|16800|0;1|Dung nham|16801|0;2|Dung nham|16802|0;3|Cự thần viễn cổ|16803|0;4|Máy đào khoáng|16804|0;5|Vệ binh hỏa diệm|16805|0;6|Golem thảo nguyên|16806|0;7|Tóm được ngươi rồi|16807|0'),
    169: ('Slimz', '0|Mặc định|16900|0;1|Thỏ thợ mỏ|16901|0;2|Chú thỏ ngọc|16902|0;3|Xứ sở thần tiên|16903|0;4|Thỏ nhồi bông|16904|0;5|Giấc mơ trưa|16905|0;6|Lẩu chua cay|16906|0;7|Sứ giả thiên giới|16907|0;9|"Siêu Cấp Tối Thượng"|16909|0;10|Linh Hoa đạo sĩ|16910|0;11|Thỏ săn Ác mộng|16911|0;12|Cam siêu quậy|16912|0;13|Chuyên Gia Đổi Thẻ|16913|0'),
    170: ('Moren', '0|Mặc định|17000|0;1|Anh thợ điện|17001|0;2|Lính cứu hỏa|17002|0;3|Binh nhì|17003|0;5|Thợ cắt cáp|17005|0'),
    171: ('Cresht', '0|Mặc định|17100|0;1|Thợ sửa cáp|17101|0;2|Cá cắn cáp|17102|0;3|Đại sư sushi|17103|0;4|Tiệc bãi biển|17104|0;6|Bách tướng Lão tam|17106|0;7|Caesar bão tố|17107|0;8|Eren Jaeger|17108|0'),
    173: ('Fennik', '0|Mặc định|17300|0;1|Nhà thám hiểm|17301|0;2|Đội đặc nhiệm|17302|0;3|Tiệc bánh kẹo|17303|0;4|Tuần lộc láu lỉnh|17304|0;5|Phi hành gia|17305|0;6|Tay đua F1|17306|0;7|Shipper Siêu thanh|17307|0;8|Phi hồ ẩn sĩ|17308|0;9|Phong tranh thám xuân|17309|0;10|Rối Gỗ Tinh Quái|17310|0;11|Cáo chiêu tài|17311|0;12|Sứ giả may mắn|17312|0'),
    174: ('Stuart', '0|Mặc định|17400|0;1|Trò đùa tử vong|17401|0;2|Vua hề|17402|0;3|Gã hề|17403|0;4|Đêm kinh hoàng|17404|0;5|Đạo tặc tử quang|17405|0;6|Streamer bí ẩn|17406|0;7|Dạ Xoa thiếu chủ|17407|0;8|Siêu trùm phản diện|17408|0;10|Đại chiến đỉnh cao|17410|0'),
    175: ('Grakk', '0|Mặc định|17500|0;1|Thuyền trưởng râu đỏ|17501|0;2|Khô lâu đại tướng|17502|0;3|Chàng gấu tuyết|17503|0;4|Đi vào lòng đất|17504|0;5|Mèo "Thần tài"|17505|0;6|Sumo|17506|0;7|Tiệc bãi biển|17507|0;8|Màu cờ sắc áo|17508|0;9|Vũ điệu Samba|17509|0;10|Cỗ xe tăng|17510|0;12|Cận vệ Mafia|17512|0;17|Thần ẩm thực|17517|0;18|Thủ vệ Dạ Ưng|17518|0;19|Ngũ Cốc Phong Đăng|17519|0'),
    177: ('Lindis', '0|Mặc định|17700|0;1|Thám tử tư|17701|0;2|Quang thánh tiễn|17702|0;3|Quang vinh|17703|0;4|Nữ vương pháo hoa|17704|0;5|Dạ tiệc|17705|0;6|Đồng phục Shihakusho|17706|0;8|Đặc vụ thần thám|17708|0;9|Linh Hoa tiễn|17709|0'),
    180: ('Max', '0|Mặc định|18000|0;1|Hiệp sĩ nhí|18001|0;2|Găng tay vàng|18002|0;3|Quang vinh|18003|0;4|Thần đồng sinh hóa|18004|0;5|Thần thoại Hy Lạp|18005|0;6|Tiểu King Kong|18006|0;7|Chuyên gia đập hộp|18007|0;8|"Không trêu bạn"|18008|0;9|Trà chanh|18009|0;10|Người đưa thư|18010|0'),
    183: ('yadianna', '0|Mặc định|18300|0'),
    184: ('Helen', '0|Mặc định|18400|0;1|Cảnh vệ rừng|18401|0;2|Nghìn lẻ một đêm|18402|0;3|Ngủ trong rừng|18403|0;4|Hotgirl Trà sữa|18404|0;5|Hồng liên tiên tử|18405|0;6|Xứ sở diệu kỳ|18406|0;7|Cổ tích Biển xanh|18407|0;8|Bé hoa xuân|18408|0;9|Trợ lý nghệ sĩ|18409|0;10|Thủy triều thánh âm|18410|0'),
    186: ('TeeMee', '0|Mặc định|18600|0;1|Xiếc cung đình|18601|0;2|Mặc định|18602|0;3|Tay đua Siêu Tốc|18603|0;4|Thần thoại Hy Lạp|18604|0;5|Thịt xiên nướng|18605|0;6|Tanuki chiêu tài|18606|0;9|Lẩu nấm|18609|0;10|Giấc mơ ngọt ngào|18610|0;11|Fan cuồng Esports|18611|0'),
    187: ('Arum', '0|Mặc định|18700|0;1|Thú vệ cổ mộ|18701|0;2|Vũ khúc long hổ|18702|0;3|Linh tượng vu nữ|18703|0;4|Vũ khúc thần sứ|18704|0;5|Thỏ may mắn|18705|0;6|Nữ hoàng gấu xám|18706|0;8|Quản lý tài năng|18708|0;9|Bạn muốn hẹn hò?|18709|0;12|Thần phong Thống lĩnh|18712|0;13|Thần tượng nhạc rock|18713|0;14|Ký Ức Đại Dương|18714|0;15|Chị đại Gangster|18715|0'),
    189: ('Krizzix', '0|Mặc định|18900|0;1|Cún siêu quậy|18901|0;2|Đội đặc nhiệm|18902|0;3|Nghệ sĩ đường phố|18903|0;5|Trưởng lão|18905|0;6|Cursed Corpse|18906|0;7|Thám tử tư|18907|0;8|Tiến sĩ tắc kè|18908|0'),
    190: ('Tulen', '0|Mặc định|19000|0;1|Nhà thám hiểm|19001|0;3|Phù thủy kiến tạo|19003|0;4|Đông êm đềm|19004|0;5|Phó kỷ luật|19005|0;6|Tân thần hoàng kim|19006|0;7|Chí tôn kiếm tiên|19007|0;8|Dạ hội|19008|0;9|Thần sứ STL-79|19009|0;10|Hỏa thần long tộc|19010|0;11|Đại úy Athanor|19011|0;12|Tân niên vệ thần|19012|0;13|Tiêu Dao Vũ Thần|19013|0;14|Giám thị sấm sét|19014|0;15|Satoru Gojo|19015|0;16|Thiên Cơ Bạch Trạch|19016|0'),
    191: ('Rouie', '0|Mặc định|19100|0;1|Sứ giả vũ trụ|19101|0;2|Công chúa hỏa long|19102|0;3|Tuần lộc đáng yêu|19103|0;4|Vẹt cầu vồng|19104|0;5|Sứ giả quang minh|19105|0;6|Quang vinh|19106|0;8|Thụy mộc Thanh long|19108|0;9|Linh Sứ Thời không|19109|0;10|Mèo hầu gái|19110|0;11|Hẹn Ước Tình Yêu|19111|0'),
    192: ('Celica', '0|Mặc định|19200|0;1|Nữ cao bồi|19201|0;2|Đếm cừu|19202|0;3|S - Quang vinh|19203|0;4|Tâm hồn trà sữa|19204|0;5|Băng lam pháo thủ|19205|0;6|Vịt lướt bọt biển|19206|0;7|Ảo thuật gia|19207|0'),
    193: ('Amily', '0|Sát thủ lưu vong|19300|0;1|Đặc cảnh NYPD|19301|0;2|Đặc công Nhện đỏ|19302|0;3|Thư ký|19303|0;4|Thỏ may mắn|19304|0;5|Võ thần thiên hà|19305|0;6|Hội ám hoàng|19306|0;7|Nữ đội trưởng|19307|0;10|Khủng long xanh|19310|0;12|Thám tử trung học|19312|0'),
    194: ('Wiro', '0|Mặc định|19400|0'),
    195: ('Enzo', '0|Mặc định|19500|0;1|Phẩm chất quý tộc|19501|0;2|Chiến binh trăng khuyết|19502|0;3|Thần thoại Hy Lạp|19503|0;4|Nhà leo núi|19504|0;5|Hồng hạc thị vệ|19505|0;6|Sát quỷ đoàn|19506|0;8|Kurapika|19508|0;9|Sát thần Bạch Hổ|19509|0;10|Cá heo bảnh chọe|19510|0;11|Shinobi Đoạt mệnh|19511|0'),
    196: ('Elsu', '0|Đôi cánh tự do|19600|0;1|Cảnh vệ thảo nguyên|19601|0;2|Mafia|19602|0;3|Guitar tình ái|19603|0;4|Chiến binh bóng tối|19604|0;5|Sứ giả tận thế|19605|0;6|Tuyết ưng|19606|0;7|Xạ thủ tinh linh|19607|0;9|Trấn Thiên phi hồ|19609|0;11|Hỏa diệm Chu Tước|19611|0;12|Tuyệt ảnh|19612|0;13|DJ <Siêu Đẳng>|19613|0;14|Xạ Thần Mộng Giới|19614|0'),
    199: ("Eland'orr", '0|Mặc định|19900|0;1|Soái tặc|19901|0;2|Phi vụ thế kỷ|19902|0;3|Học viện Carano|19903|0;4|Siêu thám tử|19904|0;5|Chú ong bay cao|19905|0;6|Tuxedo Mask|19906|0;7|Uyên Ương mộng điệp|19907|0;8|Mộng Giới Thần Chủ|19908|0;9|S - Quang vinh|19909|0;10|Lãnh Chúa Độc Hành|19910|0'),
    200: ('Hero 200', '0|Mặc định|20000|0'),
    206: ('Charlotte', '0|Mặc định|20600|0;1|Hexsword|20601|0'),
    501: ("Tel'Annas", '1|Cảnh vệ rừng|50101|0;2|Giám thị thân thiện|50102|0;3|Chung tình tiễn|50103|0;4|Thánh nữ mật hội|50104|0;5|Thần sứ F.E.E-X1|50105|0;6|Cẩm y vệ: Phi ưng|50106|0;7|Dạ hội|50107|0;8|Thứ nguyên vệ thần|50108|0;10|Công chúa mộng mơ|50110|0;11|Vũ khúc yêu hồ|50111|0;12|Tân niên vệ thần|50112|0;13|Nghìn lẻ một đêm|50113|0;14|Quang vinh|50114|0;15|Bách hoa tiên nữ|50115|0;16|Ô Thước tiên nữ|50116|0;17|Thiên Vũ Thần Long|50117|0;18|Jujutsu Socerer|50118|0;19|Lân Quang Thánh Điệu|50119|0;20|Kỷ Nguyên Hổ Phách|50120|0;21|Tiệc bãi biển|50121|0;22|S - Quang Vinh|50122|0'),
    502: ('Astrid', '0|Mặc định|50200|0;1|Bạch kiếm tiểu thư|50201|0;2|Siêu sao bóng chày|50202|0;3|Tổ trưởng học đường|50203|0;4|Thần thoại Hy Lạp|50204|0;5|Nữ tổng tài|50205|0;6|Thần trí tuệ|50206|0;7|Xứ sở diệu kỳ|50207|0;8|Hoa anh đào|50208|0;9|Nữ thuyền trưởng|50209|0;10|Tiệc bãi biển|50210|0;11|Nữ Hoàng Bất Bại|50211|0'),
    503: ('Zuka', '0|Mặc định|50300|0;1|Zuka|50301|0;2|Đại phú ông|50302|0;3|Giáo sư sừng sỏ|50303|0;4|Phát tài|50304|0;6|Diệt nguyệt nguyên soái|50306|0;7|Đầu bếp hoàng cung|50307|0;8|Mãnh hổ|50308|0;9|Rapper Big Panda|50309|0;10|Ngư ông đắc lợi|50310|0;11|Xích Hùng Chiến Giáp|50311|0;13|Mafia|50313|0'),
    504: ('Wonder Woman', '0|Mặc định|50400|0;1|Thế chiến|50401|0'),
    505: ('Baldum', '0|Mặc định|50500|0;1|Chú thợ ống nước|50501|0;2|Liệt hỏa dung nham|50502|0;3|Thần thoại Hy Lạp|50503|0;4|Thế giới kẹo ngọt|50504|0;5|Đồ chơi|50505|0;6|Sói Quàng Khăn Đỏ|50506|0;7|Thẩm Phán Lời Thề|50507|0'),
    506: ('Omen', '0|Mặc định|50600|0;1|Sĩ quan viễn chinh|50601|0;2|Ám tử đao|50602|0;3|Quỷ nguyệt tướng|50603|0;4|Đao phủ tận thế|50604|0;5|Chiến binh trăng khuyết|50605|0;6|Thuyền trưởng hải tặc|50606|0;7|Nhạc sĩ huyền thoại|50607|0;8|Quái Kiệt Guitar|50608|0;10|Huyết ảnh Tà thần|50610|0;11|Chiến xa hắc ám|50611|0;12|Chiến xa quang minh|50612|0;13|Liệt Hỏa Thiên Cang|50613|0;14|Thủy triều thịnh nộ|50614|0'),
    507: ('The Flash', '0|Mặc định|50700|0;1|Tia chớp tương lai|50701|0'),
    508: ('Wisp', '0|Mặc định|50800|0;1|Hải tặc nhí|50801|0;2|Thỏ siêu quậy|50802|0;3|Ếch nhồi bông|50803|0;5|Máy phát quà|50805|0;6|Rồng đi bộ|50806|0;7|Cô bé bút chì|50807|0;8|Bé hề|50808|0;9|Tiểu Ronin|50809|0;10|Hành trình kỳ ảo|50810|0;11|Te Tò He|50811|0'),
    509: ("Y'bneth", '0|Mặc định|50900|0;1|Hạt trưởng kiểm lâm|50901|0;2|Chiến binh lục bảo|50902|0;3|Động cơ vĩnh cửu|50903|0;4|Mộc quỷ|50904|0;5|Titan Băng giá|50905|0;6|Candy Bear|50906|0;7|Đại Thụ Âm Nhạc|50907|0'),
    510: ('Liliana', '0|Mặc định|51000|0;1|Hồ quý phi|51001|0;2|Thần tượng âm nhạc|51002|0;3|Nguyệt mị ly|51003|0;4|Tiểu thơ anh đào|51004|0;5|Tân nguyệt mị ly|51005|0;6|Nữ thần F1|51006|0;7|Tiệc bãi biển|51007|0;8|Thủy thủ hồ ly|51008|0;9|WaVe|51009|0;13|Lưu thủy Thần long|51013|0;14|Thần hổ Xiêm La|51014|0;15|Ma Pháp Tối Thượng|51015|0'),
    511: ('Ata', '0|Mặc định|51100|0;1|Tân thủy thủ|51101|0;2|Cao bồi|51102|0;3|Quang vinh|51103|0;4|Mèo đi mưa|51104|0;5|Chiến binh hải tộc|51105|0;8|Gà mờ|51108|0;9|Giao long|51109|0;10|Sushi Master|51110|0;11|Thủy triều phá lãng|51111|0'),
    512: ('Rourke', '0|Mặc định|51200|0;1|Pháo thủ tuộc neo|51201|0;2|Biệt đội siêu hùng|51202|0;3|Cuồng tặc|51203|0;4|Thợ cơ khí|51204|0;7|Cảnh sát trưởng|51207|0;8|Bách tướng Lão đại|51208|0;9|Thánh Vệ|51209|0'),
    513: ('Zata', '0|Mặc định|51300|0;1|Tư lệnh viễn chinh|51301|0;2|Sứ giả tinh hệ|51302|0;3|Thần mặt trời|51303|0;4|Khiêu chiến|51304|0;5|Tác gia đương đại|51305|0;6|Chí tôn Tà phượng|51306|0;7|Xích Huyết Bá Tước|51307|0;8|Idol Giáng Sinh|51308|0'),
    514: ('Roxie', '0|Mặc định|51400|0;1|Thám tử tập sự|51401|0;2|Kèn ái tình|51402|0;3|Hầu gái|51403|0;4|Tiệc bánh kẹo|51404|0;5|Cháy phố|51405|0;6|Lễ hội hoa|51406|0;8|Hỏa thuật sư|51408|0;9|"Bạch Tuyết" Kỳ Lạ|51409|0;10|Đông Ấm Áp|51410|0'),
    515: ('Richter', '0|Mặc định|51500|0;1|Bá tước|51501|0;2|Thống soái kháng chiến|51502|0;3|Dạ hội|51503|0;4|Thần kiếm Susanoo|51504|0;5|Quang vinh 2.0|51505|0;6|Nguyệt loan đao|51506|0;8|Cứu hộ|51508|0;9|Tổng Lãnh thiên thần|51509|0'),
    516: ('Richter', '0|Mặc định|51600|0'),
    517: ('HighPriestess', '0|Mặc định|51700|0'),
    518: ('Quillen', '0|Mặc định|51800|0;1|Trưởng ngoại khoa|51801|0;2|Đặc công mãng xà|51802|0;3|Thống soái đế chế|51803|0;4|Huyết thủ nguyệt tộc|51804|0;5|Sao đỏ học đường|51805|0;6|Tà linh ma đao|51806|0;7|Hoàng kim soái vương|51807|0;8|Nghịch Thiên long đế|51808|0;9|Người gác đền|51809|0;10|Giám đốc âm nhạc|51810|0;12|Huyết phong|51812|0;13|Đảo thiên đường|51813|0;14|Thẩm phán Trăng khuyết|51814|0'),
    519: ('Annette', '0|Mặc định|51900|0;1|Nữ quản ga|51901|0;2|Xứ sở thần tiên|51902|0;3|Thần tượng âm nhạc|51903|0;4|Tiệc bãi biển|51904|0;5|Phi hành gia|51905|0;6|Vân Mộng tiên tử|51906|0;7|Nữ sinh Trung học|51907|0;8|Chị ong bay thấp|51908|0;9|Tiên tri tập sự|51909|0;11|Băng kỳ lâm|51911|0;12|Doombot Thơ ngây|51912|0;13|Thiên sứ may mắn|51913|0'),
    520: ('Veres', '0|Mặc định|52000|0;1|Đạo tặc|52001|0;2|Gián điệp tinh hệ|52002|0;3|Thần thoại Hy Lạp|52003|0;4|Chị đại học đường|52004|0;6|Thuỷ thần kiều diễm|52006|0;7|Kimono|52007|0;8|Phù thủy trang điểm|52008|0;9|Tiệc bãi biển|52009|0;10|Men Lam Hồn Gốm|52010|0;11|Lưu Ly Long Mẫu|52011|0;12|Vũ điệu dân gian|52012|0;13|Thỏ may mắn|52013|0;14|Idol Giáng Sinh|52014|0;15|Hoa Khôi Khán Đài|52015|0;16|ECHO|52016|0'),
    521: ('Florentino', '0|Mặc định|52100|0;1|Vũ kiếm sư|52101|0;2|Giám sát tinh Hệ|52102|0;3|Kiếm sĩ Olympic|52103|0;4|Thần thoại Hy Lạp|52104|0;5|Seven|52105|0;6|Tà long kiếm sĩ|52106|0;7|Xứ sở thần tiên|52107|0;8|Bá vương Âm nhạc|52108|0;10|Hisoka|52110|0;11|Hỏa diệm Thần long|52111|0;12|S - Quang vinh|52112|0;13|Kỷ Nguyên Hổ Phách|52113|0;14|Quán Quân|52114|0'),
    522: ('Errol', '0|Mặc định|52200|0;1|Vượt ngục|52201|0;2|Diệt nguyệt tiên phong|52202|0;3|Đêm ác mộng|52203|0;4|Genos|52204|0;5|Huyết thủ Tu La|52205|0;7|Stream đến bao giờ|52207|0;8|Sát thủ Mafia|52208|0;9|Dị nhân tinh hệ|52209|0;10|Dũng Sĩ Pixel|52210|0'),
    523: ("D'Arcy", '0|Mặc định|52300|0;1|Nam tước|52301|0;2|Đô đốc tinh Hệ|52302|0;3|Pháp sư hỏa long|52303|0;4|Tiến sĩ thiên tài|52304|0;5|Chân nhân|52305|0;6|Tông đồ Chân lý|52306|0;7|Bác sĩ thú y|52307|0;8|Thuyền trưởng|52308|0'),
    524: ('Capheny', '0|Mặc định|52400|0;1|Hầu gái|52401|0;2|Thần tượng âm nhạc|52402|0;3|Toán Hóa Sinh|52403|0;4|Kimono|52404|0;5|Siêu cấp tin tặc|52405|0;6|Phi hành gia|52406|0;7|Harley Quinn|52407|0;8|Quân nhạc Mildar|52408|0;10|Tử đinh hương|52410|0;11|Vua trò chơi|52411|0;12|S - Quang vinh|52412|0;13|Huyết phong|52413|0;14|Càn Nguyên Điện Chủ|52414|0;15|Bugcat Assemble|52415|0;16|Hoa Linh Lan|52416|0;17|ECHO|52417|0'),
    525: ('Zip', '0|Mặc định|52500|0;1|Gà siêu quậy|52501|0;2|Tiểu đệ hổ báo|52502|0;3|Cá siêu quậy|52503|0;4|Gà siêu cấp|52504|0;5|Vua sân cỏ|52505|0;6|Ông trùm Giáng sinh|52506|0;7|Duyên tơ hồng|52507|0;8|Tiểu quái gánh xiếc|52508|0'),
    526: ('Ishar', '0|Mặc định|52600|0;1|Giấc mơ ngọt ngào|52601|0;2|Tiểu thư kẹo ngọt|52602|0;3|Tiểu thư gấu trúc|52603|0;4|Lễ hội ma quái|52604|0;5|Gián điệp hacker|52605|0;6|Lễ hội ma quái|52606|0;7|Tiểu thư|52607|0;8|Rồng bé bự|52608|0;9|Quận chúa sông Nile|52609|0;10|Capoo Boom|52610|0;11|Đoàn trưởng tạp kỹ|52611|0;12|Thuật Sư Săn Thẻ|52612|0'),
    527: ('Sephera', '0|Mặc định|52700|0;1|Quý tiểu thư|52701|0;2|Chiêm tinh gia|52702|0;3|Thần tượng âm nhạc|52703|0;4|Phi vụ thế kỷ|52704|0;5|Thần thoại Hy Lạp|52705|0;6|Lam Hải phu nhân|52706|0;7|Thủy liên hoa|52707|0;8|Cô thủ thư|52708|0;9|Bách nhạn Ngân linh|52709|0;10|Nova Stardust|52710|0;11|Tây Vực phong tình|52711|0;12|S - Quang vinh|52712|0'),
    528: ('Qi', '0|Mặc định|52800|0;1|Tiểu long|52801|0;2|Đặc vụ cáo tuyết|52802|0;3|Quán quân|52803|0;4|Thiếu nữ pháo hoa|52804|0;5|Blogger Ẩm thực|52805|0;6|Búp bê Daruma|52806|0;8|Thần phong Hiệp nữ|52808|0;9|Milim Nava|52809|0;10|Annie Leonhart|52810|0'),
    529: ('Volkath', '0|Mặc định|52900|0;1|Dạ huyết tộc|52901|0;2|Ma kỵ tử sĩ|52902|0;3|Xung thiên thần tướng|52903|0;4|Tư lệnh viễn chinh|52904|0;5|Chiến thần Ai Cập|52905|0;6|Hắc kỵ thời không|52906|0;7|S - Quang vinh|52907|0;8|Ma Ảnh Thần Đao|52908|0'),
    530: ('Dirak', '0|Mặc định|53000|0;1|Cảnh vệ bầu trời|53001|0;2|Pháp sư trăng khuyết|53002|0;3|Quý tộc Norman|53003|0;5|Ông bầu Showbiz|53005|0;7|Đường chủ yêu giới|53007|0;8|Snack giòn tan|53008|0;9|Lốp trưởng|53009|0'),
    531: ('Keera', '0|Mặc định|53100|0;1|Y tá lạ|53101|0;2|Học viện Carano|53102|0;3|Sát thủ bí ngô|53103|0;4|Thủy thủ|53104|0;5|Tiệc bãi biển|53105|0;7|Nezuko Kamado|53107|0;9|Nghệ sĩ Graffiti|53109|0;10|Hồ điệp|53110|0;11|Môn đồ Xảo quyệt|53111|0;12|Quán quân|53112|0;13|Yêu Thần Nekomata|53113|0'),
    532: ('Thorne', '0|Mặc định|53200|0;1|Cận vệ hoàng gia|53201|0;2|Giả kim thuật sư|53202|0;3|Quán quân|53203|0;4|Tiệc bãi biển|53204|0;5|Ước nguyện Giáng sinh|53205|0;6|Thủy thủ|53206|0;7|Thám tử trung học|53207|0'),
    533: ('Laville', '0|Mặc định|53300|0;1|Tay đua đường phố|53301|0;2|Tay súng diệt thần|53302|0;3|Tay súng vô địch|53303|0;4|Xạ thần Tinh Vệ|53304|0;5|Kim Quy thần vương|53305|0;6|Tiệc bãi biển|53306|0;7|Sắc màu Holi|53307|0;8|Chiến thần MOBA|53308|0;9|Vệ binh Giáng sinh|53309|0;10|Thám tử học đường|53310|0;11|Thợ Săn Truy Ảnh|53311|0;12|S - Quang vinh|53312|0;13|Cơn Lốc Đường Biên|53313|0'),
    534: ('Dextra', '0|Mặc định|53400|0;1|Chiến binh quyến rũ|53401|0;2|Quận chúa Tuyết|53402|0;4|Quý cô tuổi Dần|53404|0;5|Băng Sa công chúa|53405|0;6|Lữ khách cao nguyên|53406|0;7|Đảo thiên đường|53407|0;8|Nữ hoàng tốc độ|53408|0;9|Địa ngục chiến nữ|53409|0'),
    535: ('Sinestrea', '0|Mặc định|53500|0;1|Giấc mơ trưa|53501|0;2|Tiểu thư Băng giá|53502|0;3|WaVe|53503|0;4|Điệp viên cánh cụt|53504|0;7|Đại tiểu thư|53507|0;8|Tiểu thư bóng đêm|53508|0;9|Lữ khách sa mạc|53509|0;10|Giấc mộng biển xanh|53510|0;11|S - Quang vinh|53511|0;12|Nữ quỷ say ngủ|53512|0;13|Định Vị Tuyệt Đối|53513|0'),
    536: ('Aoi', '0|Mặc định|53600|0;1|Sát thủ đô thị|53601|0;2|Hoàng kim công chúa|53602|0;4|Tiệc bãi biển|53604|0;5|Lam Hải quận chúa|53605|0;6|Tiểu thư Mafia|53606|0;8|Sát thủ Dạ Ưng|53608|0;9|Quán Quân|53609|0;11|Bách thú triều Long|53611|0;12|Mikasa Ackermann|53612|0;13|Đại chiến đỉnh cao|53613|0'),
    537: ('Allain', '0|Mặc định|53700|0;1|Hắc kiếm sĩ Kirito|53701|0;2|Kirito|53702|0;3|Tuyết sơn song kiếm|53703|0;4|Thần mặt trời|53704|0;5|Bạch kiếm sĩ|53705|0;6|Hạo Thiên Khuyển|53706|0;7|Tình yêu nổi loạn|53707|0;8|Lân sư Vũ thần|53708|0;9|Cẩm y vệ - Xích Hổ|53709|0'),
    538: ('Iggy', '0|Mặc định|53800|0;1|Tiểu hoàng đế|53801|0;2|Thần Miêu thiếu chủ|53802|0;3|Bạch hồ ly|53803|0;4|Yêu nhân học viện|53804|0;5|Tiếng thét Hỗn mang|53805|0;6|Rimuru Tempest|53806|0;7|Đại chiến bùng nổ|53807|0'),
    539: ('Lorion', '0|Mặc định|53900|0;1|Chiến giáp hắc ám|53901|0;2|Hỏa vân tà thần|53902|0;3|Quân vương bóng tối|53903|0;4|Quân vương ánh sáng|53904|0;5|Giáo chủ tinh hệ|53905|0'),
    540: ('Bright', '0|Mặc định|54000|0;1|Soái ca thánh điện|54001|0;2|Toshiro Hitsugaya|54002|0;3|Khiêu chiến|54003|0;4|Mật vụ hacker|54004|0;5|Nhà thám hiểm|54005|0;6|Kỳ Lân soái|54006|0;7|Vua về nhì|54007|0'),
    541: ('Bonnie', '0|Mặc định|54100|0;1|Thỏ ma quái|54101|0;2|Cô bé sợ ma|54102|0;3|Hoa hướng dương|54103|0;4|S - Quang vinh|54104|0;5|Tân Binh Pixel|54105|0'),
    542: ('Tachi', '0|Mặc định|54200|0;1|Lãng khách|54201|0;2|Đao khách vô tình|54202|0;3|Xích long hỏa diệm|54203|0;4|S - Quang vinh|54204|0;5|Thần phong Hộ vệ|54205|0;6|Hỗn mang đao|54206|0;8|Thần thoại Hy Lạp|54208|0;9|Cần Thủ Cyborg|54209|0;10|Đao khách trừ yêu|54210|0;11|Benimaru|54211|0'),
    543: ('Aya', "0|Mặc định|54300|0;1|Hoạt náo viên|54301|0;2|Điệp viên ký ức|54302|0;3|MC Sóc nhỏ|54303|0;4|Thủy thủ|54304|0;7|Công chúa Cầu Vồng|54307|0;8|Hỏa Hồ Tiên Ngư|54308|0;9|Cinnamoroll's Dream|54309|0;10|Thời khắc ngọt ngào|54310|0"),
    544: ('Yan', '0|Mặc định|54400|0;1|Nhà chế tác|54401|0;2|Tanjiro Kamado|54402|0;3|Công tước Norman|54403|0;4|Giấc mơ sao|54404|0;5|Bích Hạc Phiên Vân|54405|0;6|Nghệ nhân Trung Thu|54406|0;7|Dạ hội|54407|0'),
    545: ('Yue', '0|Mặc định|54500|0;1|Tiểu công chúa|54501|0;3|Chiêm tinh gia|54503|0;4|Vũ phiến hỏa diệm|54504|0;5|Nữ hoàng Băng giá|54505|0;6|Nàng tiên Gạo|54506|0;7|Hỗn Độn Thần Ma|54507|0;8|ECHO|54508|0'),
    546: ('Teeri', '0|Mặc định|54600|0;1|Tiểu kỳ lân|54601|0;2|Minh tinh ảo thuật|54602|0;3|Thuyền trưởng song luân|54603|0;5|Ốc quế ngọt ngào|54605|0;6|Lễ hội té nước|54606|0;7|Vân Y Cẩm Tú|54607|0;8|Kỳ ngộ sắc màu|54608|0'),
    547: ('Neptune', '0|Mặc định|54700|0'),
    548: ('Bijan', '0|Mặc định|54800|0;1|Chiến binh sa mạc|54801|0;2|Hoàng Kim cơ giáp|54802|0;3|Đập vỡ Cây đàn|54803|0;4|Kình thiên Long Kỵ|54804|0;5|Lữ Hành Thời Không|54805|0;6|Giai điệu Giáng Sinh|54806|0;7|Hẹn Ước Tình Yêu|54807|0'),
    549: ('Hero 549', '0|Mặc định|54900|0'),
    550: ('Bacchus', '0|Mặc định|55000|0'),
    551: ('Cupid', '0|Mặc định|55100|0'),
    552: ('Aurora', '0|Mặc định|55200|0'),
    553: ('Saturn', '0|Mặc định|55300|0'),
    554: ('Ops', '0|Mặc định|55400|0'),
    555: ('Uranus', '0|Mặc định|55500|0'),
    556: ('Terra', '0|Mặc định|55600|0'),
    557: ('Metis', '0|Mặc định|55700|0'),
    558: ('Latona', '0|Mặc định|55800|0'),
    559: ('Ares', '0|Mặc định|55900|0'),
    560: ('Gaea', '0|Mặc định|56000|0'),
    561: ('Phoebe', '0|Mặc định|56100|0'),
    563: ('Heino', '0|Mặc định|56300|0;1|Nhật Ký Tình Yêu|56301|0;2|Scout Regiment|56302|0'),
    566: ('Ying', '0|Mặc định|56600|0'),
    567: ('Erin', '0|Mặc định|56700|0;1|Mộc tinh linh|56701|0;2|Cực địa tinh linh|56702|0;3|Tình yêu cổ tích|56703|0;4|Huyễn Ảnh Mị Điệp|56704|0;5|Nhạc Công Phiêu Du|56705|0'),
    568: ('Ming', '0|Mặc định|56800|0;1|Thầy tướng|56801|0;3|Đại học giả|56803|0'),
    570: ('Joker', '0|Mặc định|57000|0;1|Trò đùa tử vong|57001|0;2|Vua hề|57002|0'),
    577: ('Dyadia', '0|Mặc định|57700|0'),
    589: ('Evita', '0|Mặc định|58900|0'),
    593: ('Tamyn', '0|Mặc định|59300|0;1|Mã Vượt Thương Khung|59301|0'),
    595: ('Edras', '0|Mặc định|59500|0;1|Xích Hỏa Huyền Sương|59501|0'),
    596: ('Goverra', '0|Mặc định|59600|0;1|Kỳ Nghỉ Hoàn Mỹ|59601|0;2|Swampseer|59602|0;3|Đông Lạnh Giá|59603|0'),
    597: ('Biron', '0|Mặc định|59700|0;1|Võ sĩ Giác đấu|59701|0;2|Yuji Itadori|59702|0;3|Deathmerc|59703|0;4|Tay đua siêu tốc|59704|0'),
    598: ('Bolt Baron', '0|Mặc định|59800|0;1|Lôi vệ|59801|0;2|Thiên Phủ - Tư Mệnh|59802|0;3|Thống lĩnh tinh hệ|59803|0;4|Veldora Tempest|59804|0;5|Chúa Tể Sấm Sét|59805|0'),
    599: ('Billow', '0|Mặc định|59900|0;1|Thiên Tướng - Độ Ách|59901|0;2|T-Rex Bất Bại|59902|0;3|Okarun|59903|0'),
    600: ('Veera', '0|Mặc định|60000|0'),
    601: ('Hero 601', '0|Mặc định|60100|0'),
    602: ('Hero 602', '0|Mặc định|60200|0'),
    603: ('Veera', '0|Mặc định|60300|0'),
    604: ('Hero 604', '0|Mặc định|60400|0'),
    605: ('Thane', '0|Mặc định|60500|0'),
    606: ('Hero 606', '0|Mặc định|60600|0'),
    607: ('Hero 607', '0|Mặc định|60700|0'),
    608: ('Ilumia', '0|Mặc định|60800|0'),
    609: ('Yorn', '0|Mặc định|60900|0'),
    610: ('Thane', '0|Mặc định|61000|0'),
    611: ('Omega', '0|Mặc định|61100|0'),
    612: ('Hero 612', '0|Mặc định|61200|0'),
    613: ('Ilumia', '0|Mặc định|61300|0'),
    614: ('Điêu Thuyền', '0|Mặc định|61400|0'),
    615: ('Hero 615', '0|Mặc định|61500|0'),
    616: ('Omega', '0|Mặc định|61600|0'),
    617: ('Ilumia', '0|Mặc định|61700|0'),
    618: ('Ilumia', '0|Mặc định|61800|0'),
    619: ('Thane', '0|Mặc định|61900|0'),
    620: ('Maloch', '0|Mặc định|62000|0'),
    621: ('Điêu Thuyền', '0|Mặc định|62100|0'),
    622: ('Mina', '0|Mặc định|62200|0'),
    623: ('Maloch', '0|Mặc định|62300|0'),
    624: ('Nakroth', '0|Mặc định|62400|0'),
    625: ('Zephys', '0|Mặc định|62500|0'),
    626: ('Veera', '0|Mặc định|62600|0'),
    627: ('Veera', '0|Mặc định|62700|0'),
    628: ('Veera', '0|Mặc định|62800|0'),
    629: ('Krixi', '0|Mặc định|62900|0'),
    630: ('Triệu Vân', '0|Mặc định|63000|0'),
    631: ('Maloch', '0|Mặc định|63100|0'),
    632: ('Raz', '0|Mặc định|63200|0'),
    633: ('Krixi', '0|Mặc định|63300|0'),
    634: ('Airi', '0|Mặc định|63400|0'),
    635: ('Murad', '0|Mặc định|63500|0'),
    636: ('Hayate', '0|Mặc định|63600|0'),
    637: ('Cọc gỗ Toro', '0|Kinh điển|63700|0'),
    638: ('Batman', '0|Mặc định|63800|0'),
    639: ('Zephys', '0|Mặc định|63900|0'),
    640: ('Batman', '0|Mặc định|64000|0'),
    641: ('Airi', '0|Mặc định|64100|0'),
    647: ('Violet', '0|Mặc định|64700|0'),
    648: ('Arthur', '0|Mặc định|64800|0'),
    649: ("Tel'Annas", '0|Mặc định|64900|0'),
    650: ('Valhein', '0|Mặc định|65000|0'),
    651: ('Violet', '0|Mặc định|65100|0'),
    652: ('Astrid', '0|Mặc định|65200|0'),
    653: ('Krixi', '0|Mặc định|65300|0'),
    654: ('Butterfly', '0|Mặc định|65400|0'),
    655: ('Grakk', '0|Mặc định|65500|0'),
    656: ('Laville', '0|Mặc định|65600|0'),
    657: ('Natalya', '0|Mặc định|65700|0'),
    658: ('Maloch', '0|Mặc định|65800|0'),
    659: ('Zephys', '0|Mặc định|65900|0'),
    660: ('Alice', '0|Mặc định|66000|0'),
    666: ('Hero 666', '0|Mặc định|66600|0'),
    701: ('Arthur', '0|Mặc định|70100|0;1|Hoàng kim cốt|70101|0;2|Lãnh chúa xương|70102|0;3|Si tình kiếm|70103|0;4|Siêu sao Cricket|70104|0;5|Đặc cảnh băng lôi|70105|0;6|Hiệp sĩ trăng khuyết|70106|0;7|Siêu việt|70107|0;8|Crescent General|70108|0'),
    702: ('Krixi', '0|Mặc định|70200|0;1|Công chúa bướm|70201|0;2|Xứ sở thần tiên|70202|0;3|Tiệc bãi biển|70203|0;4|Cô tiên thỏ|70204|0;5|Phó văn nghệ|70205|0;6|Tiểu yêu nữ|70206|0;7|Nữ hoàng thiên nga|70207|0;8|Thần thoại Hy Lạp|70208|0;9|Thủy thủ|70209|0;11|Lốc xoáy kinh hoàng Tatsumaki|70211|0'),
    703: ("Tel'Annas", '0|Mặc định|70300|0;1|Cảnh vệ rừng|70301|0;2|Giám thị thân thiện|70302|0;3|Si tình kiếm|70303|0;4|Thánh nữ mật hội|70304|0;5|Thần sứ F.E.E-X1|70305|0;6|Cẩm y vệ: Phi ưng|70306|0;7|Dạ hội|70307|0;8|Thứ nguyên vệ thần|70308|0;10|Công chúa mộng mơ|70310|0;11|Vũ khúc yêu hồ|70311|0'),
    704: ('Natalya', '0|Mặc định|70400|0;1|[ex]玩偶对对碰|70401|0;2|Nghệ nhân lân|70402|0;3|Quý cô thủy tề|70403|0;4|Phó nháy nhí nhảnh|70404|0;5|Thông thỏa thích|70405|0;6|Nghiệp hỏa yêu hậu|70406|0;7|Băng tâm thần nữ|70407|0;8|Nữ quái công nghệ|70408|0'),
    705: ('Valhein', '0|Mặc định|70500|0;1|Hoàng tử quạ|70501|0;2|Vũ khí tối thượng|70502|0;3|[ex]超时空战士|70503|0;4|Đại công tước|70504|0;5|Quang vinh|70505|0;6|Số 7 thần sầu|70506|0;7|Khiêu chiến|70507|0;8|Cá mập "nghiêm túc"|70508|0;9|Hoàng tử Băng|70509|0'),
    751: ('Điêu Thuyền', '0|Mặc định|75100|0;1|Nữ vương anh đào|75101|0;2|Tiệc bãi biển|75102|0;3|Mê thành Mị ảnh|75103|0;4|WaVe|75104|0;5|Hoa hậu|75105|0;6|Phù thủy bí ngô|75106|0;7|Vũ điệu Nghê Thường|75107|0;8|Tà linh pháp trượng|75108|0;9|Mèo công nghệ|75109|0;10|Công chúa Phosphor|75110|0'),
    797: ('Moren', '0|Mặc định|79700|0;1|Anh thợ điện|79701|0;2|Lính cứu hỏa|79702|0;3|Binh nhì|79703|0;5|Thợ cắt cáp|79705|0'),
    798: ('Edras Cờ LQ', '0|Mặc định|79800|0'),
    799: ('Volkath', '0|Mặc định|79900|0'),
    802: ('Kaine', '0|Mặc định|80200|0'),
    803: ('Hero 803', '0|Mặc định|80300|0'),
    804: ('Hero 804', '0|Mặc định|80400|0'),
    807: ('Hero 807', '0|Mặc định|80700|0;1|Tiến sĩ thiên tài|80701|0;2|Đoạt mệnh thương|80702|0;3|Quý công tử|80703|0;4|Dũng sĩ đồ long|80704|0;5|Ca khúc Khải hoàn|80705|0;6|Chiến tướng mùa đông|80706|0;7|Chế tạo ác quỷ|80707|0;8|Cẩm y vệ: Hỏa long|80708|0;10|Thần tài|80710|0'),
    808: ('Rối Arthur', '0|Mặc định|80800|0'),
    809: ('Rối Tel', '0|Mặc định|80900|0'),
    835: ('Thane', '0|Mặc định|83500|0'),
    999: ('Tiểu Cara', '0|Tiểu Cara|99900|0;1|Thỏ - Tiểu nữ quái|99901|0;2|Thỏ - Nữ quái xì teen|99902|0;3|Thỏ - Nữ quái Công nghệ|99903|0;4|Thỏ - Thần tượng học đường I|99904|0;5|Thỏ - Thần tượng học đường II|99905|0;6|Thỏ - Thần tượng học đường III|99906|0;7|Thỏ - Sao đỏ học đường I|99907|0;8|Thỏ - Sao đỏ học đường II|99908|0;9|Thỏ - Sao đỏ học đường III|99909|0;10|Thỏ - Phù thủy nhỏ I|99910|0;11|Thỏ - Phù thủy nhỏ II|99911|0;12|Thỏ - Phù thủy nhỏ III|99912|0;13|Thỏ - Siêu cấp sát thủ I|99913|0;14|Thỏ - Siêu cấp sát thủ II|99914|0;15|Thỏ - Siêu cấp sát thủ III|99915|0;16|Thỏ - Quỷ kiếm I|99916|0;17|Thỏ - Quỷ kiếm II|99917|0;18|Thỏ - Quỷ kiếm III|99918|0;19|Cún- Đại tướng nguyệt tộc I|99919|0;20|Cún- Đại tướng nguyệt tộc II|99920|0;21|Cún- Đại tướng nguyệt tộc III|99921|0;22|Cún- Gián điệp tinh hệ I|99922|0;23|Cún- Gián điệp tinh hệ II|99923|0;24|Cún- Gián điệp tinh hệ III|99924|0;25|Cún- Siêu sao bóng chày I|99925|0;26|Cún- Siêu sao bóng chày II|99926|0;27|Cún- Siêu sao bóng chày III|99927|0;28|Cún- Tiệc bãi biển I|99928|0;29|Cún- Tiệc bãi biển II|99929|0;30|Cún- Tiệc bãi biển III|99930|0;31|Cún - Quyền Vương I|99931|0;32|Cún - Quyền Vương II|99932|0;33|Cún - Quyền Vương III|99933|0;34|Cún - Thanh gươm chính nghĩa I|99934|0;35|Cún - Thanh gươm chính nghĩa II|99935|0;36|Cún - Thanh gươm chính nghĩa III|99936|0;37|Thỏ Hội ám hoàng I|99937|0;38|Thỏ Hội ám hoàng II|99938|0;39|Thỏ Hội ám hoàng III|99939|0'),
}


def _parse() -> dict[int, tuple[str, tuple[tuple[int, str, int, bool], ...]]]:
    out = {}
    for hid, (name, packed) in _DATA.items():
        items = []
        if packed:
            for part in packed.split(";"):
                i, n, s, a = part.split("|")
                items.append((int(i), n, int(s), a == "1"))
        out[hid] = (name, tuple(items))
    return out


_CATALOG = _parse()
HERO_COUNT = len(_CATALOG)
SKIN_COUNT = sum(len(v[1]) for v in _CATALOG.values())


def get_skins(hero_id: int) -> list[dict]:
    """Trả list skin hợp lệ của tướng, sắp xếp theo index tăng dần.

    Mỗi phần tử: {"index": int, "name": str, "skin_id": int, "awake": bool}.
    `index` chính là skinId truyền vào CSkinInfo.GetHeroSkin(heroId, index).
    Hero không có trong catalog trả về [].
    """
    entry = _CATALOG.get(int(hero_id))
    if not entry:
        return []
    return [
        {"index": i, "name": n, "skin_id": s, "awake": a}
        for i, n, s, a in entry[1]
    ]


all_skins = get_skins


def get_hero_name(hero_id: int) -> str:
    """Tên tướng theo CSV; fallback "Hero <id>" nếu không có tên thật."""
    entry = _CATALOG.get(int(hero_id))
    if entry:
        return entry[0]
    return f"Hero {int(hero_id)}"


def list_heroes() -> list[dict]:
    """Danh sách tướng có ít nhất 1 skin hợp lệ, sắp theo hero_id."""
    return [
        {"hero_id": hid, "name": name, "skin_count": len(skins)}
        for hid, (name, skins) in sorted(_CATALOG.items())
    ]
