# =============================================================================
#  Step 04 실습 — 개인정보 마스킹기 · AI 생성 표시 · 리스크 체크리스트   [학생용]
#  산업 문제 AI Capstone PBL · 1주차 이해하기 · Step 04
# =============================================================================
#
#  오늘의 상황 (가상 시나리오)
#   어제(Step 03) 분류한 '별빛마켓' 고객 문의를 다시 열어 보니, 고객이 직접 적은
#   전화번호·주민등록번호·카드번호·이메일·이름이 곳곳에 섞여 있습니다.
#   팀장님은 "AI 상담 답변 초안 도우미"를 출시하기 전에 세 가지를 요청했습니다.
#     ① LLM에 보내기 '전'에 개인정보를 가릴 것 (마스킹)
#     ② AI가 쓴 답변에는 'AI 생성' 표시를 붙일 것 (AI 기본법 투명성 의무 연습)
#     ③ 출시 전에 리스크 체크리스트로 점검할 것
#
#  🟢 기본  0~5단계 : 준비 → 연결 → 정규식으로 찾기 → 마스킹 함수 → AI 답변 + 표시 → 체크리스트
#                    (40분 · 실습 점수의 80%)
#  🟡 도전  도전 1~2 : 변형된 형식 잡기(누출 검사) → 이름 가리기(규칙 vs LLM)   (10분 · 가점)
#  🔴 심화  심화 1~2 : 40건 일괄 마스킹 + 검출률 리포트 → 가명처리(고객A, 고객B…) (자율 · 가점)
#
#  ▶ 사용 방법
#   1. 이 파일과 step04_inquiries.csv 를 '같은 폴더'에 둡니다.
#   2. 코드 안의 ____ (밑줄 4개)가 빈칸입니다. 알맞은 코드로 바꾸고 파일을 저장하세요.
#   3. 터미널에서 실행합니다.          python step04_실습_개인정보마스킹.py
#      (VS Code에서는 '# %%' 로 나뉜 칸 단위로도 실행할 수 있습니다.)
#   4. 처음에는 기본 단계까지만 실행됩니다. 아래 RUN_UNTIL 값을 "도전" → "심화" 로
#      바꾸면 그 단계까지 이어서 실행됩니다.
#   5. 빈칸을 채우지 않고 실행하면 NameError 같은 오류가 납니다.
#      오류 메시지에 나온 '줄 번호(line)'로 가서 ____ 를 채우세요.
#   6. 실행 결과는 화면과 step04_실행결과.txt 에 함께 저장됩니다.
#      5단계의 리스크 체크리스트는 step04_리스크체크리스트.md 파일로 저장됩니다(제출용).
#
#  ⚠️ 약속 — step04_inquiries.csv 의 이름·번호·메일은 모두 '가짜'입니다.
#            실습에 실제 개인정보(내 번호, 친구 이름 등)를 절대 넣지 마세요.
# =============================================================================


# %% [설정] 어디까지 실행할까요? ------------------------------------------------
import os
from pathlib import Path

from dotenv import load_dotenv

# 스크립트 위치를 기준으로 실습 파일을 읽고 결과를 저장합니다.
STEP_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if "__file__" not in globals() and STEP_DIR.name != "Step04":
    STEP_DIR = STEP_DIR / "Step04"
RESULT_DIR = STEP_DIR / "results"
RESULT_DIR.mkdir(exist_ok=True)
load_dotenv(STEP_DIR.parent.parent / ".env", encoding="utf-8-sig")
load_dotenv(STEP_DIR.parent / ".env", encoding="utf-8-sig")

RUN_UNTIL = os.environ.get("STEP_RUN_UNTIL", "심화")
if RUN_UNTIL not in {"기본", "도전", "심화"}:
    raise SystemExit("STEP_RUN_UNTIL은 기본, 도전, 심화 중 하나여야 합니다.")


# %% [설정] 실행 결과를 파일에도 저장하기 — 이 칸은 수정하지 않아도 됩니다 ----------
import sys


class _SaveOutput:
    """print() 로 나오는 내용을 화면과 파일에 동시에 기록한다."""
    def __init__(self, path):
        self.screen = sys.stdout
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        self.screen.write(text)
        self.file.write(text)
        self.file.flush()

    def flush(self):
        self.screen.flush()


sys.stdout = _SaveOutput(RESULT_DIR / "step04_실행결과.txt")


# %% [0단계] 준비 — 라이브러리와 데이터 파일 확인 🟢 -----------------------------
# 이 파일 안이 아니라 '터미널'에서 한 번만 실행하세요. (Step 03에서 설치했다면 생략)
#
#     pip install openai pandas
#
#  · re     : 정규식(Regular Expression) 도구 — 파이썬에 기본으로 들어 있어 설치가 필요 없습니다.
#  · pandas : 표(데이터)를 다루는 도구 (Step 03에서 사용)


DATA_FILE = STEP_DIR / "data" / "step04_inquiries.csv"
if not os.path.exists(DATA_FILE):
    print(f"❌ {DATA_FILE} 파일이 없습니다. data 폴더에 두었는지 확인하세요.")
    print("   실습 폴더:", STEP_DIR)
    sys.exit(1)
print("✅ 데이터 파일 확인 완료:", DATA_FILE)


# %% [1단계] LLM 서버와 연결하기 🟢 (Step 01 복습) ---------------------------------
#   · BASE_URL : LLM 서버의 주소   · API_KEY : 나의 비밀 열쇠   · MODEL : 사용할 모델 이름
#  🔐 API 키는 코드에 적지 말고 실행할 때 입력하세요. (이것도 오늘 배우는 '보안' 습관!)

from getpass import getpass
from openai import OpenAI

BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")   # ← 강사가 안내한 주소로 바꾸세요
MODEL    = os.environ.get("LLM_MODEL", "gpt-5.4-mini")            # ← 강사가 안내한 모델 이름으로 바꾸세요
if "강사가-안내한" in BASE_URL or "강사가-안내한" in MODEL:
    raise SystemExit("강사가 안내한 서버 주소와 모델을 LLM_BASE_URL, LLM_MODEL에 설정하세요.")
API_KEY  = (os.environ.get("LLM_API_KEY")
            or getpass("API 키를 붙여넣고 Enter: "))

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


def ask(prompt, system=None, temperature=0.7):
    """프롬프트를 보내고 LLM의 답변(문자열)을 돌려준다."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=temperature)
    return response.choices[0].message.content


print("✅ 연결 시험:", ask("'준비 완료'라고만 답하세요.", temperature=0))


# %% [2단계] 정규식으로 개인정보 '찾기' 🟢 --------------------------------------
#  정규식 = 글자의 '모양(패턴)'을 적는 약속입니다.
#   · \d      : 숫자 한 개          · \d{4}   : 숫자 4개
#   · \d{3,4} : 숫자 3~4개          · [1-4]   : 1, 2, 3, 4 중 한 글자
#   · [016789]: 0,1,6,7,8,9 중 한 글자      · +  : 앞 글자가 1개 이상
#  re.findall(패턴, 글) → 글 안에서 패턴과 같은 모양을 '모두' 찾아 리스트로 돌려줍니다.
#  👉 빈칸 4개를 채우세요.

import re
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 80)

print("\n===== 2단계: 정규식으로 찾기 =====")
sample = "주문자 김하늘, 연락처 010-2345-6789 / 예비 번호 010-9876-5432"

PHONE = r"01[016789]-\d{3,4}-\d{4}"           # 휴대전화: 010-1234-5678
print("① 전화번호:", re.findall(PHONE, sample))

RRN   = r"\d{6}-[1-4]\d{6}"                     # 주민등록번호: 앞 6자리-뒤 7자리
EMAIL = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"   # 이메일: 아이디@도메인
CARD  = r"\d{4}-\d{4}-\d{4}-\d{4}"            # 카드번호: 4자리 × 4묶음

test = "주민번호 900101-1234567, 메일 sky.kim@example.com, 카드 9123-4567-8901-2345"
for kind, pattern in [("주민등록번호", RRN), ("이메일", EMAIL), ("카드번호", CARD)]:
    print(f"② {kind}:", re.findall(pattern, test))

# 데이터 40건 중 전화번호가 들어 있는 문의는 몇 건일까요?
df = pd.read_csv(DATA_FILE)
has_phone = df["text"].str.contains(PHONE, na=False)      # 행마다 True / False
print(f"\n③ 전체 {len(df)}건 중 전화번호(010-…-…)가 있는 문의: {has_phone.sum()}건")
print(df.loc[has_phone, ["id", "text"]].head(3))

# ✍️ 정규식이 '이름'은 잘 못 찾는 이유는 무엇일까요? (전화번호와 무엇이 다른가요?)
memo_step2 = "이름은 길이와 형태가 일정하지 않고 일반 단어와 구별하기 어려워 문맥이 필요하다."


# %% [3단계] 마스킹 함수 만들기 — 찾아서 '가리기' 🟢 -----------------------------
#  re.sub(패턴, 바꿀모양, 글) → 패턴과 같은 부분을 '바꿀모양'으로 바꿉니다.
#  패턴 안의 ( ) 는 '그룹'입니다. 바꿀모양에서 \1, \2 로 그 부분을 다시 쓸 수 있어요.
#   예) (01[016789])-\d{3,4}-(\d{4})  →  \1-****-\2   :  010-2345-6789 → 010-****-6789
#  ⚠️ 순서가 중요합니다! 긴 패턴(카드 16자리)을 먼저 가려야
#     짧은 패턴(전화번호)이 카드번호 안의 '010-…'을 잘못 잡지 않습니다.
#  👉 빈칸 3개를 채우세요.

print("\n===== 3단계: 마스킹 함수 =====")
MASK_RULES = [
    # (종류,        찾을 패턴,                                바꿀 모양)
    ("주민등록번호", r"(\d{6})-([1-4])\d{6}",                  r"\1-\2******"),
    ("카드번호",     r"(\d{4})-\d{4}-\d{4}-(\d{4})",           r"\1-****-****-\2"),
    ("전화번호",     r"(01[016789])-\d{3,4}-(\d{4})",          r"\1-****-\2"),
    ("이메일",       r"([A-Za-z0-9._%+-]{2})[A-Za-z0-9._%+-]*@", r"\1***@"),
]


def mask_pii(text):
    """글 속의 주민번호·카드번호·전화번호·이메일을 가린 글을 돌려준다."""
    for kind, pattern, repl in MASK_RULES:
        text = re.sub(pattern, repl, text)
    return text


print("[시험]", mask_pii(test))
print()
for text in df["text"].head(5):
    print("원문  :", text)
    print("마스킹:", mask_pii(text))
    print("-" * 60)

# ✍️ 5건 중 '아직 가려지지 않은 개인정보'가 있나요? 무엇인가요?
memo_step3 = "이름과 하이픈이 없는 번호 등 기본 규칙에 맞지 않는 개인정보가 남을 수 있다."


# %% [4단계] 가린 글만 LLM에 보내고, 답변에 'AI 생성' 표시 붙이기 🟢 ---------------
#  AI 기본법의 투명성 의무(사업자 대상)를 서비스 화면에서 연습합니다.
#   ① 사전 고지 : 서비스를 시작할 때 "AI가 답변 초안을 작성합니다"라고 알리기
#   ② 결과물 표시: AI가 만든 답변 끝에 "AI 생성" 문구를 자동으로 붙이기
#  그리고 개인정보 원칙 — 원문은 저장하지 않고, 가린 글과 답변만 저장합니다(최소 보관).
#  👉 빈칸 3개를 채우세요.

print("\n===== 4단계: AI 답변 초안 + AI 생성 표시 =====")
NOTICE = "[안내] 이 상담의 답변 초안은 생성형 AI가 작성하며, 상담원이 확인한 뒤 보내 드립니다."
AI_LABEL = "\n※ 이 답변은 생성형 AI가 작성한 초안입니다. (AI 생성)"

SYSTEM_PROMPT = """당신은 온라인 쇼핑몰 '별빛마켓' 고객센터의 상담 도우미입니다.
고객 문의에 대한 답변 초안을 정중한 존댓말로 3문장 이내로 쓰세요.
가려진 정보(****)를 추측하거나 되살리지 말고, 개인정보를 답변에 쓰지 마세요.
모르는 내용은 지어내지 말고 '확인 후 안내드리겠다'고 쓰세요."""


def draft_reply(text):
    """① 먼저 가리고 ② LLM에 보내고 ③ AI 생성 표시를 붙인다."""
    safe_text = mask_pii(text)
    answer = ask(safe_text, system=SYSTEM_PROMPT, temperature=0.3)
    return safe_text, answer + AI_LABEL


print(NOTICE)                     # ① 사전 고지 — 서비스 시작 화면에 한 번
records = []
for _, row in df.head(3).iterrows():
    safe_text, reply = draft_reply(row["text"])
    print(f"\n[문의 {row['id']}] LLM에 보낸 글: {safe_text}")
    print(f"[답변 초안]\n{reply}")
    records.append({"id": row["id"], "보낸글(마스킹)": safe_text, "답변초안": reply})

pd.DataFrame(records).to_csv(RESULT_DIR / "step04_답변초안.csv", index=False, encoding="utf-8-sig")
print("\n→ step04_답변초안.csv 저장 (답변 CSV에는 원문 열을 저장하지 않았습니다. 실습 로그에는 가상 원문이 포함됩니다)")

# ✍️ 답변 초안을 상담원이 그대로 보내도 될까요? 무엇을 확인해야 할까요?
memo_step4 = "상담원이 사실관계, 정책, 개인정보 노출 및 부적절한 표현을 확인한 뒤 발송해야 한다."


# %% [5단계] AI 서비스 리스크 체크리스트 작성 🟢 ---------------------------------
#  오늘 배운 법·제도·윤리 기준으로 '우리 서비스'를 점검합니다.
#  각 질문의 답에 "예" / "아니오" / "모름" 중 하나를 쓰고, 근거·메모를 적으세요.
#  SERVICE 를 우리 팀 관심 서비스로 바꿔서 작성해도 좋습니다.
#  👉 답 15개 + 메모를 채우고, 코드 빈칸 1개를 채우세요.

print("\n===== 5단계: 리스크 체크리스트 =====")
SERVICE = "별빛마켓 AI 상담 답변 초안 도우미"

CHECKLIST = [
    # (영역,          점검 질문,                                                   답,        근거·메모)
    ("AI 기본법",    "생성형 AI를 쓴다는 사실을 이용자에게 미리 알리는가? (사전 고지)",   "예", "NOTICE로 사전 고지한다."),
    ("AI 기본법",    "AI가 만든 결과물에 'AI 생성' 표시를 하는가?",                   "예", "AI_LABEL을 답변에 붙인다."),
    ("AI 기본법",    "고영향 AI에 해당하는지 검토했는가? (영역·영향·사람 개입)",         "모름", "상담 초안 기능이지만 실제 서비스의 영향과 적용 범위를 검토해야 한다."),
    ("개인정보",     "꼭 필요한 개인정보만 받는가? (최소 수집)",                       "아니오", "자유 입력에서 불필요한 정보 수집을 제한하지 못한다."),
    ("개인정보",     "LLM에 보내기 전에 개인정보를 가리는가? (마스킹)",                 "아니오", "기본 마스킹은 구현했지만 이름과 변형 번호 누락 가능성이 있다."),
    ("개인정보",     "원문·로그를 얼마나 보관하고 언제 지우는지 정했는가?",              "아니오", "실습 로그에 원문이 남고 보관 및 삭제 정책이 없다."),
    ("산업별 제도",  "우리 산업의 가이드라인·규정을 확인했는가?",                      "모름", "전자상거래 및 개인정보 관련 규정 검토가 필요하다."),
    ("산업별 제도",  "외부(클라우드) AI로 보내도 되는 데이터인가? (망분리·기술유출)",    "모름", "가상 데이터만 실습하며 실제 데이터의 외부 전송 권한은 미확인이다."),
    ("산업별 제도",  "법무·보안 담당자의 검토를 받기로 했는가?",                       "아니오", "법무 및 보안 검토 절차가 마련되지 않았다."),
    ("AI 윤리",      "특정 집단에 불리한 결과(편향)가 나오는지 점검하는가?",             "아니오", "집단별 편향 평가를 수행하지 않았다."),
    ("AI 윤리",      "결과의 이유·근거를 이용자에게 설명할 수 있는가?",                 "아니오", "답변 근거를 별도로 제공하지 않는다."),
    ("AI 윤리",      "학습·참고 자료와 결과물에 저작권 문제가 없는가?",                 "모름", "모델 및 참고 자료의 권리 검토가 필요하다."),
    ("운영·보안",    "사람이 최종 확인한 뒤 결과가 나가는가? (Human-in-the-loop)",      "아니오", "상담원 확인을 고지하지만 실제 승인 기능은 없다."),
    ("운영·보안",    "API 키·비밀번호를 코드에 적지 않았는가?",                        "예", "환경변수 또는 getpass로 키를 입력한다."),
    ("운영·보안",    "문제가 생기면 신고·수정하는 절차가 있는가?",                      "아니오", "신고 및 수정 절차를 구현하지 않았다."),
]

lines = [f"# AI 서비스 리스크 체크리스트 — {SERVICE}", "",
         "| 영역 | 점검 질문 | 답 | 근거·메모 |", "|---|---|---|---|"]
todo = []
for area, question, answer, note in CHECKLIST:
    lines.append(f"| {area} | {question} | {answer or '미작성'} | {note} |")
    if answer != "예":                       # "예"가 아니면 → 조치가 필요한 항목
        todo.append(f"- [{area}] {question}  →  지금 답: {answer or '미작성'}")

lines += ["", f"## 조치 필요 항목 ({len(todo)}개)", ""] + todo
with open(RESULT_DIR / "step04_리스크체크리스트.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"점검 {len(CHECKLIST)}개 중 '예' {len(CHECKLIST) - len(todo)}개, 조치 필요 {len(todo)}개")
for t in todo:
    print(t)
print("→ step04_리스크체크리스트.md 저장 (제출용)")

print("\n🎉 기본 단계 완료! 시간이 남으면 맨 위 RUN_UNTIL 을 \"도전\" 으로 바꾸고 다시 실행하세요.")
if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] 변형된 형식 잡기 — 누출 검사기 만들기 🟡 ---------------------------
#  고객은 번호를 '010 2345 6789', '01023456789', '010.2345.6789' 처럼 제멋대로 씁니다.
#  3단계 규칙은 하이픈(-)만 알기 때문에 이런 번호를 놓칩니다 → '누출'
#   · 누출 검사기: 숫자가 (구분 기호를 끼고) 10개 이상 이어지면 "의심"으로 표시
#   · [-. ]?  : 하이픈 · 점 · 공백 중 하나가 '있어도 되고 없어도 됨'
#  👉 빈칸 2개를 채우세요.

print("\n===== 도전 1: 변형된 형식 =====")
LEAK = r"(?:\d[-. ]?){9,}\d"          # 숫자 10개 이상이 이어지는 모양


def find_leaks(text):
    """가린 뒤에도 남아 있는 '긴 숫자 덩어리'를 찾는다."""
    return re.findall(LEAK, text)


TRICKY = ["연락처는 010 2345 6789 입니다", "전화 01023456789 로 주세요", "번호 010.2345.6789",
          "주민번호 9001011234567 (하이픈 없이)", "카드 9123 4567 8901 2345",
          "주문번호 20261102-0045 확인 부탁"]
for t in TRICKY:
    m = mask_pii(t)
    print(("⚠️ 누출 의심 " if find_leaks(m) else "✅ OK       "), m)

# 고친 규칙 — 구분 기호를 [-. ]? 로 바꿔 '있든 없든' 잡히게 합니다.
SEP = r"[-. ]?"
MASK_RULES_V2 = [
    ("주민등록번호", r"(\d{6})-?([1-4])\d{6}",                                r"\1-\2******"),
    ("카드번호",     rf"(\d{{4}}){SEP}\d{{4}}{SEP}\d{{4}}{SEP}(\d{{4}})",      r"\1-****-****-\2"),
    ("전화번호",     rf"(01[016789]){SEP}\d{{3,4}}{SEP}(\d{{4}})",             r"\1-****-\2"),
    ("이메일",       r"([A-Za-z0-9._%+-]{2})[A-Za-z0-9._%+-]*@",              r"\1***@"),
]


def mask_pii_v2(text):
    for kind, pattern, repl in MASK_RULES_V2:
        text = re.sub(pattern, repl, text)
    return text


print("\n[고친 규칙으로 다시]")
for t in TRICKY:
    m = mask_pii_v2(t)
    print(("⚠️ 누출 의심 " if find_leaks(m) else "✅ OK       "), m)

# ✍️ '주문번호'는 개인정보가 아닌데 '누출 의심'으로 나옵니다. 이런 오탐은 어떻게 다루면 좋을까요?
memo_challenge1 = "주문번호라는 문맥과 주문번호 형식을 활용해 예외를 구분하고 불확실한 경우 사람이 검토한다."


# %% [도전 2] 이름 가리기 — 규칙 vs LLM 🟡 ------------------------------------
#  이름은 정해진 '모양'이 없어 정규식이 어렵습니다. 두 방법을 비교해 봅시다.
#   방법 ① 규칙 : "이름은 ○○○", "성함은 ○○○", "○○○ 고객" 같은 '앞뒤 말'로 찾기
#   방법 ② LLM  : "이 문장에서 사람 이름만 쉼표로 나열해 줘" 라고 묻기
#  ⚠️ 방법 ②는 '원문'을 LLM에 보내야 합니다. 외부 클라우드 LLM이라면 그 자체가 위험!
#     → 사내·폐쇄망 LLM(Step 03)에서만 쓰거나, 규칙으로 먼저 거른 뒤 쓰는 것이 안전합니다.
#  👉 빈칸 2개를 채우세요.

print("\n===== 도전 2: 이름 가리기 =====")
NAME_RULES = [
    (r"(이름은|성함은)\s*([가-힣])[가-힣]{1,2}", r"\1 \2○○"),   # 이름은 김하늘 → 이름은 김○○
    (r"([가-힣])[가-힣]{1,2}(\s고객)",            r"\1○○\2"),   # 김하늘 고객 → 김○○ 고객
]


def mask_names_rule(text):
    for pattern, repl in NAME_RULES:
        text = re.sub(pattern, repl, text)
    return text


NAME_SYSTEM = "문장에서 사람 이름만 찾아 쉼표로 나열하세요. 이름이 없으면 '없음'이라고만 쓰세요."


def mask_names_llm(text):
    answer = ask(text, system=NAME_SYSTEM, temperature=0)
    if answer.strip() == "없음":
        return text
    for name in answer.split(","):
        name = name.strip()
        if len(name) >= 2:
            text = text.replace(name, name[0] + "○○")
    return text


NAME_TESTS = ["제 이름은 김하늘입니다. 배송 문의요.", "이도윤 고객입니다. 환불해 주세요.",
              "단골 고객인데 배송이 늦어요.", "환불이 아직입니다. 강지호 드림",
              "주문자: 박서연 / 배송 지연"]
for t in NAME_TESTS:
    print("원문  :", t)
    print("규칙①:", mask_names_rule(t))
    print("LLM ②:", mask_names_llm(t))
    print("-" * 60)

# ✍️ 규칙①이 틀린 문장(놓침·잘못 가림)은? LLM②는? 실제 서비스라면 어떻게 섞어 쓸까요?
memo_challenge2 = "규칙은 단골 고객을 이름으로 오인하고 강지호 드림과 주문자 표기를 놓칠 수 있다. LLM도 오탐과 누락이 가능하므로 실제 결과를 비교하고 내부 모델과 규칙을 결합한다."

print("\n🎉 도전 단계 완료! 맨 위 RUN_UNTIL 을 \"심화\" 로 바꾸면 심화 단계까지 실행됩니다.")
if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 40건 일괄 마스킹 + 검출률 리포트 🔴 -------------------------------
#  pii 열에는 사람이 미리 적어 둔 '정답'(이 문의에 들어 있는 개인정보 종류)이 있습니다.
#  가린 뒤에도 그 종류가 남아 있으면 '놓친 것'입니다. 종류별로 몇 %를 가렸는지 셉니다.
#   · df["열"].apply(함수) : 열의 값 하나하나에 함수를 적용
#  👉 빈칸 2개를 채우세요.

print("\n===== 심화 1: 일괄 마스킹 + 검출률 =====")


def mask_all(text):
    return mask_names_rule(mask_pii_v2(text))


df["masked"] = df["text"].apply(mask_all)

DETECT = {   # 가린 뒤에도 남아 있는지 확인하는 패턴 (구분 기호가 있든 없든)
    "주민등록번호": r"\d{6}-?[1-4]\d{6}",
    "카드번호": r"\d{4}[-. ]?\d{4}[-. ]?\d{4}[-. ]?\d{4}",
    "전화번호": r"01[016789][-. ]?\d{3,4}[-. ]?\d{4}",
    "이메일": EMAIL,
}


def still_there(row, kind):
    """가린 글(masked)에 kind 종류 개인정보가 아직 남아 있으면 True."""
    if kind == "이름":
        return isinstance(row["name"], str) and row["name"] in row["masked"]
    return re.search(DETECT[kind], row["masked"]) is not None


report = []
for kind in ["이름", "전화번호", "주민등록번호", "카드번호", "이메일"]:
    target = df[df["pii"].fillna("").str.contains(kind)]
    caught = target.apply(lambda r: not still_there(r, kind), axis=1)
    report.append({"종류": kind, "포함 문의": len(target), "가린 문의": int(caught.sum()),
                   "검출률": f"{caught.mean():.0%}"})
print(pd.DataFrame(report).to_string(index=False))

missed = df[df.apply(lambda r: any(still_there(r, k) for k in ["이름"] + list(DETECT)
                                   if k in str(r["pii"])), axis=1)]
print(f"\n놓친 문의 {len(missed)}건")
print(missed[["id", "masked"]].to_string(index=False))

df[["id", "channel", "masked"]].to_csv(RESULT_DIR / "step04_마스킹결과.csv", index=False, encoding="utf-8-sig")
print("→ step04_마스킹결과.csv 저장")


# %% [심화 2] 가명처리 — 같은 고객은 같은 가명(고객A, 고객B …)으로 🔴 -------------
#  마스킹(김○○)은 '누구인지'뿐 아니라 '같은 사람인지'도 지워 버립니다.
#  가명처리는 같은 사람에게 같은 가명을 붙여, 분석(같은 고객의 반복 문의)은 가능하게 합니다.
#   · 매핑표(진짜 이름 ↔ 가명)가 있으면 다시 알아볼 수 있다 → '가명정보' (매핑표는 따로 안전하게!)
#   · 매핑표까지 없애 누구도 알아볼 수 없게 만들면 → '익명정보'
#  👉 빈칸 1개를 채우세요.

print("\n===== 심화 2: 가명처리 =====")
pseudo_map = {}


def pseudonym(name):
    """처음 보는 이름이면 새 가명을 만들고, 본 적 있으면 같은 가명을 돌려준다."""
    if name not in pseudo_map:
        pseudo_map[name] = "고객" + chr(ord("A") + len(pseudo_map))
    return pseudo_map[name]


def pseudonymize(row):
    text = mask_pii_v2(row["text"])          # 번호·메일은 먼저 가리고
    if isinstance(row["name"], str):         # 이름은 가명으로 바꾼다
        text = text.replace(row["name"], pseudonym(row["name"]))
    return text


df["pseudo"] = df.apply(pseudonymize, axis=1)
named = df[df["name"].notna()]
print(named[["id", "pseudo"]].head(6).to_string(index=False))

print("\n가명별 문의 횟수 (같은 고객의 반복 문의 찾기)")
counts = named["name"].map(pseudo_map).value_counts()
print(counts.head(5).to_string())

pd.DataFrame(list(pseudo_map.items()), columns=["실명", "가명"]).to_csv(
    RESULT_DIR / "step04_가명매핑표_보관주의.csv", index=False, encoding="utf-8-sig")
print("→ step04_가명매핑표_보관주의.csv 저장 — 이 파일은 분석 파일과 '따로' 보관해야 합니다!")

# ✍️ 매핑표 파일이 분석 파일과 함께 유출되면 어떤 일이 생길까요? 어떻게 보관해야 할까요?
memo_advanced2 = "매핑표와 분석 파일이 함께 유출되면 실명 재식별이 가능하다. 별도 저장소에 암호화하고 접근 권한을 제한한다."

print("\n🏁 심화 단계까지 모두 완료! 결과 파일을 확인하고 제출하세요.")
