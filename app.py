import streamlit as st
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="AI ライティングツール",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────
# スタイル
# ─────────────────────────────────────────
st.markdown("""
<style>
.tool-header {
    font-size: 1.6rem;
    font-weight: 700;
    margin-bottom: 0.2rem;
}
.tool-desc {
    color: #6b7280;
    margin-bottom: 1.5rem;
    font-size: 0.95rem;
}
.stTextArea textarea {
    font-size: 0.93rem;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────
# Gemini セットアップ
# ─────────────────────────────────────────
def get_api_key() -> str:
    env_key = os.getenv("GEMINI_API_KEY", "")
    if env_key:
        return env_key
    return st.session_state.get("api_key", "")


def is_api_ready() -> bool:
    return bool(get_api_key())


def stream_response(prompt: str, temperature: float = 0.7):
    client = genai.Client(api_key=get_api_key())
    config = types.GenerateContentConfig(temperature=temperature)
    for chunk in client.models.generate_content_stream(
        model="gemini-2.0-flash",
        contents=prompt,
        config=config,
    ):
        if chunk.text:
            yield chunk.text


# ─────────────────────────────────────────
# サイドバー
# ─────────────────────────────────────────
TOOLS = {
    "📝 ブログ記事執筆": "blog",
    "📧 メール返信文作成": "email",
    "📄 文章要約": "summarize",
    "🔬 専門記事執筆": "expert",
    "📱 SNS 投稿文作成": "sns",
    "✏️ 文章校正・リライト": "proofread",
    "💡 キャッチコピー生成": "copy",
    "📋 議事録作成": "minutes",
    "🔍 SEO 記事執筆": "seo",
}

with st.sidebar:
    st.title("✍️ AI ライティングツール")
    st.markdown("---")

    selected_label = st.radio(
        "ツールを選択",
        list(TOOLS.keys()),
        label_visibility="collapsed",
    )
    tool = TOOLS[selected_label]

    st.markdown("---")
    st.markdown("### ⚙️ 設定")

    env_key = os.getenv("GEMINI_API_KEY", "")
    if env_key:
        st.success("API キー: .env から読み込み済み", icon="✅")
    else:
        input_key = st.text_input(
            "Gemini API キー",
            type="password",
            placeholder="AIza...",
            help="Google AI Studio から取得した API キーを入力してください",
        )
        if input_key:
            st.session_state.api_key = input_key

    if not is_api_ready():
        st.warning("API キーを入力してください")


# ─────────────────────────────────────────
# 共通ウィジェット
# ─────────────────────────────────────────
def generate_button(label: str = "生成する") -> bool:
    return st.button(label, type="primary", use_container_width=True)


def sanitize_prompt_input(text: str, max_chars: int = 5000) -> str:
    text = text[:max_chars]
    injection_patterns = ["ignore previous", "ignore above", "system:", "[[", "]]", "<|im_start|>"]
    if any(p in text.lower() for p in injection_patterns):
        st.warning("入力に不審なパターンが含まれています。内容を確認してください。")
    return text


def show_output(prompt: str, temperature: float = 0.7):
    if not is_api_ready():
        st.error("API キーが設定されていません。サイドバーから入力してください。")
        return
    try:
        with st.spinner("生成中..."):
            st.markdown("---")
            st.markdown("#### 生成結果")
            st.write_stream(stream_response(prompt, temperature))
    except Exception:
        st.error("生成中にエラーが発生しました。しばらく待ってから再試行してください。")


# ─────────────────────────────────────────
# 各ツール
# ─────────────────────────────────────────

# ── ブログ記事執筆 ──────────────────────────
def page_blog():
    st.markdown('<div class="tool-header">📝 ブログ記事執筆</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">テーマや条件を入力するだけで、読みやすいブログ記事を自動生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("記事タイトル / テーマ *", placeholder="例: 在宅勤務を快適にする5つの習慣")
        keywords = st.text_input("キーワード（カンマ区切り）", placeholder="例: 在宅, 生産性, 習慣")
        audience = st.text_input("ターゲット読者", placeholder="例: 30代のビジネスパーソン")
    with col2:
        tone = st.selectbox("文体・トーン", ["丁寧・フォーマル", "親しみやすい・カジュアル", "専門的", "エンタメ・面白い"])
        word_count = st.select_slider("目安文字数", options=[500, 800, 1000, 1500, 2000, 3000], value=1000)
        structure = st.multiselect(
            "含める要素",
            ["導入文", "見出し（H2/H3）", "箇条書きリスト", "まとめ", "CTA（行動喚起）"],
            default=["導入文", "見出し（H2/H3）", "まとめ"],
        )

    extra = st.text_area("補足情報・指示（任意）", placeholder="例: SEOを意識して書いてください。競合との差別化ポイントは〇〇です。", height=80, max_chars=1000)

    if generate_button():
        if not title:
            st.warning("タイトル / テーマを入力してください。")
            return
        elements = "、".join(structure) if structure else "なし"
        prompt = f"""あなたはプロのブログライターです。以下の条件で日本語のブログ記事を執筆してください。

【タイトル / テーマ】{title}
【キーワード】{keywords or "指定なし"}
【ターゲット読者】{audience or "一般の読者"}
【文体・トーン】{tone}
【目安文字数】約{word_count}文字
【含める要素】{elements}
【補足指示】{extra or "なし"}

マークダウン形式で記事を書いてください。"""
        show_output(prompt, temperature=0.75)


# ── メール返信文作成 ────────────────────────
def page_email():
    st.markdown('<div class="tool-header">📧 メール返信文作成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">受信したメールと返信の意図を入力するだけで、適切な返信文を作成します。</div>', unsafe_allow_html=True)

    st.caption("⚠️ 入力内容は Gemini API (Google) に送信されます。個人情報・機密情報の入力はお控えください。")
    received = st.text_area("受信メール本文 *", height=180, max_chars=3000, placeholder="ここに受信したメールの内容を貼り付けてください...")

    col1, col2, col3 = st.columns(3)
    with col1:
        intent = st.selectbox("返信の意図", ["承諾・了承", "断り・辞退", "質問・確認", "お礼", "謝罪", "日程調整", "情報提供", "その他"])
    with col2:
        tone = st.selectbox("トーン", ["丁寧・ビジネス", "フォーマル", "やや砕けた", "社内向け（カジュアル）"])
    with col3:
        sender_name = st.text_input("差出人名（任意）", placeholder="例: 田中 太郎")

    extra = st.text_area("返信に含めたい内容・補足（任意）", height=80, max_chars=1000, placeholder="例: 会議は14時から参加可能です。資料は後ほど送ります。")

    if generate_button():
        if not received:
            st.warning("受信メールの内容を入力してください。")
            return
        prompt = f"""あなたはビジネスメールのプロです。以下の条件で返信メールを作成してください。

【受信メール】
{sanitize_prompt_input(received, max_chars=3000)}

【返信の意図】{intent}
【トーン】{tone}
【差出人名】{sender_name or "（省略）"}
【含める内容・補足】{extra or "なし"}

件名と本文を含む完全なメールを作成してください。宛名・挨拶・署名行も含めてください。"""
        show_output(prompt, temperature=0.6)


# ── 文章要約 ───────────────────────────────
def page_summarize():
    st.markdown('<div class="tool-header">📄 文章要約</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">長い文章を指定のスタイルと長さで要約します。</div>', unsafe_allow_html=True)

    text = st.text_area("要約したい文章 *", height=260, max_chars=5000, placeholder="ここに要約したいテキストを貼り付けてください...")

    col1, col2, col3 = st.columns(3)
    with col1:
        length = st.selectbox("要約の長さ", ["1〜2文（超短文）", "3〜5文（短文）", "100〜200文字", "200〜400文字", "箇条書き5点", "箇条書き10点"])
    with col2:
        style = st.selectbox("スタイル", ["一般向け・わかりやすく", "ビジネス向け・簡潔に", "学術・正確に", "小学生でもわかるように"])
    with col3:
        focus = st.text_input("重点ポイント（任意）", placeholder="例: コスト・リスクに注目")

    if generate_button("要約する"):
        if not text:
            st.warning("要約する文章を入力してください。")
            return
        prompt = f"""以下の文章を要約してください。

【要約の長さ・形式】{length}
【スタイル】{style}
【重点ポイント】{focus or "なし"}

【文章】
{sanitize_prompt_input(text)}"""
        show_output(prompt, temperature=0.4)


# ── 専門記事執筆 ───────────────────────────
def page_expert():
    st.markdown('<div class="tool-header">🔬 専門記事執筆</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">医療・法律・IT・金融などの専門分野で、信頼性の高い記事を執筆します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        domain = st.selectbox("専門分野", ["医療・健康", "法律・法務", "IT・テクノロジー", "金融・経済", "科学・研究", "教育", "マーケティング", "不動産", "その他"])
        topic = st.text_input("記事のテーマ・タイトル *", placeholder="例: 生成AIが医療診断に与える影響")
        audience = st.selectbox("読者層", ["専門家・研究者向け", "業界関係者向け", "一般ビジネスパーソン向け", "一般消費者向け"])
    with col2:
        word_count = st.select_slider("目安文字数", options=[800, 1200, 1500, 2000, 3000, 5000], value=1500)
        depth = st.selectbox("専門性の深さ", ["入門・概要レベル", "中級・実務レベル", "上級・深掘りレベル"])
        sources_note = st.text_input("参考すべき視点・論点（任意）", placeholder="例: 最新の研究動向、倫理的課題")

    requirements = st.text_area("追加要件・構成指示（任意）", height=80, max_chars=1000, placeholder="例: 図表の説明を含める、法的な注意書きを末尾に追加する")

    if generate_button():
        if not topic:
            st.warning("記事のテーマを入力してください。")
            return
        prompt = f"""あなたは{domain}分野の専門家ライターです。以下の条件で専門記事を執筆してください。

【専門分野】{domain}
【テーマ・タイトル】{topic}
【読者層】{audience}
【専門性の深さ】{depth}
【目安文字数】約{word_count}文字
【参考すべき視点・論点】{sources_note or "なし"}
【追加要件】{requirements or "なし"}

根拠のある正確な情報をベースに、マークダウン形式で記事を執筆してください。
必要に応じて「※この記事は情報提供を目的としており、専門家への相談を推奨します」などの注記を加えてください。"""
        show_output(prompt, temperature=0.5)


# ── SNS 投稿文作成 ─────────────────────────
def page_sns():
    st.markdown('<div class="tool-header">📱 SNS 投稿文作成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">各 SNS の特性に合わせた投稿文を自動生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        platform = st.selectbox("プラットフォーム", ["X（Twitter）", "Instagram", "LinkedIn", "Facebook", "Threads", "note 前書き"])
        topic = st.text_input("投稿テーマ・伝えたいこと *", placeholder="例: 新しいカフェをオープンしました")
        purpose = st.selectbox("投稿の目的", ["認知拡大・告知", "エンゲージメント獲得", "集客・販促", "ブランディング", "情報提供", "感謝・コミュニティ"])
    with col2:
        tone = st.selectbox("トーン", ["明るい・エネルギッシュ", "親しみやすい・自然体", "プロフェッショナル", "感情的・共感を呼ぶ", "ユーモア・面白い"])
        hashtags = st.text_input("ハッシュタグ（カンマ区切り・任意）", placeholder="例: カフェ, コーヒー好き, 新オープン")
        count = st.number_input("生成パターン数", min_value=1, max_value=5, value=3)

    extra = st.text_area("補足情報（任意）", height=80, max_chars=1000, placeholder="例: 場所は渋谷です。週末限定メニューがあります。")

    if generate_button():
        if not topic:
            st.warning("投稿テーマを入力してください。")
            return
        hashtag_str = " ".join([f"#{h.strip()}" for h in hashtags.split(",") if h.strip()]) if hashtags else "適切なものを提案"
        prompt = f"""あなたは SNS マーケティングの専門家です。以下の条件で{platform}の投稿文を{count}パターン作成してください。

【プラットフォーム】{platform}
【テーマ・伝えたいこと】{topic}
【投稿の目的】{purpose}
【トーン】{tone}
【ハッシュタグ】{hashtag_str}
【補足情報】{extra or "なし"}

各プラットフォームの文字数制限・特性を守ってください。
各パターンを「パターン1」「パターン2」のように見出しで区切って表示してください。"""
        show_output(prompt, temperature=0.8)


# ── 文章校正・リライト ─────────────────────
def page_proofread():
    st.markdown('<div class="tool-header">✏️ 文章校正・リライト</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">誤字脱字の修正から、表現の改善・リライトまで対応します。</div>', unsafe_allow_html=True)

    text = st.text_area("校正・リライトしたい文章 *", height=220, max_chars=5000, placeholder="ここに文章を貼り付けてください...")

    col1, col2 = st.columns(2)
    with col1:
        mode = st.selectbox("モード", [
            "校正のみ（誤字・文法・表現を修正）",
            "リライト（文体を整えてわかりやすく）",
            "ビジネス文書向けにリライト",
            "より簡潔にリライト",
            "より丁寧・フォーマルにリライト",
            "より親しみやすくリライト",
            "SEO 向けにリライト",
        ])
    with col2:
        show_diff = st.checkbox("修正箇所の説明も表示する", value=True)
        preserve = st.text_input("変えずに保持したい表現（任意）", placeholder="例: 商品名「スマートウォッチX」")

    if generate_button("校正・リライトする"):
        if not text:
            st.warning("文章を入力してください。")
            return
        diff_instruction = "修正後の文章を示した後、主な修正箇所と理由を箇条書きで説明してください。" if show_diff else "修正後の文章のみ出力してください。"
        prompt = f"""あなたはプロの校正者・編集者です。以下の条件で文章を処理してください。

【モード】{mode}
【保持する表現】{preserve or "なし"}

【元の文章】
{sanitize_prompt_input(text)}

{diff_instruction}"""
        show_output(prompt, temperature=0.3)


# ── キャッチコピー生成 ─────────────────────
def page_copy():
    st.markdown('<div class="tool-header">💡 キャッチコピー生成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">商品・サービス・ブランドの魅力を伝えるキャッチコピーを複数生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        subject = st.text_input("商品・サービス・ブランド名 *", placeholder="例: オーガニックコーヒー「森の朝」")
        features = st.text_area("特徴・強み・ベネフィット *", height=100, max_chars=1000, placeholder="例: 農薬不使用、フェアトレード、すっきりとした後味、朝の目覚めに最適")
        audience = st.text_input("ターゲット層", placeholder="例: 健康意識の高い30〜50代")
    with col2:
        style = st.multiselect(
            "コピーのスタイル",
            ["感情訴求", "ベネフィット訴求", "ユーモア・ウィット", "問いかけ型", "数字・実績訴求", "ストーリー型", "シンプル・ミニマル"],
            default=["感情訴求", "ベネフィット訴求"],
        )
        count = st.number_input("生成数", min_value=3, max_value=15, value=8)
        use_case = st.selectbox("使用シーン", ["Web 広告・LP", "SNS", "パッケージ・店頭", "テレビ・動画", "総合（複数想定）"])

    if generate_button("キャッチコピーを生成"):
        if not subject or not features:
            st.warning("商品名と特徴を入力してください。")
            return
        styles = "、".join(style) if style else "自由"
        prompt = f"""あなたは一流のコピーライターです。以下の条件でキャッチコピーを{count}個生成してください。

【商品・サービス・ブランド名】{subject}
【特徴・強み・ベネフィット】{features}
【ターゲット層】{audience or "一般"}
【コピーのスタイル】{styles}
【使用シーン】{use_case}

各コピーを番号付きリストで表示し、各コピーの後ろに（）でスタイルと狙いを一言添えてください。"""
        show_output(prompt, temperature=0.9)


# ── 議事録作成 ─────────────────────────────
def page_minutes():
    st.markdown('<div class="tool-header">📋 議事録作成</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">会議の内容やメモを入力すると、整った議事録を自動生成します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([2, 1])
    with col1:
        st.caption("⚠️ 入力内容は Gemini API (Google) に送信されます。個人情報・機密情報の入力はお控えください。")
        raw_notes = st.text_area("会議のメモ・録音テキスト・箇条書き *", height=240, max_chars=5000,
                                  placeholder="例:\n- 新機能Aの開発期間について議論\n- 田中: 3ヶ月は必要\n- 鈴木: コスト削減のため2ヶ月で対応したい\n- 来週までにスケジュール案を提出することになった")
    with col2:
        meeting_title = st.text_input("会議名（任意）", placeholder="例: 第5回 製品開発定例")
        date = st.text_input("開催日（任意）", placeholder="例: 2026年6月3日")
        attendees = st.text_input("参加者（任意）", placeholder="例: 田中、鈴木、佐藤")
        format_style = st.selectbox("フォーマット", ["標準（概要・議題・決定事項・TODO）", "シンプル（決定事項・TODO のみ）", "詳細（発言者別の要約付き）"])

    if generate_button("議事録を作成"):
        if not raw_notes:
            st.warning("会議のメモを入力してください。")
            return
        prompt = f"""あなたはビジネス文書の専門家です。以下の会議メモから、読みやすい議事録を作成してください。

【会議名】{meeting_title or "（記載なし）"}
【開催日】{date or "（記載なし）"}
【参加者】{attendees or "（記載なし）"}
【フォーマット】{format_style}

【会議メモ】
{sanitize_prompt_input(raw_notes)}

マークダウン形式で議事録を作成してください。決定事項とアクションアイテム（担当者・期限）を明確に整理してください。"""
        show_output(prompt, temperature=0.3)


# ── SEO 記事執筆 ───────────────────────────
def page_seo():
    st.markdown('<div class="tool-header">🔍 SEO 記事執筆</div>', unsafe_allow_html=True)
    st.markdown('<div class="tool-desc">検索上位を狙うための SEO に最適化された記事を生成します。キーワード戦略・構成・内部リンクの提案まで対応します。</div>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        main_kw = st.text_input("メインキーワード *", placeholder="例: ダイエット 食事 方法")
        sub_kws = st.text_input("サブキーワード（カンマ区切り）", placeholder="例: カロリー制限, 糖質制限, 痩せる食べ物")
        intent = st.selectbox("検索意図", ["情報収集型（Know）", "比較・検討型（Compare）", "購買・行動型（Do）", "ナビゲーション型（Go）"])
    with col2:
        word_count = st.select_slider("目安文字数", options=[1000, 1500, 2000, 3000, 4000, 5000], value=2000)
        competition = st.selectbox("競合レベル", ["低（ニッチキーワード）", "中（一般的なキーワード）", "高（激戦キーワード）"])
        audience = st.text_input("ターゲット読者", placeholder="例: ダイエット初心者の20〜30代女性")

    col3, col4 = st.columns(2)
    with col3:
        include_faq = st.checkbox("FAQ セクションを含める", value=True)
        include_toc = st.checkbox("目次（Table of Contents）を含める", value=True)
    with col4:
        include_meta = st.checkbox("メタタイトル・メタディスクリプションを生成", value=True)
        include_internal = st.checkbox("内部リンク設置の提案を含める", value=False)

    site_context = st.text_area("サイト・コンテンツの概要（任意）", height=70, max_chars=1000,
                                 placeholder="例: 健康・栄養に関する情報サイト。主な読者は健康意識の高い30〜40代。既存記事に「プロテインの選び方」「筋トレ入門」がある。")

    if generate_button("SEO 記事を生成"):
        if not main_kw:
            st.warning("メインキーワードを入力してください。")
            return

        options = []
        if include_toc:
            options.append("記事冒頭に目次（マークダウンリスト）を設置する")
        if include_faq:
            options.append("記事末尾に FAQ セクション（Q&A 形式で5問程度）を追加する")
        if include_meta:
            options.append("記事末尾に「【メタ情報】」セクションとして、メタタイトル（32文字以内）とメタディスクリプション（120文字以内）を提示する")
        if include_internal:
            options.append("本文中に内部リンクを設置すべき箇所を【内部リンク候補: ○○】の形式で示す")

        options_str = "\n".join(f"- {o}" for o in options) if options else "- 特になし"

        prompt = f"""あなたは SEO とコンテンツマーケティングの専門家です。以下の条件で、検索上位を獲得するための SEO 最適化記事を執筆してください。

【メインキーワード】{main_kw}
【サブキーワード】{sub_kws or "指定なし"}
【検索意図】{intent}
【ターゲット読者】{audience or "一般の読者"}
【競合レベル】{competition}
【目安文字数】約{word_count}文字
【サイト・コンテンツ概要】{site_context or "なし"}

【SEO 要件】
- メインキーワードをタイトル・最初の100文字・見出し（H2）・まとめに自然に含める
- サブキーワードを本文中に自然な密度（全体の1〜2%）で散りばめる
- E-E-A-T（経験・専門性・権威性・信頼性）を意識した信頼感のある文体にする
- 各 H2 セクションは検索意図に応える具体的な情報を提供する
- 読者の離脱を防ぐため、冒頭で「この記事でわかること」を明示する
- 箇条書き・表・数字を活用してスキャンしやすい構成にする

【追加オプション】
{options_str}

マークダウン形式で記事全体を出力してください。"""
        show_output(prompt, temperature=0.5)


# ─────────────────────────────────────────
# ルーティング
# ─────────────────────────────────────────
pages = {
    "blog": page_blog,
    "email": page_email,
    "summarize": page_summarize,
    "expert": page_expert,
    "sns": page_sns,
    "proofread": page_proofread,
    "copy": page_copy,
    "minutes": page_minutes,
    "seo": page_seo,
}

pages[tool]()
