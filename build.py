#!/usr/bin/env python3
"""Keybox 사이트(https://wlswo.me/keybox/)를 만든다: 소개, 지원, 개인정보 처리방침. 영어(기본), 한국어, 일본어, 스페인어.

  python3 -I build.py     폴더마다 index.html을 다시 만든다

- 개인정보 처리방침의 본문과 앱의 버튼 이름은 앱의 번역(Localizable.xcstrings)에서 가져온다. 앱과 사이트의 말이 달라지지 않는다.
  글 안의 [[설정]]은 앱에서 그 버튼이 그 언어로 보이는 이름으로 바뀐다.
- 사진은 앱 저장소의 Store/screenshots/out에서 가져온다(Pillow 필요).
- GitHub Pages가 이 폴더를 그대로 보여 준다(빌드 단계 없음). 가운뎃점은 쓰지 않는다.
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent
APP = ROOT.parent / "keybox"
SITE = "https://wlswo.me/keybox"
MAIL = "keybox@wlswo.me"
STORE = ""  # 출시한 뒤 https://apps.apple.com/app/id… 를 적으면 받기 버튼이 나온다.
LANGS = ["en", "ko", "ja", "es"]
NAMES = {"en": "English", "ko": "한국어", "ja": "日本語", "es": "Español"}
PAGES = ["", "support/", "privacy/"]
CATALOG = json.load(open(APP / "Keybox/Resources/Localizable.xcstrings", encoding="utf-8"))["strings"]
LISTING = json.load(open(APP / "Store/metadata.json", encoding="utf-8"))

TEXT = {
    "en": {
        "support": "Support", "privacy": "Privacy", "home": "Home", "get": "Download on the App Store", "soon": "Coming soon to the App Store",
        "lead": "Passwords, passkeys, cards and ID photos in a vault on your iPhone. No sign-up, and we don't run a server.",
        "points": [("Stays with you", "Your vault is encrypted on your iPhone and opens without an internet connection."),
                   ("Only you can open it", "Your master password isn't stored anywhere. Without it, neither Apple nor we can open your vault."),
                   ("Fills in for you", "Log in to apps and websites with AutoFill, passkeys included."),
                   ("Knows what's at risk", "Find weak, reused and breached passwords, and replace them with strong ones.")],
        "contact": "Contact", "mail": "Email {m}. Never send us your master password or any password. We'll never ask for them.",
        "faq_title": "FAQ", "updated": "Last updated: December 27, 2026",
        "faq": [("I forgot my master password", "We can't recover it or open your vault for you, because it isn't stored anywhere. If you've saved an encrypted backup, start over and restore the backup with the password you set for it."),
                ("How do I turn on AutoFill?", "Open the iPhone Settings app, go to General, AutoFill & Passwords, and turn on Keybox. In Keybox, you can check it under [[설정]], [[자동 완성]]."),
                ("How do I move from another password app?", "Export your passwords as a CSV file from that app or browser, then open it in Keybox under [[설정]], [[가져오기와 백업]]. The CSV file isn't encrypted, so delete it afterward."),
                ("How do I move to a new iPhone?", "Create an encrypted backup under [[설정]], [[가져오기와 백업]] and restore it on the new iPhone. With Keybox Pro, you can turn on [[iCloud 동기화]] instead and tap “[[iCloud에서 불러오기]]” on the new iPhone."),
                ("What's the difference between free and Keybox Pro?", "Free includes unlimited items, AutoFill, passkeys, the password generator, Security Checkup, breach check, previous passwords, import and encrypted backup. Keybox Pro adds iCloud sync, 2FA codes, photo and file attachments, cards, identities and SSH keys, Travel Mode and custom fields. When your plan ends, you can still view, edit and export everything you've saved."),
                ("How do I cancel my subscription?", "Open iPhone Settings, tap your name, then Subscriptions. Cancel at least 24 hours before the period ends to avoid the next charge."),
                ("How do I restore a purchase?", "Tap “[[구매 복원]]” on the Keybox Pro screen. Use the same Apple Account you bought it with."),
                ("Which languages does it support?", "Keybox follows your iPhone's language: English, Korean, Japanese or Spanish, and English for other languages.")],
        "extra": [("Email", "We receive email only when you send it, and use it only to reply. We delete it once it's no longer needed, or whenever you ask."),
                  ("Changes to this policy", "If this policy changes, we'll post the new version on this page with a new date.")],
    },
    "ko": {
        "support": "지원", "privacy": "개인정보 처리방침", "home": "소개", "get": "App Store에서 받기", "soon": "App Store 출시 준비 중",
        "lead": "비밀번호, 패스키, 카드, 신분증 사진까지 내 iPhone 안의 금고에 담으세요. 회원 가입도, 저희가 운영하는 서버도 없습니다.",
        "points": [("내 기기에 있습니다", "보관함은 iPhone 안에서 암호화되고, 인터넷이 없어도 열립니다."),
                   ("나만 열 수 있습니다", "마스터 비밀번호는 어디에도 저장하지 않습니다. 이것 없이는 Apple도 저희도 열 수 없습니다."),
                   ("바로 채워 줍니다", "앱과 웹사이트의 로그인을 자동 완성으로 끝냅니다. 패스키도 됩니다."),
                   ("위험을 알려 줍니다", "취약하거나 재사용했거나 유출된 비밀번호를 찾아 새로 만들어 줍니다.")],
        "contact": "문의", "mail": "{m}로 보내 주세요. 마스터 비밀번호나 저장한 비밀번호는 보내지 마세요. 저희는 절대 묻지 않습니다.",
        "faq_title": "자주 묻는 질문", "updated": "최종 수정일: 2026년 12월 27일",
        "faq": [("마스터 비밀번호를 잊었어요", "어디에도 저장하지 않으므로 저희도 찾아 드리거나 보관함을 열어 드릴 수 없습니다. 암호화 백업을 만들어 두었다면, 새로 시작한 뒤 백업을 만들 때 정한 비밀번호로 복원하세요."),
                ("자동 완성은 어떻게 켜나요?", "iPhone의 설정 앱에서 일반, 자동 완성 및 암호로 가서 Keybox를 켜세요. Keybox의 [[설정]], [[자동 완성]]에서 켜졌는지 볼 수 있습니다."),
                ("다른 비밀번호 앱에서 옮기려면?", "쓰던 앱이나 브라우저에서 비밀번호를 CSV 파일로 내보낸 뒤, Keybox의 [[설정]], [[가져오기와 백업]]에서 여세요. CSV 파일은 암호화되어 있지 않으니 옮긴 뒤 지우세요."),
                ("새 iPhone으로 옮기려면?", "[[설정]], [[가져오기와 백업]]에서 암호화 백업을 만들어 새 iPhone에서 복원하세요. Keybox Pro라면 [[iCloud 동기화]]를 켜고, 새 iPhone에서 ‘[[iCloud에서 불러오기]]’를 눌러도 됩니다."),
                ("무료와 Keybox Pro는 무엇이 다른가요?", "무료로 항목 수 제한 없는 저장, 자동 완성, 패스키, 비밀번호 생성기, 보안 진단, 유출 확인, 이전 비밀번호 기록, 가져오기, 암호화 백업을 쓸 수 있습니다. Keybox Pro에는 iCloud 동기화, 2단계 인증 코드, 사진과 파일 첨부, 카드와 신원 정보와 SSH 키, 여행 모드, 추가 칸이 더해집니다. 이용 기간이 끝나도 저장해 둔 항목은 계속 보고, 고치고, 내보낼 수 있습니다."),
                ("구독을 해지하려면?", "iPhone 설정에서 내 이름, 구독으로 가서 해지하세요. 기간이 끝나기 24시간 전까지 해지하면 다음 결제가 되지 않습니다."),
                ("구매를 복원하려면?", "Keybox Pro 화면에서 ‘[[구매 복원]]’을 누르세요. 구매한 Apple 계정과 같은 계정이어야 합니다."),
                ("어떤 언어를 지원하나요?", "iPhone의 언어를 따릅니다. 한국어, 영어, 일본어, 스페인어이고 그 밖의 언어에서는 영어로 나옵니다.")],
        "extra": [("이메일 문의", "직접 보낸 경우에만 받으며 답변에만 씁니다. 필요가 없어지거나 요청하면 지웁니다."),
                  ("방침이 바뀔 때", "이 방침을 바꾸면 이 페이지에 올리고 최종 수정일을 고칩니다.")],
    },
    "ja": {
        "support": "サポート", "privacy": "プライバシーポリシー", "home": "紹介", "get": "App Storeからダウンロード", "soon": "App Storeで近日公開",
        "lead": "パスワード、パスキー、カード、身分証の写真まで、iPhoneの中の保管庫に。会員登録も、開発者が運営するサーバーもありません。",
        "points": [("手元にあります", "保管庫はiPhoneの中で暗号化され、インターネットがなくても開けます。"),
                   ("自分だけが開けます", "マスターパスワードはどこにも保存しません。これがなければ、Appleも開発者も開けません。"),
                   ("すぐに入力します", "アプリやWebサイトのログインを自動入力で。パスキーにも対応しています。"),
                   ("危険を知らせます", "弱いパスワード、使い回し、漏えいしたパスワードを見つけ、強いものに変えられます。")],
        "contact": "お問い合わせ", "mail": "{m} までお送りください。マスターパスワードや保存したパスワードは送らないでください。こちらからお聞きすることは決してありません。",
        "faq_title": "よくある質問", "updated": "最終更新日：2026年12月27日",
        "faq": [("マスターパスワードを忘れました", "どこにも保存していないため、開発者にも復元したり保管庫を開いたりすることはできません。暗号化バックアップがある場合は、最初からやり直した後、バックアップの作成時に設定したパスワードで復元してください。"),
                ("自動入力をオンにするには？", "iPhoneの設定アプリで、一般、自動入力とパスワードを開き、Keyboxをオンにしてください。Keyboxの[[설정]]、[[자동 완성]]で確認できます。"),
                ("ほかのパスワードアプリから移すには？", "使っているアプリやブラウザからパスワードをCSVファイルで書き出し、Keyboxの[[설정]]、[[가져오기와 백업]]で開いてください。CSVファイルは暗号化されていないため、移した後に削除してください。"),
                ("新しいiPhoneに移すには？", "[[설정]]、[[가져오기와 백업]]で暗号化バックアップを作成し、新しいiPhoneで復元してください。Keybox Proなら、[[iCloud 동기화]]をオンにして、新しいiPhoneで「[[iCloud에서 불러오기]]」をタップしても移せます。"),
                ("無料版とKeybox Proの違いは？", "無料で、項目数の制限がない保存、自動入力、パスキー、パスワード生成、セキュリティ診断、漏えいチェック、以前のパスワードの記録、読み込み、暗号化バックアップが使えます。Keybox Proでは、iCloud同期、2段階認証コード、写真とファイルの添付、カードと個人情報とSSH鍵、トラベルモード、カスタム欄が加わります。利用期間が終わっても、保存した項目はそのまま表示、編集、書き出しができます。"),
                ("サブスクリプションを解約するには？", "iPhoneの設定で自分の名前、サブスクリプションから解約できます。期間が終わる24時間前までに解約すると、次の請求はありません。"),
                ("購入を復元するには？", "Keybox Proの画面で「[[구매 복원]]」をタップしてください。購入したときと同じApple Accountが必要です。"),
                ("対応している言語は？", "iPhoneの言語に合わせます。日本語、英語、韓国語、スペイン語に対応し、それ以外の言語では英語で表示されます。")],
        "extra": [("メールでのお問い合わせ", "ご自身で送っていただいた場合にのみ受け取り、返信のためだけに使います。不要になったとき、またはご依頼があったときに削除します。"),
                  ("ポリシーの変更", "このポリシーを変更した場合は、このページに掲載し、最終更新日を改めます。")],
    },
    "es": {
        "support": "Ayuda", "privacy": "Privacidad", "home": "Inicio", "get": "Descargar en el App Store", "soon": "Próximamente en el App Store",
        "lead": "Contraseñas, llaves de acceso, tarjetas y fotos de tus documentos en una caja fuerte en tu iPhone. Sin registro ni servidores nuestros.",
        "points": [("Se queda contigo", "Tu caja fuerte se cifra en tu iPhone y se abre sin conexión a internet."),
                   ("Solo tú puedes abrirla", "Tu contraseña maestra no se guarda en ningún lugar. Sin ella, ni Apple ni nosotros podemos abrirla."),
                   ("Rellena por ti", "Inicia sesión en apps y sitios web con el autorrelleno, también con llaves de acceso."),
                   ("Te avisa de los riesgos", "Encuentra contraseñas débiles, repetidas y filtradas, y cámbialas por otras seguras.")],
        "contact": "Contacto", "mail": "Escribe a {m}. No nos envíes tu contraseña maestra ni ninguna otra. Nunca te las pediremos.",
        "faq_title": "Preguntas frecuentes", "updated": "Última actualización: 27 de diciembre de 2026",
        "faq": [("Olvidé mi contraseña maestra", "No se guarda en ningún lugar, así que no podemos recuperarla ni abrir la caja fuerte por ti. Si guardaste una copia de seguridad cifrada, empieza de nuevo y restáurala con la contraseña que elegiste para ella."),
                ("¿Cómo activo el autorrelleno?", "Abre la app Ajustes del iPhone, entra en General, Autorrelleno y contraseñas, y activa Keybox. En Keybox puedes comprobarlo en [[설정]], [[자동 완성]]."),
                ("¿Cómo me cambio desde otra app de contraseñas?", "Exporta tus contraseñas en un archivo CSV desde esa app o navegador y ábrelo en Keybox, en [[설정]], [[가져오기와 백업]]. El archivo CSV no está cifrado, así que bórralo después."),
                ("¿Cómo paso todo a un iPhone nuevo?", "Crea una copia de seguridad cifrada en [[설정]], [[가져오기와 백업]] y restáurala en el iPhone nuevo. Con Keybox Pro también puedes activar [[iCloud 동기화]] y tocar “[[iCloud에서 불러오기]]” en el iPhone nuevo."),
                ("¿Qué diferencia hay entre la versión gratis y Keybox Pro?", "Gratis tienes elementos sin límite, autorrelleno, llaves de acceso, generador de contraseñas, revisión de seguridad, comprobación de filtraciones, contraseñas anteriores, importación y copia de seguridad cifrada. Keybox Pro añade sincronización con iCloud, códigos de verificación (2FA), fotos y archivos adjuntos, tarjetas, identidades y claves SSH, modo viaje y campos personalizados. Cuando termine tu plan, podrás seguir viendo, editando y exportando todo lo que hayas guardado."),
                ("¿Cómo cancelo la suscripción?", "Abre Ajustes del iPhone, toca tu nombre y luego Suscripciones. Cancela al menos 24 horas antes de que termine el periodo para evitar el siguiente cobro."),
                ("¿Cómo restauro una compra?", "Toca “[[구매 복원]]” en la pantalla de Keybox Pro. Usa la misma cuenta de Apple con la que compraste."),
                ("¿En qué idiomas está?", "Keybox usa el idioma de tu iPhone: español, inglés, coreano o japonés, e inglés en los demás casos.")],
        "extra": [("Correo electrónico", "Solo recibimos correos cuando tú los envías, y los usamos únicamente para responder. Los borramos cuando ya no hacen falta o cuando lo pidas."),
                  ("Cambios en esta política", "Si esta política cambia, publicaremos la nueva versión en esta página con una nueva fecha.")],
    },
}

# 앱의 개인정보 처리방침(PrivacyPolicyView.swift)과 같은 순서. 목록은 셋째 항목 아래에 온다.
POLICY = ["수집하지 않습니다", "저장하는 곳", "네트워크를 쓰는 때", "iOS에 알리는 것", "지우기"]

HEADLINE = {"ko": "회사 서버에 맡기지 않는\n나만의 금고", "en": "Your private vault,\noff company servers", "ja": "企業のサーバーに\n預けない自分の金庫", "es": "Tu caja fuerte,\nsin servidores nuestros"}


def app_text(lang, key):
    return CATALOG[key]["localizations"][lang]["stringUnit"]["value"]


def policy(lang):
    """앱의 화면 코드에서 문장의 차례를 읽고, 번역은 카탈로그에서 가져온다."""
    code = (APP / "Keybox/Features/Settings/PrivacyPolicyView.swift").read_text(encoding="utf-8")
    pairs = re.findall(r'section\(String\(localized: "([^"]+)"\), String\(localized: "([^"]+)"\)\)', code)
    rows = re.findall(r'LimitRow\(text: String\(localized: "([^"]+)"\)\)', code)
    assert [title for title, _ in pairs] == POLICY and len(rows) == 4, "앱의 개인정보 처리방침 구성이 바뀌었습니다. 이 함수를 고치세요."
    parts = []
    for title, body in pairs:
        extra = "<ul>" + "".join(f"<li>{esc(app_text(lang, row))}</li>" for row in rows) + "</ul>" if title == "네트워크를 쓰는 때" else ""
        parts.append((app_text(lang, title), f"<p>{esc(app_text(lang, body))}</p>{extra}"))
    return parts + [(title, f"<p>{esc(body)}</p>") for title, body in TEXT[lang]["extra"]]


def esc(text):
    # 앱과 같은 둥근 아포스트로피를 쓴다.
    return html.escape(re.sub(r"(?<=\w)'(?=\w)", "’", text), quote=False)


def words(lang, text):
    return esc(re.sub(r"\[\[(.+?)\]\]", lambda found: app_text(lang, found.group(1)), text))


def href(lang, page, depth):
    return "../" * depth + ("" if lang == "en" else lang + "/") + page or "./"


def url(lang, page):
    return f"{SITE}/" + ("" if lang == "en" else lang + "/") + page


def mail(text):
    return esc(text).replace("{m}", f'<a href="mailto:{MAIL}">{MAIL}</a>')


def layout(lang, page, title, description, body):
    say, depth = TEXT[lang], (0 if lang == "en" else 1) + page.count("/")
    up = "../" * depth
    links = "".join(f'<a href="{href(lang, target, depth)}"{" aria-current=page" if target == page else ""}>{say[name]}</a>' for target, name in (("support/", "support"), ("privacy/", "privacy")))
    languages = "".join(f'<a lang="{other}" hreflang="{other}" href="{href(other, page, depth)}"{" aria-current=true" if other == lang else ""}>{NAMES[other]}</a>' for other in LANGS)
    alternates = "".join(f'<link rel="alternate" hreflang="{other}" href="{url(other, page)}">' for other in LANGS)
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url(lang, page)}">{alternates}<link rel="alternate" hreflang="x-default" href="{url('en', page)}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(description)}"><meta property="og:image" content="{SITE}/assets/og-{lang}.jpg">
<meta name="theme-color" content="#F5F5F7"><link rel="icon" href="{up}assets/icon.png"><link rel="apple-touch-icon" href="{up}assets/icon.png"><link rel="stylesheet" href="{up}assets/site.css"></head>
<body><header><a class="mark" href="{href(lang, '', depth)}" aria-label="Keybox"><canvas data-word="KEYBOX"></canvas></a><nav>{links}</nav></header>
<main>{body}</main>
<footer><nav>{languages}</nav><p>© 2026 Keybox</p></footer>
<script src="{up}assets/dots.js"></script></body></html>
"""


def home(lang):
    say, depth = TEXT[lang], 0 if lang == "en" else 1
    title = esc(HEADLINE[lang]).replace("\n", "<br>")
    get = f'<a class="get" href="{STORE}">{say["get"]}</a>' if STORE else f'<span class="soon">{say["soon"]}</span>'
    shots = "".join(f'<img src="{"../" * depth}assets/shots/{lang}-{n}.jpg" width="660" height="1434" alt="" loading="lazy">' for n in (1, 2, 3, 7))
    points = "".join(f"<li><h2>{esc(name)}</h2><p>{esc(text)}</p></li>" for name, text in say["points"])
    return layout(lang, "", LISTING[lang]["name"], say["lead"], f"""<section class="hero"><canvas class="field" data-field aria-hidden="true"></canvas>
<h1>{title}</h1><p>{esc(say["lead"])}</p>{get}</section><ul class="points">{points}</ul><section class="shots" tabindex="0">{shots}</section>""")


def support(lang):
    say = TEXT[lang]
    faq = "".join(f"<details><summary>{esc(ask)}</summary><p>{words(lang, answer)}</p></details>" for ask, answer in say["faq"])
    return layout(lang, "support/", f'{say["support"]} | Keybox', say["lead"],
                  f'<article><h1>{say["support"]}</h1><h2>{say["contact"]}</h2><p>{mail(say["mail"])}</p><h2>{say["faq_title"]}</h2>{faq}</article>')


def privacy(lang):
    say = TEXT[lang]
    title = app_text(lang, "개인정보 처리방침")
    lead = app_text(lang, "저희가 받는\n개인정보는 없습니다").replace("\n", " " if lang != "ja" else "")
    sections = "".join(f"<h2>{esc(name)}</h2>{body}" for name, body in policy(lang))
    return layout(lang, "privacy/", f"{title} | Keybox", lead,
                  f'<article><h1>{esc(title)}</h1><p class="date">{say["updated"]}</p><p class="lead">{esc(lead)}</p>{sections}<h2>{say["contact"]}</h2><p><a href="mailto:{MAIL}">{MAIL}</a></p></article>')


def pictures():
    from PIL import Image
    shots = ROOT / "assets" / "shots"
    shots.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        for n in (1, 2, 3, 7):
            Image.open(APP / f"Store/screenshots/out/{lang}/{n}.png").resize((660, 1434), Image.LANCZOS).save(shots / f"{lang}-{n}.jpg", quality=84, optimize=True)
        still = Image.open(APP / f"Store/video/out/keybox-search-{lang}.png").convert("RGB")
        high = still.width * 630 // 1200
        still.crop((0, (still.height - high) // 2, still.width, (still.height + high) // 2)).resize((1200, 630), Image.LANCZOS).save(ROOT / "assets" / f"og-{lang}.jpg", quality=86)
    icon = next((APP / "Keybox/Resources/Assets.xcassets/AppIcon.appiconset").glob("*.png"))
    Image.open(icon).convert("RGB").resize((180, 180), Image.LANCZOS).save(ROOT / "assets" / "icon.png")


def main():
    pictures()
    for lang in LANGS:
        for page, make in zip(PAGES, (home, support, privacy)):
            target = ROOT / ("" if lang == "en" else lang) / page / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            text = make(lang)
            assert "·" not in text and "[[" not in text, (lang, page)
            target.write_text(text, encoding="utf-8")
    (ROOT / ".nojekyll").touch()
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(
        f"<url><loc>{url(lang, page)}</loc></url>" for lang in LANGS for page in PAGES) + "</urlset>\n", encoding="utf-8")
    print("만들었습니다:", len(LANGS) * len(PAGES), "쪽")


if __name__ == "__main__":
    main()
