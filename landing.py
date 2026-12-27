"""소개 화면의 글과 구성. 앱 화면에 나오는 이름은 앱의 번역에서 가져온다(ui). 가운뎃점은 쓰지 않는다."""
import hashlib

# 예시 보관함(DebugScenario.swift)과 같은 계정. (이름, 로고)
# why와 seen은 앱이 그 비밀번호를 진단하고 유출 확인을 했을 때 실제로 나온 결과다.
DEMO = {
    "ko": {"site": ("네이버", "naver"), "shops": [("쿠팡", "coupang.com"), ("무신사", "musinsa.com")], "weak": "naver1234", "why": "흔히 쓰이는 비밀번호", "seen": "374", "holder": "MINA KIM"},
    "en": {"site": ("Amazon", "amazon.com"), "shops": [("eBay", "ebay"), ("Etsy", "etsy")], "weak": "amazon1234", "why": "연속된 문자 또는 키보드 배열", "seen": "47,299", "holder": "MINA KIM"},
    "ja": {"site": ("Amazon", "amazon.com"), "shops": [("Rakuten", "rakuten"), ("Uniqlo", "uniqlo")], "weak": "amazon1234", "why": "연속된 문자 또는 키보드 배열", "seen": "47,299", "holder": "MINA SATO"},
    "es": {"site": ("Amazon", "amazon.com"), "shops": [("eBay", "ebay"), ("Zara", "zara")], "weak": "amazon1234", "why": "연속된 문자 또는 키보드 배열", "seen": "47,299", "holder": "MINA RUIZ"},
}

HOME = {
    "ko": {
        "kicker": "회원 가입 없이 쓰는", "note": "iPhone 전용, iOS 18 이상", "tour": "앱을 실제로 쓰는 모습", "pause": "멈추기", "play": "재생",
        "cards_title": "비밀번호는 외우지 않아도 됩니다",
        "cards": [("이름만 적으면 주소까지", "사이트 이름을 적으면 주소와 로고를 찾아 함께 저장합니다."),
                  ("로그인 화면에서 간편하게 바로", "Safari와 다른 앱의 로그인 칸을 자동 완성으로 채웁니다."),
                  ("여러 계정도 한 줄로", "한 사이트에서 쓰는 계정을 모아 보여 줍니다."),
                  ("카드도 간편하게 찍어서 추가", "카메라에 비추면 카드 번호와 유효기간을 대신 적습니다."),
                  ("OTP 코드도 한곳에서", "30초마다 바뀌는 코드를 비밀번호 옆에서 봅니다. Google OTP에서 옮길 수도 있습니다."),
                  ("추측하기 어려운 비밀번호를 바로", "긴 비밀번호, 단어 조합, PIN을 만들어 줍니다.")],
        "dark_title": "내 비밀번호는\n내 폰에만", "other": "서버형 앱",
        "sides": ["암호화한 보관함이 내 iPhone에 있습니다", "암호화한 보관함이 회사 서버에 있습니다"],
        "facts": [("마스터 비밀번호는 저장하지 않습니다", "이것 없이는 Apple도 저희도 열 수 없습니다."),
                  ("다른 앱에 다녀오면 잠겨 있습니다", "Face ID나 마스터 비밀번호로 다시 엽니다."),
                  ("복사한 비밀번호는 지웁니다", "1분 뒤 클립보드에서 사라집니다.")],
        "risk_title": "유출된 비밀번호도 빠르게 확인", "risk_lead": "비밀번호는 보내지 않습니다. 해시의 앞 5글자만 써서 대조합니다.",
        "risks": ["유출된 적이 있는 비밀번호인지 확인합니다", "흔하고 약한 비밀번호를 찾아 바꿉니다", "여러 곳에서 같이 쓰는 비밀번호를 찾습니다"],
        "own_title": "수집하는 정보가 없습니다", "own_lead": "저희가 운영하는 서버도, 광고도, 분석 도구도 없습니다.",
        "own": [("iPhone 안에서 암호화", "AES-256-GCM으로 암호화해 이 기기에 저장합니다."), ("iCloud 동기화는 켤 때만", "기기에서 암호화한 뒤 내 iCloud에 올립니다."),
                ("인터넷이 없어도 열립니다", "비행기 안에서도 비밀번호를 볼 수 있습니다."), ("암호화 백업", "파일로 만들어 직접 보관하고 복원합니다.")],
        "all": "모든 질문 보기", "last": "이제 나만의 금고에\n담아 두세요",
    },
    "en": {
        "kicker": "No account needed", "note": "For iPhone with iOS 18 or later", "tour": "Keybox in use", "pause": "Pause", "play": "Play",
        "cards_title": "Stop memorizing passwords",
        "cards": [("Type a name, get the address", "Enter a site's name and Keybox finds its address and logo."),
                  ("AutoFill logins, right on the page", "Fill in logins in Safari and in other apps."),
                  ("Several accounts, one row", "Accounts for the same site are kept together."),
                  ("Snap a card to add it", "Hold it up to the camera and Keybox fills in the number and expiry date."),
                  ("2FA codes in the same place", "See codes that change every 30 seconds next to your password. You can move them over from Google Authenticator."),
                  ("Hard-to-guess passwords", "Create long passwords, passphrases and PINs.")],
        "dark_title": "Your passwords,\nonly on your iPhone", "other": "Server-based apps",
        "sides": ["Your encrypted vault stays on your iPhone", "Your encrypted vault sits on a company server"],
        "facts": [("Your master password isn't stored", "Without it, neither Apple nor we can open your vault."),
                  ("Locked when you come back", "Open it again with Face ID or your master password."),
                  ("Copied passwords get cleared", "They're gone from the clipboard after a minute.")],
        "risk_title": "Check for leaked passwords, fast", "risk_lead": "Your password is never sent. Only the first 5 characters of its hash are used to look it up.",
        "risks": ["See if a password has ever been leaked", "Find weak, common passwords and replace them", "Find passwords you use in more than one place"],
        "own_title": "We collect nothing", "own_lead": "No server run by us, no ads and no analytics.",
        "own": [("Encrypted on your iPhone", "Your vault is encrypted with AES-256-GCM and stored on this device."), ("iCloud sync, only if you want it", "It's encrypted on your device before it goes to your own iCloud."),
                ("Opens without internet", "Your passwords are there even on a plane."), ("Encrypted backup", "Create a backup file, keep it yourself and restore it anytime.")],
        "all": "See all questions", "last": "Keep them in a vault\nof your own",
    },
    "ja": {
        "kicker": "会員登録なしで使える", "note": "iPhone専用、iOS 18以降", "tour": "アプリを実際に使っている様子", "pause": "一時停止", "play": "再生",
        "cards_title": "パスワードは|覚えなくて|大丈夫",
        "cards": [("名前を|入れるだけで|アドレスも", "サイト名を入力すると、アドレスとロゴを見つけて一緒に保存します。"),
                  ("ログイン画面で|かんたん|自動入力", "Safariやほかのアプリのログイン欄に自動で入力します。"),
                  ("複数の|アカウントも|1行に", "同じサイトのアカウントをまとめて表示します。"),
                  ("カードも|撮るだけで|追加", "カメラにかざすと、カード番号と有効期限を代わりに入力します。"),
                  ("2段階認証コードも|同じ場所に", "30秒ごとに変わるコードをパスワードの隣で確認できます。Google Authenticatorからも移せます。"),
                  ("推測されにくい|パスワードを|すぐに", "長いパスワード、単語の組み合わせ、PINを作成します。")],
        "dark_title": "パスワードは\n自分のiPhoneだけに", "other": "サーバー型アプリ",
        "sides": ["暗号化した保管庫は自分のiPhoneの中", "暗号化した保管庫は企業のサーバーの中"],
        "facts": [("マスターパスワードは|保存しません", "これがなければ、Appleも開発者も開けません。"),
                  ("ほかの|アプリから|戻るとロック", "Face IDかマスターパスワードで開き直します。"),
                  ("コピーした|パスワードは|消去", "1分後にクリップボードから消えます。")],
        "risk_title": "漏えいした|パスワードも|すぐ確認", "risk_lead": "パスワードは送信しません。ハッシュの先頭5文字だけで照合します。",
        "risks": ["漏えいした|ことのある|パスワードかを|確認します", "よくある弱い|パスワードを|見つけて|変えます", "使い回している|パスワードを|見つけます"],
        "own_title": "集める情報は|ありません", "own_lead": "開発者が運営するサーバーも、広告も、分析ツールもありません。",
        "own": [("iPhoneの中で|暗号化", "AES-256-GCMで暗号化し、この端末に保存します。"), ("iCloud同期は|オンにした|ときだけ", "端末で暗号化してから、自分のiCloudに保存します。"),
                ("インターネットが|なくても|開けます", "飛行機の中でもパスワードを確認できます。"), ("暗号化|バックアップ", "ファイルを作成して自分で保管し、復元できます。")],
        "all": "すべての質問を見る", "last": "これからは\n自分だけの保管庫に",
    },
    "es": {
        "kicker": "Sin crear una cuenta", "note": "Para iPhone con iOS 18 o posterior", "tour": "Keybox en uso", "pause": "Pausar", "play": "Reproducir",
        "cards_title": "Deja de memorizar contraseñas",
        "cards": [("Escribe un nombre y sale la dirección", "Pon el nombre del sitio y Keybox encuentra su dirección y su logo."),
                  ("Autorrelleno al iniciar sesión", "Rellena tus datos en Safari y en otras apps."),
                  ("Varias cuentas en una sola fila", "Las cuentas de un mismo sitio se muestran juntas."),
                  ("Añade una tarjeta con la cámara", "Enfócala y Keybox escribe el número y el vencimiento."),
                  ("Los códigos 2FA, en el mismo lugar", "Mira los códigos que cambian cada 30 segundos junto a tu contraseña. También puedes traerlos de Google Authenticator."),
                  ("Contraseñas difíciles de adivinar", "Crea contraseñas largas, frases de palabras y PIN.")],
        "dark_title": "Tus contraseñas,\nsolo en tu iPhone", "other": "Apps con servidor",
        "sides": ["Tu caja fuerte cifrada está en tu iPhone", "Tu caja fuerte cifrada está en el servidor de una empresa"],
        "facts": [("Tu contraseña maestra no se guarda", "Sin ella, ni Apple ni nosotros podemos abrir tu caja fuerte."),
                  ("Se bloquea al salir", "Vuelve a abrirla con Face ID o tu contraseña maestra."),
                  ("Lo que copias se borra", "La contraseña desaparece del portapapeles en un minuto.")],
        "risk_title": "Detecta rápido las filtraciones", "risk_lead": "Tu contraseña nunca se envía. Solo se usan los 5 primeros caracteres de su hash para buscarla.",
        "risks": ["Comprueba si una contraseña se ha filtrado", "Encuentra contraseñas débiles y cámbialas", "Encuentra contraseñas que usas en varios sitios"],
        "own_title": "No recopilamos nada", "own_lead": "Sin servidores nuestros, sin anuncios y sin herramientas de análisis.",
        "own": [("Cifrado en tu iPhone", "Tu caja fuerte se cifra con AES-256-GCM y se guarda en este dispositivo."), ("iCloud, solo si lo activas", "Se cifra en tu dispositivo antes de subir a tu propio iCloud."),
                ("Se abre sin internet", "Tus contraseñas están ahí incluso en un avión."), ("Copia de seguridad cifrada", "Crea un archivo, guárdalo tú y restáuralo cuando quieras.")],
        "all": "Ver todas las preguntas", "last": "Guárdalas en una caja\nfuerte solo tuya",
    },
}
PRO_CARDS, PRO_OWN = {3, 4}, {1}
QUESTIONS = (4, 0, 2, 3, 1)  # build.py의 faq에서 고른 순서

ICONS = {
    "copy": '<svg class="i" viewBox="0 0 24 24"><rect x="8.5" y="8.5" width="11" height="11" rx="2.6"/><path d="M15.5 5.6a2 2 0 0 0-1.9-1.4H6.6A2.4 2.4 0 0 0 4.2 6.600v7a2 2 0 0 0 1.4 1.9"/></svg>',
    "check": '<svg class="i" viewBox="0 0 24 24"><path d="m5.5 12.6 4.3 4.3 8.7-9.4"/></svg>',
    "chevron": '<svg class="i" viewBox="0 0 24 24"><path d="m6.5 9.5 5.5 5.5 5.5-5.5"/></svg>',
    "arrow": '<svg class="i" viewBox="0 0 24 24"><path d="M5 12h14m-5.5-5.500L19 12l-5.5 5.5"/></svg>',
    "face": '<svg class="i" viewBox="0 0 24 24"><path d="M4 8V6.500A2.5 2.5 0 0 1 6.5 4H8m8 0h1.500A2.5 2.5 0 0 1 20 6.500V8m0 8v1.500a2.5 2.5 0 0 1-2.5 2.500H16m-8 0H6.500A2.5 2.5 0 0 1 4 17.500V16M8.7 9.300v1.400m6.6-1.400v1.400M12 9.300v3.600h-.9m-2 2.300c1.7 1.5 4.1 1.5 5.8 0"/></svg>',
    "bend": '<svg class="bend" viewBox="0 0 48 46" aria-hidden="true"><path d="M4 6c18-2 31 8 33 31" stroke-dasharray="4 5"/><path d="m29 30 8.5 9 6-10.5"/></svg>',
    "lock": '<svg viewBox="0 0 64 64"><rect x="15" y="28" width="34" height="25" rx="8" fill="#fff"/><path d="M22 29v-7a10 10 0 0 1 20 0v7" fill="none" stroke="#fff" stroke-width="5"/><circle cx="32" cy="40.5" r="4" fill="#8672C9"/></svg>',
    "cloud": '<svg viewBox="0 0 64 64"><path d="M20 47a11 11 0 0 1-1.5-21.900A15 15 0 0 1 47 28.2 9.6 9.6 0 0 1 45.5 47Z" fill="#fff"/><path d="M32 42V31m-5 4.5 5-5 5 5" fill="none" stroke="#6E93C9" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "offline": '<svg viewBox="0 0 64 64" fill="none" stroke="#fff" stroke-width="4.6" stroke-linecap="round"><path d="M13 27a28 28 0 0 1 38 0M20.5 35.500a17 17 0 0 1 23 0"/><circle cx="32" cy="46" r="3.6" fill="#fff" stroke="none"/><path d="M15 50 49 14" stroke="#6FA07C" stroke-width="9"/><path d="M15 50 49 14"/></svg>',
    "backup": '<svg viewBox="0 0 64 64"><path d="M18 17a6 6 0 0 1 6-6h12l11 11v25a6 6 0 0 1-6 6H24a6 6 0 0 1-6-6Z" fill="#fff"/><path d="M36 11v7a4 4 0 0 0 4 4h7Z" fill="#E9C3AE"/><rect x="25.5" y="35" width="14" height="10.5" rx="3" fill="#CF9072"/><path d="M28.5 35.500v-2.500a4 4 0 0 1 8 0v2.5" fill="none" stroke="#CF9072" stroke-width="2.4"/></svg>',
    "pause": '<svg viewBox="0 0 24 24"><g class="on"><rect x="7" y="6" width="3.4" height="12" rx="1.2"/><rect x="13.6" y="6" width="3.4" height="12" rx="1.2"/></g><path class="off" d="M8.5 6.700v10.600a.8.8 0 0 0 1.2.700l8.5-5.300a.8.8 0 0 0 0-1.400L9.7 6a.8.8 0 0 0-1.2.7Z"/></svg>',
}
SAMPLE = "k7#Vq2mXr9!TdL4wZs8@"
PLAN = ["lock", "cloud", "offline", "backup"]


class Page:
    """한 언어의 소개 화면. ui(키)는 앱의 번역, esc는 글 다듬기, logo(이름)는 서비스 로고."""

    def __init__(self, lang, up, ui, esc, kit, marks):
        self.lang, self.up, self.ui, self.esc, self.kit, self.marks, self.say, self.demo = lang, up, lambda key: esc(ui(key)), esc, kit, marks, HOME[lang], DEMO[lang]

    def logo(self, name):
        if "." in name:
            return f'<span class="logo"><img src="{self.up}assets/logos/{self.kit.picture(name)}" width="30" height="30" alt=""></span>'
        path, color = self.kit.outline(name)
        return f'<span class="logo"><svg viewBox="0 0 24 24" aria-hidden="true"><path fill="{color}" d="{path}"/></svg></span>'

    def lines(self, text):
        return self.esc(text).replace("\n", "<br>").replace("|", "<wbr>")  # |는 일본어 제목에서 줄을 바꿔도 되는 자리

    def head(self, title, lead="", center=False):
        lead = f"<p>{self.esc(lead)}</p>" if lead else ""
        return f'<header class="head{" center" if center else ""}"><h2>{self.lines(title)}</h2>{lead}</header>'

    @staticmethod
    def bars(level):
        return f'<i class="bars l{level}">{"<b></b>" * 5}</i>'

    @staticmethod
    def secret(text):
        kind = lambda c: "n" if c.isdigit() else "" if c.isalpha() else "s"
        return "".join(f'<b class="{kind(c)}">{c.replace("&", "&amp;")}</b>' if kind(c) else c for c in text)

    def row(self, name, logo, under, extra="", red=False):
        return f'<div class="row">{self.logo(logo)}<span><strong>{name}</strong><small{" class=red" if red else ""}>{under}</small></span>{extra}</div>'

    # 시연: 가운데는 실제 앱을 녹화한 영상, 양옆은 장면마다 바뀌는 앱의 조각.
    def stage(self):
        ui, demo, copy = self.ui, self.demo, ICONS["copy"]
        sides = [
            [f'<div class="float face">{ICONS["face"]}<strong>Face ID</strong></div>',
             f'<div class="keys">{"".join(f"<kbd>{c}</kbd>" for c in "spot")}</div>',
             f'<div class="float kinds"><strong>{ui("무작위")}</strong><strong>{ui("단어 조합")}</strong><strong>PIN</strong></div>',
             f'<div class="float"><strong>{ui("유출된 비밀번호")}</strong>{self.breached()}</div>'],
            [f'<div class="float">{self.row("GitHub", "github", "mina.dev", copy)}{self.row("Figma", "figma", "mina@example.com", copy)}</div>',
             f'<div class="float found">{self.row("Spotify", "spotify", "spotify.com", ICONS["check"])}</div>',
             f'<div class="float"><div class="top"><strong>{ui("길이")}</strong><canvas data-code="39" style="width:44px;height:26px"></canvas></div><div class="slide"><i></i></div></div>',
             f'<div class="float"><strong>{ui("재사용한 비밀번호")}</strong>{self.shops()}</div>'],
        ]
        floats = ["".join(f'<div data-at="{n}">{card}</div>' for n, card in enumerate(side)) for side in sides]
        source = f"{self.up}assets/tour-{self.lang}"
        return f"""<section class="stage" data-stage="{",".join(map(str, self.marks))}" data-scene="0" aria-label="{self.esc(self.say["tour"])}"><div class="wall">
<div class="floats" aria-hidden="true">{floats[0]}</div>
<div class="phone"><video src="{source}.mp4" poster="{source}.jpg" width="600" height="1304" muted loop playsinline preload="metadata" aria-hidden="true"></video></div>
<div class="floats" aria-hidden="true">{floats[1]}</div>
<button type="button" class="hold" aria-label="{self.say["pause"]}" data-play="{self.say["play"]}" data-pause="{self.say["pause"]}">{ICONS["pause"]}</button></div></section>"""

    def breached(self):
        site, logo = self.demo["site"]
        return self.row(site, logo, self.ui("유출 자료에서 %@번 발견").replace("%@", self.demo["seen"]), red=True)

    def shops(self):
        return "".join(self.row(name, logo, "mina@example.com") for name, logo in self.demo["shops"])

    def cards(self):
        ui, copy, (site, logo) = self.ui, ICONS["copy"], self.demo["site"]
        found = [("Spotify", "spotify", "spotify.com"), ("Spotify for Artists", "artists.spotify.com", "artists.spotify.com"), ("SpotHero", "spothero.com", "spothero.com")]
        art = [
            f'<div class="ui find" data-act="find"><label>{ui("이름")}<span class="typed"><em>spot</em></span></label><div class="list">{"".join(self.row(*item) for item in found)}</div></div>',
            f'<div class="ui fill" data-act="fill"><label>{ui("아이디 or 이메일")}<span><em>mina@example.com</em></span></label><label>{ui("비밀번호")}<span><em class="dots">••••••••••••</em></span></label><div class="pill">{ICONS["face"]}<span><strong>mina@example.com</strong><small>Keybox</small></span></div></div>',
            f'<div class="ui group">{self.row(site, logo, ui("계정 %lld개").replace("%lld", "2"), ICONS["chevron"])}<div class="row sub"><span>mina_k</span>{copy}</div><div class="row sub"><span>mina.work</span>{copy}</div></div>',
            f'<div class="shot"><div class="bank"><i></i><b>4111 1111 1111 1111</b><small>{self.demo["holder"]}<span>08/29</span></small></div><u></u></div><div class="ui num"><label>{ui("카드 번호")}<span><em>4111 1111 1111 1111</em></span></label></div>',
            f'<div class="ui code"><label>{ui("OTP 코드")}<canvas data-code="762 203" style="width:188px;height:34px"></canvas></label><canvas data-ring style="width:30px;height:30px"></canvas>{copy}</div>',
            f'<div class="ui make" data-act="make"><span class="ok">{ui("매우 강함")}</span><code>{self.secret(SAMPLE)}</code>{self.bars(5)}<div class="slide"><i></i></div></div>',
        ]
        items = "".join(f'<li><div class="tile t{n}" aria-hidden="true">{art[n]}</div><h3>{self.lines(name)}{" <mark>Pro</mark>" if n in PRO_CARDS else ""}</h3><p>{self.esc(text)}</p></li>' for n, (name, text) in enumerate(self.say["cards"]))
        return f'<section class="wrap">{self.head(self.say["cards_title"])}<ul class="cards">{items}</ul></section>'

    def dark(self):
        rows = lambda x, y: "".join(f'<g transform="translate({x} {y + n * 34})"><rect width="110" height="26" rx="8" fill="#fff"/><rect x="8" y="8" width="10" height="10" rx="3" fill="#DED8EF"/>{"".join(f"<circle cx={chr(34)}{28 + k * 8}{chr(34)} cy={chr(34)}13{chr(34)} r={chr(34)}2.3{chr(34)} fill={chr(34)}#171719{chr(34)}/>" for k in range(7))}</g>' for n in range(2))
        lock = ["..###..", ".#...#.", ".#...#.", "#######", "#######", "###.###", "###.###", "#######", "#######"]
        glyph = lambda x, y, step, r, color: f'<g fill="{color}">' + "".join(f'<circle cx="{x + a * step:g}" cy="{y + b * step:g}" r="{r}"/>' for b, row in enumerate(lock) for a, cell in enumerate(row) if cell == "#") + "</g>"
        phone = lambda x, body: f'<g transform="translate({x} 62)"><rect width="140" height="290" rx="30" fill="#171719"/><rect x="7" y="7" width="126" height="276" rx="24" fill="#F5F5F7"/><rect x="49" y="15" width="42" height="12" rx="6" fill="#171719"/>{body}</g>'
        here = f"""<svg viewBox="0 0 528 340" aria-hidden="true">{phone(194, rows(15, 44) + f'<g class="in">{"".join(f"<circle cx={chr(34)}{34 + n * 12}{chr(34)} cy={chr(34)}124{chr(34)} r={chr(34)}2.6{chr(34)} style={chr(34)}animation-delay:{n * .22:.2f}s{chr(34)}/>" for n in range(7))}</g>' + glyph(43, 168, 9, 3.4, "#171719"))}</svg>"""
        rack = "".join(f'<g transform="translate(330 {92 + n * 58})"><rect width="146" height="46" rx="13" fill="#fff"/><circle cx="22" cy="23" r="4" fill="#B9A8E0"/><circle cx="36" cy="23" r="4" fill="#DCD5EE"/><rect x="58" y="19" width="70" height="8" rx="4" fill="#E8E8EB"/></g>' for n in range(3))
        there = f"""<svg viewBox="0 0 528 340" aria-hidden="true">{phone(56, rows(15, 44) + rows(15, 112))}<path d="M206 173H322" stroke="#171719" stroke-opacity=".18" stroke-width="2.5" stroke-dasharray="1 9" stroke-linecap="round"/><g class="out">{"".join(f'<circle cx="206" cy="173" r="4.5" style="animation-delay:{n * .55:.2f}s"/>' for n in range(4))}</g>{rack}</svg>"""
        sides = "".join(f'<figure class="side s{n}"><div class="frame"><b>{name}</b>{picture}</div><figcaption>{self.esc(text)}</figcaption></figure>' for n, (name, picture, text) in enumerate(zip(("Keybox", self.esc(self.say["other"])), (here, there), self.say["sides"])))
        facts = "".join(f"<li><h3>{self.lines(name)}</h3><p>{self.esc(text)}</p></li>" for name, text in self.say["facts"])
        return f'<canvas class="edge" data-edge aria-hidden="true"></canvas><section class="dark"><div class="wrap">{self.head(self.say["dark_title"], center=True)}<div class="sides">{sides}</div><ul class="facts">{facts}</ul></div></section><canvas class="edge flip" data-edge aria-hidden="true"></canvas>'

    def risks(self):
        ui, demo, bend = self.ui, self.demo, ICONS["bend"]
        art = [
            f'<div class="chip">{self.logo(demo["site"][1])}<em class="dots">••••••••</em></div>{bend}<div class="keys">{"".join(f"<kbd>{c}</kbd>" for c in hashlib.sha1(demo["weak"].encode()).hexdigest()[:5].upper())}</div><div class="ui"><div class="top"><strong>{ui("유출된 비밀번호")}</strong><canvas data-code="1" style="width:16px;height:26px"></canvas></div><small>{ui("다른 곳의 유출 사고로 이미 공개된 비밀번호입니다. 공격자가 가장 먼저 시도하는 목록에 들어 있으니 가장 먼저 바꾸세요.")}</small>{self.breached()}</div>',
            f'<div class="chip"><code>{demo["weak"]}</code></div>{bend}<div class="ui swap"><small class="red">{ui(demo["why"])}</small><code class="old">{demo["weak"]}</code>{self.bars(1)}<small class="ok">{ui("매우 강함")}</small><code>{self.secret(SAMPLE)}</code>{self.bars(5)}</div>',
            f'<div class="chip"><em class="dots">••••••••••</em></div>{bend}<div class="ui"><div class="top"><strong>{ui("재사용한 비밀번호")}</strong><canvas data-code="2" style="width:20px;height:26px"></canvas></div>{self.shops()}</div>',
        ]
        items = "".join(f'<li class="r{n}"><div aria-hidden="true">{art[n]}</div><h3>{self.lines(text)}</h3></li>' for n, text in enumerate(self.say["risks"]))
        return f'<section class="wrap">{self.head(self.say["risk_title"], self.say["risk_lead"])}<ul class="risks">{items}</ul></section>'

    def own(self):
        items = "".join(f'<li><span class="badge b{n}" aria-hidden="true">{ICONS[PLAN[n]]}</span><div><h3>{self.lines(name)}{" <mark>Pro</mark>" if n in PRO_OWN else ""}</h3><p>{self.esc(text)}</p></div></li>' for n, (name, text) in enumerate(self.say["own"]))
        return f'<section class="wrap">{self.head(self.say["own_title"], self.say["own_lead"])}<ul class="own">{items}</ul></section>'

    def faq(self, title, questions, link):
        items = "".join(f'<details><summary><h3>{self.esc(ask)}</h3>{ICONS["chevron"]}</summary><p>{answer}</p></details>' for ask, answer in questions)
        return f'<section class="wrap faq"><div><h2>{self.esc(title)}</h2>{items}<a class="more" href="{link}">{self.esc(self.say["all"])}{ICONS["arrow"]}</a></div><canvas class="field" data-field aria-hidden="true"></canvas></section>'

    def hero(self, title, button):
        icon = f'<img class="icon" src="{self.up}assets/icon-large.png" width="100" height="100" alt="">'
        return f"""<section class="hero">{icon}<canvas class="word" data-word="KEYBOX" role="img" aria-label="Keybox"></canvas>
<h1><small>{self.esc(self.say["kicker"])}</small>{self.lines(title)}</h1>{button}<p>{self.esc(self.say["note"])}</p></section>"""

    def last(self, button):
        return f'<section class="hero last"><img class="icon" src="{self.up}assets/icon-large.png" width="100" height="100" alt="" loading="lazy"><h2>{self.lines(self.say["last"])}</h2>{button}<p>{self.esc(self.say["note"])}</p></section>'
