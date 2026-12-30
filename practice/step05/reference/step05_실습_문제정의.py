# =============================================================================
#  Step 05 실습 — AI 인터뷰 역할극 · 5 Why · 문제정의서 v0   [학생용]
#  산업 문제 AI Capstone PBL · 1주차 이해하기 · Step 05
# =============================================================================
#
#  오늘의 상황
#   우리 팀은 가상 기관의 담당자를 인터뷰하고 '진짜 문제'를 찾아야 합니다.
#   그런데 현장에 직접 갈 수는 없으니, LLM에게 그 담당자 '역할'을 맡겨 인터뷰합니다.
#     ① 시나리오 패키지(인터뷰 기록)를 읽고 숫자 단서를 찾는다
#     ② LLM 담당자에게 추가 질문을 한다 (역할극 인터뷰)
#     ③ 5 Why로 원인을 파고든다
#     ④ 팀 문제정의서 v0 와 AI 적합성 판단을 파일로 남긴다
#
#  🟢 기본  0~5단계 : 준비 → 연결 → 시나리오 읽기 → 역할극 인터뷰 → 5 Why → 문제정의서 v0
#                    (40분 · 실습 점수의 80%)
#  🟡 도전  도전 1~2 : LLM 검토관에게 문제정의서 피드백 받기 → 문제 나무 초안 만들기 (10분 · 가점)
#  🔴 심화  심화 1~2 : 내 질문 품질 점검(열린·닫힌·유도) → 두 번째 인물 인터뷰로 관점 비교 (자율 · 가점)
#
#  ▶ 사용 방법
#   1. 이 파일과 시나리오 파일 3개(step05_scenario_*.md)를 '같은 폴더'에 둡니다.
#   2. 아래 SCENARIO 값을 우리 팀이 고른 시나리오로 바꿉니다.
#   3. 코드 안의 ____ (밑줄 4개)가 빈칸입니다. 알맞은 코드로 바꾸고 파일을 저장하세요.
#      "" 로 비어 있는 곳(질문·메모·문제정의서 칸)은 여러분의 글을 쓰는 곳입니다.
#   4. 터미널에서 실행합니다.          python step05_실습_문제정의.py
#      (VS Code에서는 '# %%' 로 나뉜 칸 단위로도 실행할 수 있습니다.)
#   5. 처음에는 기본 단계까지만 실행됩니다. 아래 RUN_UNTIL 값을 "도전" → "심화" 로
#      바꾸면 그 단계까지 이어서 실행됩니다.
#   6. 빈칸을 채우지 않고 실행하면 NameError 같은 오류가 납니다.
#      오류 메시지에 나온 '줄 번호(line)'로 가서 ____ 를 채우세요.
#   7. 실행 결과는 화면과 step05_실행결과.txt 에 함께 저장됩니다.
#      인터뷰 기록은 step05_인터뷰기록.md, 문제정의서는 step05_문제정의서_v0.md 로 저장됩니다(제출용).
#
#  ⚠️ 약속 — 역할극 상대는 LLM이 연기하는 '가상 인물'입니다. LLM의 답은 '가설'이지
#            사실이 아닙니다. 실제 프로젝트에서는 반드시 진짜 사람과 데이터로 확인합니다.
# =============================================================================


# %% [설정] 어디까지 실행할까요? ------------------------------------------------
import os
from pathlib import Path

from dotenv import load_dotenv

# 스크립트 위치를 기준으로 실습 파일을 읽고 결과를 저장합니다.
STEP_DIR = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if "__file__" not in globals() and STEP_DIR.name != "Step05":
    STEP_DIR = STEP_DIR / "Step05"
load_dotenv(STEP_DIR.parent / ".env", encoding="utf-8-sig")

RUN_UNTIL = os.environ.get("STEP_RUN_UNTIL", "기본")
if RUN_UNTIL not in {"기본", "도전", "심화"}:
    raise SystemExit("STEP_RUN_UNTIL은 기본, 도전, 심화 중 하나여야 합니다.")
SCENARIO  = "public"   # "public"(공공·민원) / "finance"(금융·상담) / "factory"(제조·설비)
FREE_TALK = True       # True 이면 3단계 끝에 내가 직접 질문을 입력하는 '자유 인터뷰'를 합니다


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


sys.stdout = _SaveOutput(STEP_DIR / "step05_실행결과.txt")


# %% [0단계] 준비 — 시나리오 파일 확인 🟢 ---------------------------------------
# 이 파일 안이 아니라 '터미널'에서 한 번만 실행하세요. (Step 01~4에서 설치했다면 생략)
#
#     pip install openai
#
#  · re, json : 파이썬에 기본으로 들어 있어 설치가 필요 없습니다.


SCENARIO_FILES = {
    "public":  "step05_scenario_public.md",    # 공공 — 새솔구청 민원접수팀
    "finance": "step05_scenario_finance.md",   # 금융 — 한빛저축은행 고객상담센터
    "factory": "step05_scenario_factory.md",   # 제조 — 대한정밀 사출성형 공장
}
DATA_FILE = STEP_DIR / SCENARIO_FILES[SCENARIO]
if not os.path.exists(DATA_FILE):
    print(f"❌ {DATA_FILE} 파일이 없습니다. 이 .py 파일과 같은 폴더에 두었는지 확인하세요.")
    print("   실습 폴더:", STEP_DIR)
    sys.exit(1)
print("✅ 시나리오 파일 확인 완료:", DATA_FILE)


# %% [1단계] LLM 서버와 연결하기 🟢 (Step 01 복습) ---------------------------------
#   · BASE_URL : LLM 서버의 주소   · API_KEY : 나의 비밀 열쇠   · MODEL : 사용할 모델 이름
#  🔐 API 키는 코드에 적지 말고 실행할 때 입력하세요. (Step 04 보안 습관)

from getpass import getpass
from openai import OpenAI

BASE_URL = os.environ.get("LLM_BASE_URL", "https://강사가-안내한-주소/v1")   # ← 강사가 안내한 주소로 바꾸세요
MODEL    = os.environ.get("LLM_MODEL", "강사가-안내한-모델명")            # ← 강사가 안내한 모델 이름으로 바꾸세요
if "강사가-안내한" in BASE_URL or "강사가-안내한" in MODEL:
    raise SystemExit("강사가 안내한 서버 주소와 모델을 LLM_BASE_URL, LLM_MODEL에 설정하세요.")
API_KEY  = (os.environ.get("LLM_API_KEY")
            or getpass("API 키를 붙여넣고 Enter: "))

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


def ask(prompt, system=None, temperature=0.7):
    """프롬프트를 보내고 LLM의 답변(문자열)을 돌려준다. (한 번 묻고 끝나는 질문용)"""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    response = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=temperature)
    return response.choices[0].message.content


print("✅ 연결 시험:", ask("'준비 완료'라고만 답하세요.", temperature=0))


# %% [2단계] 시나리오 패키지 읽기 — 숫자 단서 찾기 🟢 ------------------------------
#  시나리오 파일은 '## 제목' 으로 나뉘어 있습니다. 제목별로 잘라 사전(dict)에 담습니다.
#   · 글.split("\n## ")  : '줄바꿈 + ## ' 이 나올 때마다 글을 잘라 리스트로 만든다
#   · 글.split("\n", 1)  : 첫 줄바꿈에서 '한 번만' 잘라 [첫 줄, 나머지] 로 만든다
#  좋은 문제정의서에는 '얼마나'가 꼭 들어갑니다. 인터뷰 속 '숫자'가 바로 그 단서입니다.
#  👉 빈칸 3개를 채우세요.

import re

print("\n===== 2단계: 시나리오 읽기 =====")


def read_sections(path):
    """'## 제목' 단위로 잘라 {제목: 내용} 사전으로 돌려준다."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    sections = {}
    for block in text.____("\n## ")[1:]:      # [1:] → 맨 앞 머리말은 건너뜀
        title, body = block.split("\n", 1)
        sections[title.strip()] = body.strip()
    return sections


pkg = read_sections(DATA_FILE)
print("섹션 목록:", list(pkg.____()))
print("\n[회사 소개]\n" + pkg["회사 소개"])
print("\n[인터뷰 상대]\n" + pkg["인터뷰 상대"])

print("\n[인터뷰 기록 속 숫자 단서] — '얼마나'를 쓸 때 쓰세요")
for line in pkg["인터뷰 기록"].split("\n"):
    if re.search(r"____", line):            # 숫자가 하나라도 들어 있는 줄 (빈칸이면 아무것도 안 나와요)
        print("  🔢", line)

# ✍️ 인터뷰 상대가 '원하는 해결책'은 무엇이었나요? 그것이 곧 '문제'일까요?
memo_step2 = ""


# %% [3단계] 역할극 인터뷰 — LLM에게 담당자 역할 맡기기 🟢 -------------------------
#  Step 01~4의 ask()는 한 번 묻고 끝났습니다. 인터뷰는 '대화'이므로 앞의 말을 기억해야 합니다.
#  → 주고받은 말을 history 리스트에 계속 쌓아서 '통째로' 보냅니다. (멀티턴 대화)
#     [system: 역할 설명] → [user: 질문1] → [assistant: 답1] → [user: 질문2] → …
#  👉 빈칸 3개를 채우고, 내 질문 3개를 QUESTIONS 에 쓰세요.

print("\n===== 3단계: 역할극 인터뷰 =====")
PERSONA_SYSTEM = f"""당신은 지금부터 아래 인물을 연기합니다. 대학생 인터뷰어의 질문에 이 인물로서 답하세요.

[인물]
{pkg["인터뷰 상대"]}

[일하는 곳]
{pkg["회사 소개"]}

[알고 있는 사실]
{pkg["알고 있는 사실"]}

[숨은 사실 — 관련된 내용을 구체적으로 물어볼 때만 말하기]
{pkg["숨은 사실"]}

규칙:
1. 이 인물의 말투로, 1인칭 구어체로 2~4문장 이내로 답한다.
2. 위 자료에 없는 숫자나 사실은 지어내지 말고 "정확히는 모르겠어요, 확인해 봐야 해요"라고 답한다.
3. 묻는 것에만 답하고, 숨은 사실을 한꺼번에 털어놓지 않는다."""

history = [{"role": "system", "content": PERSONA_SYSTEM}]


def interview(question):
    """질문을 history에 쌓고, 지금까지의 대화 전체를 보내 답을 받는다."""
    history.append({"role": "user", "content": question})
    response = client.chat.completions.create(
        model=MODEL, messages=____, temperature=0.5)
    answer = response.choices[0].message.content
    history.append({"role": ____, "content": answer})    # 답도 쌓아야 다음에 기억함
    return answer


QUESTIONS = [
    "하루 일과를 아침부터 순서대로 이야기해 주세요.",                       # 예시 질문 ①
    "가장 최근에 일이 꼬였던 날은 언제였나요? 무슨 일이 있었나요?",          # 예시 질문 ②
    "",   # ✍️ 내 질문 ① — '얼마나'를 알아내는 질문 (예: 그 일에 한 달에 몇 시간 쓰시나요?)
    "",   # ✍️ 내 질문 ② — '왜'를 알아내는 질문
    "",   # ✍️ 내 질문 ③ — 아직 모르는 사실(숨은 사실)을 찾는 질문
]

print("⚠️ 지금부터 답하는 사람은 LLM이 연기하는 '가상 인물'입니다.\n")
for q in QUESTIONS:
    if not q.strip():                          # 아직 안 쓴 질문은 건너뜀
        continue
    print("🙋 질문:", q)
    print("💬 답변:", ____(q))
    print()

if FREE_TALK:
    print("[자유 인터뷰] 더 묻고 싶은 것을 입력하세요. 끝내려면 아무것도 쓰지 말고 Enter.")
    while True:
        try:
            q = input("🙋 질문: ").strip()
        except EOFError:                       # 입력할 수 없는 환경이면 그냥 끝냄
            print()
            break
        if not q:
            break
        print("💬 답변:", interview(q), "\n")

# 인터뷰 기록 저장 (system 역할 설명은 빼고 질문·답만)
with open(STEP_DIR / "step05_인터뷰기록.md", "w", encoding="utf-8") as f:
    f.write(f"# 역할극 인터뷰 기록 — {DATA_FILE.name}\n\n")
    for m in history[1:]:
        who = "🙋 인터뷰어" if m["role"] == "user" else "💬 답변(가상 인물)"
        f.write(f"**{who}**: {m['content']}\n\n")
print(f"→ step05_인터뷰기록.md 저장 (질문·답 {len(history) - 1}개)")

# ✍️ 인터뷰에서 새로 알게 된 사실 중 가장 중요한 것은? (시나리오 파일에 없던 것이면 더 좋아요)
memo_step3 = ""


# %% [4단계] 5 Why — '왜?'를 다섯 번 물어 원인 파고들기 🟢 ------------------------
#  겉으로 보이는 불편(증상)에서 출발해, 답을 듣고 그 답에 다시 '왜?'를 묻습니다.
#  다섯 번은 '정답 횟수'가 아니라 '충분히 깊이'라는 뜻입니다. 모르면 멈춥니다.
#  ⚠️ LLM 인물의 답은 '가설'입니다. 5단계 문제정의서에는 확인된 사실 위주로 씁니다.
#  👉 PROBLEM 에 출발 불편을 쓰고, 빈칸 3개를 채우세요.

print("\n===== 4단계: 5 Why =====")
PROBLEM = ""   # ✍️ 인터뷰에서 들은 '불편' 한 문장 (예: 민원 처리가 처리기한을 넘긴다)
if not PROBLEM.strip():
    PROBLEM = "일이 자꾸 늦어진다"

why_chain = [PROBLEM]
current = PROBLEM
for i in range(____):
    answer = interview(f"'{current}' — 왜 그런 일이 생기나요? 가장 큰 이유 하나만 한 문장으로 말해 주세요.")
    print(f"  Why {i + 1}. {current}\n     → {answer}")
    if "모르겠" in answer:                     # 더 모른다고 하면 그만 묻기
        print("     (여기서 멈춤 — 진짜 현장에서 확인해야 할 질문입니다)")
        ____
    why_chain.append(answer)
    current = ____                      # 방금 들은 답에 다시 '왜?'를 묻는다

print(f"\n출발 불편: {why_chain[0]}")
print(f"가장 깊은 원인(가설): {why_chain[-1]}")

# ✍️ 5 Why 중 '사람 탓'(예: 담당자가 실수해서)으로 끝난 답이 있나요? 그 뒤에 숨은 '구조'는?
memo_step4 = ""


# %% [5단계] 팀 문제정의서 v0 + AI 적합성 판단 🟢 --------------------------------
#  좋은 문제정의서의 5요소: 누가 / 어떤 상황에서 / 무엇 때문에 / 얼마나 / 어떻게 측정
#  AI 적합성 5문항에는 "예" / "아니오" / "모름" 중 하나와 근거를 씁니다.
#  👉 문제정의서 칸과 AI 적합성 답을 채우고, 코드 빈칸 2개를 채우세요.

print("\n===== 5단계: 문제정의서 v0 =====")
TEAM = ""                   # ✍️ 팀 이름

PROBLEM_DEF = {
    "누가":       "",   # 어려움을 겪는 사람 (예: 민원접수팀 배정 담당자 2명)
    "어떤 상황에서": "",   # 언제·어디서 (예: 하루 380건의 온라인 민원을 부서에 배정할 때)
    "무엇 때문에":  "",   # 원인 (예: 배정 기준이 낡은 문서와 개인 경험에만 있어서)
    "얼마나":      "",   # 지금 크기 — 숫자! (예: 재배정 20%, 기한 초과 월 140건)
    "어떻게 측정":  "",   # 지표·지금값·목표값 (예: 재배정 비율 20% → 10%)
}
AS_IS = ""   # 지금 일하는 흐름 한두 줄
TO_BE = ""   # 바뀐 뒤의 흐름 한두 줄 (사람이 확인하는 지점 포함!)

AI_FIT = [
    # (질문,                                  답,         근거)
    ("반복적인가?",                          "", ""),
    ("데이터가 있는가?",                      "", ""),
    ("규칙(if문·엑셀)만으로는 안 되는가?",      "", ""),
    ("틀려도 감당 가능한가? (사람 확인 포함)",   "", ""),
    ("효과를 숫자로 측정할 수 있는가?",         "", ""),
]

# (1) 빠진 칸 · 숫자 없는 '얼마나' 점검
empty = [k for k, v in PROBLEM_DEF.items() if not v.strip()]
if empty:
    print("⚠️ 아직 비어 있는 칸:", ", ".join(empty))
if not re.search(r"\d", PROBLEM_DEF["얼마나"]):
    print("⚠️ '얼마나'에 숫자가 없습니다. 인터뷰의 숫자 단서(2단계)를 넣어 보세요.")

# (2) 한 문장 문제 진술
statement = (f"{PROBLEM_DEF['누가']}은(는) {PROBLEM_DEF['어떤 상황에서']}, "
             f"{PROBLEM_DEF['무엇 때문에']} 어려움을 겪고 있다. 현재 {PROBLEM_DEF['얼마나']}. "
             f"우리는 {PROBLEM_DEF['어떻게 측정']}(으)로 개선을 확인한다.")
print("📌 문제 진술:", statement)

# (3) AI 적합성 판정 — "예"의 개수로 판단
yes = sum(1 for q, ans, why in AI_FIT if ans == ____)
if yes == 5:
    verdict = "AI 후보로 적합 — 2주차에 해결 설계로 진행"
elif yes >= ____:
    verdict = "조건부 — '아니오/모름' 항목부터 보완한 뒤 진행"
else:
    verdict = "AI보다 규칙·프로세스 개선을 먼저 검토"
print(f"🤖 AI 적합성: 5문항 중 '예' {yes}개 → {verdict}")

lines = [f"# 문제정의서 v0 — {TEAM or '(팀 이름)'}", "",
         f"- 시나리오: {DATA_FILE}", "", "## 1. 문제 정의 (5요소)", "",
         "| 요소 | 내용 |", "|---|---|"]
lines += [f"| {k} | {v or '미작성'} |" for k, v in PROBLEM_DEF.items()]
lines += ["", "## 2. 한 문장 문제 진술", "", statement,
          "", "## 3. 근거 — 5 Why (LLM 역할극 결과 · 가설)", ""]
lines += [f"- 출발 불편: {why_chain[0]}"] + [f"- Why {i}: {w}" for i, w in enumerate(why_chain[1:], start=1)]
lines += ["", "## 4. As-Is → To-Be", "", f"- As-Is: {AS_IS or '미작성'}", f"- To-Be: {TO_BE or '미작성'}",
          "", "## 5. AI 적합성 판단", "", "| 질문 | 답 | 근거 |", "|---|---|---|"]
lines += [f"| {q} | {a or '미작성'} | {w} |" for q, a, w in AI_FIT]
lines += ["", f"**판정: '예' {yes}개 → {verdict}**", "",
          "## 6. 아직 모르는 것 (다음에 확인할 것)", "", "- ", ""]
with open(STEP_DIR / "step05_문제정의서_v0.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("→ step05_문제정의서_v0.md 저장 (제출용 — 팀 토의 때 고쳐 쓰세요)")

print("\n🎉 기본 단계 완료! 시간이 남으면 맨 위 RUN_UNTIL 을 \"도전\" 으로 바꾸고 다시 실행하세요.")
if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] LLM 검토관 — 문제정의서 피드백 받기 🟡 ------------------------------
#  LLM에게 '깐깐한 검토관' 역할을 주고, 5요소가 구체적인지 점검받습니다.
#  검토 기준(루브릭)을 프롬프트에 분명히 적을수록 피드백이 쓸모 있어집니다.
#  ⚠️ 검토관도 틀릴 수 있습니다. 피드백을 '참고'하고 판단은 팀이 합니다.
#  👉 빈칸 2개를 채우세요.

print("\n===== 도전 1: LLM 검토관 피드백 =====")
REVIEW_SYSTEM = """당신은 AI 프로젝트 문제정의서를 검토하는 깐깐한 멘토입니다.
아래 5요소를 하나씩 보고, 각 요소에 대해 '좋음' 또는 '보완'으로 판정하고 한 줄 조언을 쓰세요.
- 누가: 실제 사람·역할이 구체적인가? ('사용자', '모두'처럼 막연하지 않은가?)
- 어떤 상황에서: 언제·어디서 생기는 일인지 그려지는가?
- 무엇 때문에: 증상이 아니라 원인인가? 해결책(예: AI가 없어서)을 원인으로 쓰지 않았는가?
- 얼마나: 숫자가 있는가?
- 어떻게 측정: 지표, 지금값, 목표값이 있는가?
출력 형식: '요소 | 판정 | 조언' 다섯 줄. 마지막 줄에 '가장 먼저 고칠 것: …' 한 줄."""

doc = "\n".join(lines)
feedback = ask(doc, system=____, temperature=____)
print(feedback)

# ✍️ 검토관의 조언 중 '동의하는 것' 하나와 '동의하지 않는 것' 하나를 이유와 함께 쓰세요.
memo_challenge1 = ""


# %% [도전 2] 문제 나무 초안 만들기 — JSON으로 받기 🟡 -----------------------------
#  문제 나무: 줄기 = 핵심 문제 / 뿌리 = 원인 / 가지 = 결과(영향)
#  LLM에게 JSON 형식으로 달라고 하면 파이썬이 바로 읽을 수 있습니다. (Step 02 복습)
#  👉 빈칸 2개를 채우세요.

import json

print("\n===== 도전 2: 문제 나무 =====")
TREE_SYSTEM = """인터뷰 기록을 읽고 문제 나무를 만드세요.
반드시 아래 JSON 형식으로만 답하세요. 다른 말은 쓰지 마세요.
{"핵심 문제": "한 문장", "원인": ["원인1", "원인2", "원인3"], "결과": ["결과1", "결과2"]}
원인과 결과는 인터뷰 기록에 근거한 것만 쓰세요."""

talk = "\n".join(f"{m['role']}: {m['content']}" for m in history[1:])
raw = ask(pkg["인터뷰 기록"] + "\n" + talk, system=TREE_SYSTEM, temperature=0)
raw = raw[raw.find("{"): raw.rfind("}") + 1]       # 혹시 앞뒤에 말이 붙어도 { … } 만 잘라냄
tree = json.____(raw)

print("🍃 결과(가지)")
for effect in tree["결과"]:
    print("   └", effect)
print("🌳 핵심 문제(줄기):", tree["핵심 문제"])
print("🌱 원인(뿌리)")
for cause in tree[____]:
    print("   └", cause)

with open(STEP_DIR / "step05_문제나무.md", "w", encoding="utf-8") as f:
    f.write("# 문제 나무 초안 (LLM 작성 · 팀이 검토할 것)\n\n")
    f.write("## 결과 (가지)\n" + "\n".join("- " + e for e in tree["결과"]) + "\n\n")
    f.write(f"## 핵심 문제 (줄기)\n- {tree['핵심 문제']}\n\n")
    f.write("## 원인 (뿌리)\n" + "\n".join("- " + c for c in tree["원인"]) + "\n")
print("→ step05_문제나무.md 저장")

# ✍️ 원인(뿌리) 중 AI로 공략할 수 있는 것과, AI가 아니라 '일하는 방식'을 바꿔야 하는 것은?
memo_challenge2 = ""

print("\n🎉 도전 단계 완료! 맨 위 RUN_UNTIL 을 \"심화\" 로 바꾸면 심화 단계까지 실행됩니다.")
if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 내 질문 품질 점검 — 열린 · 닫힌 · 유도 질문 🔴 ------------------------
#  · 열린 질문 : "어떻게 / 무엇을 / 언제 ~했나요?"   → 이야기가 나온다 (좋음)
#  · 닫힌 질문 : "~인가요? (예/아니오)"              → 사실 확인용 (가끔은 필요)
#  · 유도 질문 : "~하면 좋겠죠?" 처럼 답을 정해 둔 질문 → 듣고 싶은 말만 듣게 된다 (피하기)
#  Step 03에서 배운 '정해진 목록 중 하나로 분류하기'를 다시 씁니다.
#  👉 빈칸 2개를 채우세요.

print("\n===== 심화 1: 질문 품질 점검 =====")
LABELS = ["열린", "닫힌", "유도"]
QTYPE_SYSTEM = ("인터뷰 질문을 '열린', '닫힌', '유도' 중 하나로만 분류하세요. 다른 말은 쓰지 마세요.\n"
                "열린: 이야기를 끌어내는 질문 / 닫힌: 예·아니오로 답하는 질문 / 유도: 답을 정해 두고 동의를 구하는 질문")

my_questions = [m["content"] for m in history[1:] if m["role"] == "user" and "왜 그런 일이" not in m["content"]]
counts = {label: 0 for label in LABELS}
for q in my_questions:
    label = ask(q, system=QTYPE_SYSTEM, temperature=0).strip()
    label = next((l for l in LABELS if l in label), "열린")   # 목록 밖 답 다듬기 (Step 03)
    counts[label] += ____
    print(f"  [{label}] {q}")
print("질문 유형 개수:", counts)
if counts["유도"] > ____:
    print("💡 유도 질문을 열린 질문으로 바꿔 보세요. 예) '챗봇이 있으면 좋겠죠?' → '지금은 그 일을 어떻게 하고 계세요?'")


# %% [심화 2] 두 번째 인물 인터뷰 — 같은 질문, 다른 관점 🔴 ------------------------
#  문제는 보는 사람에 따라 다르게 보입니다. (담당자 vs 민원인, 상담원 vs 팀장, 반장 vs 생산팀장)
#  두 번째 인물에게 '새 history'를 만들어 같은 질문을 하고 답을 나란히 비교합니다.
#  👉 빈칸 1개를 채우세요.

print("\n===== 심화 2: 두 번째 인물과 관점 비교 =====")
SECOND_SYSTEM = (PERSONA_SYSTEM.replace(pkg["인터뷰 상대"], pkg["두 번째 인터뷰 상대"])
                 + "\n4. 위 자료 중 이 인물이 자기 입장에서 알 수 없는 내부 사정은 모른다고 답한다.")
history2 = [{"role": "system", "content": SECOND_SYSTEM}]


def interview2(question):
    history2.append({"role": "user", "content": question})
    response = client.chat.completions.create(model=MODEL, messages=____, temperature=0.5)
    answer = response.choices[0].message.content
    history2.append({"role": "assistant", "content": answer})
    return answer


SAME_QUESTIONS = ["이 일에서 가장 불편한 점은 무엇인가요?",
                  "그 불편이 해결되면 무엇이 가장 달라지나요?",
                  "AI가 이 일을 돕는다면 가장 걱정되는 점은 무엇인가요?"]
compare = ["| 질문 | 첫 번째 인물 | 두 번째 인물 |", "|---|---|---|"]
for q in SAME_QUESTIONS:
    a1, a2 = interview(q), interview2(q)
    print(f"🙋 {q}\n  👤1: {a1}\n  👤2: {a2}\n")
    compare.append(f"| {q} | {a1} | {a2} |")
with open(STEP_DIR / "step05_관점비교.md", "w", encoding="utf-8") as f:
    f.write("# 두 인물의 관점 비교 (LLM 역할극 · 가설)\n\n" + "\n".join(compare) + "\n")
print("→ step05_관점비교.md 저장")

# ✍️ 두 사람이 생각하는 '문제'는 같은가요, 다른가요? 문제정의서의 '누가'를 바꿔야 할까요?
memo_advanced2 = ""

print("\n🏁 심화 단계까지 모두 완료! 결과 파일을 확인하고 제출하세요.")
