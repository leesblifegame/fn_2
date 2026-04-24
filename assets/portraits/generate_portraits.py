"""
설화 전략판 — 영웅 초상화 자동 생성 스크립트
DALL-E 3 API로 240장 (120명 × 전신 + 초상화) 자동 생성
"""

import os
import time
import requests
from openai import OpenAI
from pathlib import Path

# ── 설정 ──────────────────────────────────────────
API_KEY = "여기에_API_키_입력"   # sk-...
OUTPUT_DIR = Path(__file__).parent
STYLE_PROMPT = (
    "dark fantasy oil painting, detailed ornate armor with gold filigree engravings, "
    "dramatic warm amber lighting, holy golden halo behind figure, "
    "painterly texture, parchment sandy background, "
    "cinematic fantasy RPG card art, highly detailed, masterpiece quality"
)
DELAY = 12   # 요청 간격(초) — API 속도 제한 방지
# ──────────────────────────────────────────────────

client = OpenAI(api_key=API_KEY)

HEROES = {
    "kr": [
        ("광개토대왕", "King Gwanggaeto the Great, Goguryeo Dynasty 5th century, commanding Korean king, Korean lamellar armor gold trimmed, great conqueror", "deep navy blue cape"),
        ("계백",       "General Gyebaek, Baekje Kingdom, fierce last-stand warrior, dark Korean armor, defiant expression", "dark navy cape"),
        ("연개소문",   "General Yeon Gaesomun, Goguryeo, five swords at belt, powerful warlord", "black cape"),
        ("김유신",     "General Kim Yu-sin, Silla Kingdom, Hwarang elite warrior, victorious pose", "navy blue cape"),
        ("대조영",     "King Dae Joyeong, Balhae founder, Goguryeo successor, regal standing", "navy cape"),
        ("정기룡",     "General Jeong Gi-ryong, Joseon, cavalry commander, riding horse pose", "blue cape"),
        ("김덕령",     "General Kim Deok-ryeong, Joseon righteous army, fierce rebel commander", "dark cape"),
        ("신립",       "General Sin Rip, Joseon cavalry general, Tangeumdae battle, tragic hero", "blue cape"),
        ("홍길동",     "Hong Gil-dong, Joseon folk hero, agile outlaw hero, acrobatic pose", "green cape"),
        ("김좌진",     "General Kim Jwa-jin, Korean independence army commander, modern military coat", "dark cape"),
        ("진흥왕",     "King Jinheung, Silla, great conqueror king, regal expansion pose", "purple cape"),
        ("의자왕",     "King Uija, Baekje, tragic last king, bittersweet regal pose", "crimson cape"),
        ("을지문덕",   "General Eulji Mundeok, Goguryeo, Salsu battle hero, strategic commander", "navy cape"),
        ("강감찬",     "General Gang Gam-chan, Goryeo, Gwiju battle hero, elderly wise general", "blue cape"),
        ("사명대사",   "Monk General Samyeong, Joseon, Buddhist warrior monk in armor and robes", "grey robe"),
        ("전봉준",     "Jeon Bong-jun, Joseon peasant revolutionary, Donghak rebellion leader", "white robe"),
        ("윤봉길",     "Yoon Bong-gil, Korean independence martyr, modern suit, determined pose", "dark coat"),
        ("강우규",     "Gang U-gyu, elderly Korean independence fighter, aged fierce spirit", "dark coat"),
        ("이순신",     "Admiral Yi Sun-sin, Joseon navy commander, ocean waves backdrop, sword and bow", "navy blue cape"),
        ("주몽",       "King Jumong, Goguryeo founder, legendary archer, divine glowing bow", "forest green cape"),
        ("이성계",     "King Yi Seonggye, Joseon founder, master archer, majestic royal pose", "royal blue cape"),
        ("곽재우",     "General Gwak Jae-u, Red Coat General Joseon, guerrilla warrior in red coat", "red coat"),
        ("안중근",     "Ahn Jung-geun, Korean independence fighter, modern military, resolute pose", "dark cape"),
        ("홍범도",     "General Hong Beom-do, Bongodong battle hero, sharpshooter, rifle pose", "dark coat"),
        ("온조",       "King Onjo, Baekje founder, Han river backdrop, founding king pose", "blue cape"),
        ("박혁거세",   "King Bak Hyeokgeose, Silla founder, divine birth, radiant golden aura", "white robe"),
        ("장보고",     "General Jang Bogo, Silla sea king, maritime admiral, ocean backdrop", "teal cape"),
        ("정몽주",     "Jeong Mong-ju, Goryeo loyalist scholar, ink brush and sword", "scholar robes"),
        ("황희",       "Hwang Hui, Joseon prime minister, wise elderly statesman", "official robes"),
        ("세종대왕",   "King Sejong the Great, Joseon, holding Hunminjeongeum scroll, wise king", "royal robes"),
        ("장영실",     "Jang Yeong-sil, Joseon inventor, holding astronomical instrument armillary sphere", "scholar robes"),
        ("권율",       "General Gwon Yul, Haengju fortress defender, commanding general pose", "blue cape"),
        ("김시민",     "General Kim Si-min, Jinju castle defender, wounded but standing firm", "dark armor"),
        ("논개",       "Nongae, Joseon heroic court lady, elegant dress, flowing river backdrop", "silk robes"),
        ("유관순",     "Yu Gwan-sun, March 1st movement heroine, young fierce spirit, Korean flag", "white hanbok"),
        ("허준",       "Heo Jun, Joseon royal physician, Dongeuibogam medical book, healer", "physician robes"),
        ("이황",       "Yi Hwang Toegye, Joseon Neo-Confucian scholar, scholarly flowing robes", "scholar robes"),
        ("이이",       "Yi I Yulgok, Joseon scholar warrior, ten thousand soldiers proposal", "scholar robes"),
        ("원효",       "Wonhyo, Silla Buddhist monk, enlightened radiant aura, monk robes", "monk robes"),
        ("선덕여왕",   "Queen Seondeok, Silla, first female ruler, crown and regal queen robes", "royal robes"),
    ],
    "cn": [
        ("조운",   "Zhao Yun Zilong, Shu Han, white dragon armor, silver spear, galloping heroic pose", "white cape"),
        ("관우",   "Guan Yu, Shu Han, iconic green battle robe, Green Dragon halberd, divine warrior", "green robe"),
        ("조조",   "Cao Cao, Wei king, black and gold armor, calculating ambitious warlord", "black cape"),
        ("장료",   "Zhang Liao, Wei general, Hefei battle hero, fierce intimidating commander", "dark cape"),
        ("감녕",   "Gan Ning, Wu general, bells on armor, river pirate turned fearless general", "teal cape"),
        ("마초",   "Ma Chao, Shu, silver armor, raging battle pose, western warlord", "silver cape"),
        ("위연",   "Wei Yan, Shu general, brutal strength pose, rebellious fierce aura", "dark red cape"),
        ("손책",   "Sun Ce, Wu founder, little conqueror, dynamic young warrior", "crimson cape"),
        ("여몽",   "Lu Meng, Wu, scholar general, capturing Jing province, transformed warrior", "blue cape"),
        ("하후연", "Xiahou Yuan, Wei, lightning speed commander, rapid attack dynamic pose", "dark cape"),
        ("방덕",   "Pang De, Wei, coffin warrior, defiant heroic last stand pose", "dark cape"),
        ("장비",   "Zhang Fei, Shu, Changban bridge, thundering mighty shout, serpent spear", "black cape"),
        ("허저",   "Xu Zhu, Wei bodyguard, massive powerful frame, loyal fierce warrior", "iron armor"),
        ("전위",   "Dian Wei, Wei, dual halberds raised, ferocious unstoppable guard", "heavy armor"),
        ("강유",   "Jiang Wei, Shu, northern expedition, inheritor of Zhuge Liang will", "blue cape"),
        ("정보",   "Cheng Pu, Wu, elder founding general, seasoned veteran warrior", "dark cape"),
        ("주태",   "Zhou Tai, Wu, scarred warrior body, loyal protector of Sun Quan", "grey cape"),
        ("능통",   "Ling Tong, Wu, filial piety warrior, fierce dual weapon fighter", "orange cape"),
        ("하후돈", "Xiahou Dun, Wei, one-eyed dragon, eyepatch, consumed his own eye legend", "dark cape"),
        ("서황",   "Xu Huang, Wei, disciplined commander, great battle axe weapon", "dark cape"),
        ("악진",   "Yue Jin, Wei, vanguard charge specialist, aggressive forward pose", "blue cape"),
        ("주유",   "Zhou Yu, Wu, handsome genius strategist, feathered fan, Red Cliffs fire", "blue robe"),
        ("태사자", "Taishi Ci, Wu, divine archer, twin short halberds, bold warrior", "green cape"),
        ("황충",   "Huang Zhong, Shu, elderly white-haired archer, powerful bow drawn pose", "golden cape"),
        ("유비",   "Liu Bei, Shu Han emperor, benevolent ruler pose, dual swords, kind face", "yellow robe"),
        ("제갈량", "Zhuge Liang, Shu, feathered fan, divine strategist, flowing scholarly robes", "white robe"),
        ("사마의", "Sima Yi, Wei, scheming strategist, cold calculating gaze, dark robes", "dark robe"),
        ("손권",   "Sun Quan, Wu emperor, steadfast ruler, holding territory firm", "green robe"),
        ("육손",   "Lu Xun, Wu, young genius strategist, Yiling victory, flame backdrop", "blue robe"),
        ("방통",   "Pang Tong, Shu, phoenix fledgling strategist, brilliant tactician robes", "dark robe"),
        ("황개",   "Huang Gai, Wu, elder loyal general, Red Cliffs fire attack", "scarlet cape"),
        ("노숙",   "Lu Su, Wu, diplomat strategist, alliance architect, calm dignified pose", "blue robe"),
        ("조인",   "Cao Ren, Wei, fortress defender general, iron wall commander", "heavy armor"),
        ("정욱",   "Cheng Yu, Wei, cunning ruthless advisor, scheming expression", "dark robe"),
        ("가후",   "Jia Xu, Wei, survival tactician, poison advisor, calculating smile", "grey robe"),
        ("순욱",   "Xun Yu, Wei, principled advisor, tragic loyalist, noble expression", "white robe"),
        ("곽가",   "Guo Jia, Wei, genius young advisor, brilliant tactician who died young", "dark robe"),
        ("서서",   "Xu Shu, filial piety warrior, torn loyalty, melancholic determined pose", "travel cloak"),
        ("마량",   "Ma Liang, Shu, white-browed scholar advisor, distinguished features", "scholar robe"),
        ("조비",   "Cao Pi, Wei emperor, literary emperor, refined ruthless ruler", "imperial robe"),
    ],
    "world": [
        ("알렉산더 대왕",    "Alexander the Great, Macedonian, Corinthian helmet, muscle cuirass, divine conqueror aura", "purple cape"),
        ("나폴레옹",         "Napoleon Bonaparte, French emperor, bicorne hat, grey military coat, emperor pose", "dark blue coat"),
        ("율리우스 카이사르","Julius Caesar, Roman general, laurel wreath, Roman lorica armor, Rubicon pose", "red cape"),
        ("한니발 바르카",    "Hannibal Barca, Carthage, war elephant backdrop, genius tactician armor", "purple cape"),
        ("칭기즈칸",         "Genghis Khan, Mongol, fur and leather steppe armor, vast empire conqueror", "dark fur cloak"),
        ("아킬레스",         "Achilles, Greek mythology, divine invincible warrior, Trojan war bronze armor", "bronze armor"),
        ("살라딘",           "Saladin, Islamic sultan, chainmail armor, curved scimitar, Jerusalem backdrop", "white cape"),
        ("리처드 사자심왕",  "Richard the Lionheart, English crusader king, cross armor, holy war crusader", "red cross surcoat"),
        ("아틸라",           "Attila the Hun, fur armor, nomadic warlord, scourge of God fearsome aura", "dark fur cape"),
        ("티무르",           "Timur the Lame, Timurid empire, Central Asian ornate armor, great conqueror", "golden armor"),
        ("수부타이",         "Subutai, Mongol mastermind general, European campaign, iron mask helmet", "fur cloak"),
        ("스키피오 아프리카누스", "Scipio Africanus, Roman, defeated Hannibal at Zama, triumphant general", "red cape"),
        ("프리드리히 대왕",  "Frederick the Great, Prussian, tricorne hat, Prussian blue coat, Seven Years War", "blue coat"),
        ("구스타프 아돌프",  "Gustavus Adolphus, Swedish, lion of the north, Thirty Years War general", "golden armor"),
        ("에르빈 로멜",      "Erwin Rommel, German desert fox, North Africa, military cap and goggles", "tan military coat"),
        ("조지 패튼",        "George Patton, American general, ivory handled pistols, WWII tank commander", "olive uniform"),
        ("칼 12세",          "Charles XII, Swedish warrior king, great northern war, relentless warrior", "blue coat"),
        ("투트모세 3세",     "Thutmose III, Egyptian pharaoh, greatest conqueror, blue khepresh war crown", "pharaoh armor"),
        ("라메세스 2세",     "Ramesses II, Egyptian pharaoh, Kadesh battle, chariot warrior, golden armor", "golden armor"),
        ("시몬 볼리바르",    "Simon Bolivar, South American liberator, military uniform, freedom fighter pose", "gold epaulettes"),
        ("알라리크 1세",     "Alaric I, Visigoth king, sacked Rome, Gothic warrior armor", "dark cape"),
        ("레오니다스 1세",   "Leonidas I, Spartan king, 300 warriors, Thermopylae, iconic Spartan crimson cape", "crimson cape"),
        ("스파르타쿠스",     "Spartacus, Roman gladiator rebel leader, broken chains, uprising warrior", "gladiator armor"),
        ("헥토르",           "Hector of Troy, greatest Trojan hero, defending city walls, noble warrior", "bronze armor"),
        ("드라쿨라",         "Vlad III Dracula, Wallachian, impalement terror, dark medieval armor", "dark crimson cape"),
        ("가이우스 마리우스","Gaius Marius, Roman military reformer, saved Rome from barbarians", "red cape"),
        ("율리시스 그랜트",  "Ulysses S. Grant, Union general, American Civil War, determined commander", "blue uniform"),
        ("체 게바라",        "Che Guevara, Cuban revolutionary, black beret, guerrilla fighter", "olive jacket"),
        ("넬슨 제독",        "Admiral Nelson, British, Trafalgar battle, naval glory, one-armed admiral", "navy uniform"),
        ("프란시스 드레이크","Francis Drake, English privateer, circumnavigation hero, sea captain", "naval coat"),
        ("베르킨게토릭스",   "Vercingetorix, Gaul chieftain, Roman resistance, Celtic warrior armor", "fur cape"),
        ("보아디케아",       "Boudicca, British queen, Roman rebellion, fierce warrior queen, red hair", "celtic armor"),
        ("잔 다르크",        "Joan of Arc, French heroine, divine mission, shining armor and standard banner", "white armor"),
        ("블랙 프린스",      "Edward the Black Prince, Hundred Years War, iconic black armor", "black armor"),
        ("레오니다스",       "Leonidas, Spartan king, 300, iconic red cape and round shield", "red cape"),
        ("타메를란",         "Tamerlane, Central Asian conqueror, Samarkand glory, ornate armor", "golden armor"),
        ("미나모토 요리토모","Minamoto Yoritomo, Japanese shogun, samurai era founder, formal robes", "black formal armor"),
        ("스키피오",         "Scipio, Roman hero, noble general, Hannibal nemesis, triumph pose", "red cape"),
        ("아틸라",           "Attila, Hun warlord, fearsome nomad conqueror, steppe warrior aura", "fur armor"),
        ("살라딘",           "Saladin, noble Islamic general, chivalry and honor, sword raised", "white robes"),
    ],
}


def make_prompt(hero_desc: str, cape: str, shot: str) -> str:
    if shot == "full":
        return (
            f"dark fantasy oil painting, {hero_desc}, {cape}, "
            "full body standing heroic pose, "
            f"{STYLE_PROMPT}"
        )
    else:
        return (
            f"dark fantasy oil painting, {hero_desc}, {cape}, "
            "close-up bust portrait, face and upper body, determined heroic expression, "
            f"{STYLE_PROMPT}"
        )


def generate_image(prompt: str, save_path: Path) -> bool:
    if save_path.exists():
        print(f"  ⏭  이미 존재: {save_path.name}")
        return True
    try:
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1792",   # 세로형 (전신/초상화 모두)
            quality="standard",
            n=1,
        )
        image_url = response.data[0].url
        img_data = requests.get(image_url).content
        save_path.parent.mkdir(parents=True, exist_ok=True)
        save_path.write_bytes(img_data)
        print(f"  ✅  저장: {save_path.name}")
        return True
    except Exception as e:
        print(f"  ❌  실패: {save_path.name} — {e}")
        return False


def main():
    total = sum(len(v) for v in HEROES.values()) * 2
    done = 0

    for faction, heroes in HEROES.items():
        print(f"\n{'='*50}")
        print(f"  세력: {faction.upper()} ({len(heroes)}명)")
        print(f"{'='*50}")

        for name, desc, cape in heroes:
            for shot in ["full", "bust"]:
                done += 1
                save_path = OUTPUT_DIR / faction / f"{name}_{shot}.png"
                prompt = make_prompt(desc, cape, shot)
                print(f"\n[{done}/{total}] {name} — {shot}")
                generate_image(prompt, save_path)
                time.sleep(DELAY)

    print(f"\n🎉 완료! {OUTPUT_DIR} 폴더 확인하세요.")


if __name__ == "__main__":
    main()
