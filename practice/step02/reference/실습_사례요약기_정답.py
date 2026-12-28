# =============================================================================
#  Day 2 실습 — 사례 요약기 (기사 → 문제·해결·효과·한계)          [정답]
#  산업 문제 AI Capstone PBL · 1주차 이해하기 · Day 2 산업의 AI 활용 사례
# =============================================================================
#
#  오늘은 AI 도입 기사를 넣으면 '문제 → 해결 → 효과 → 한계' 4칸으로 정리해 주는
#  '사례 요약기'를 만듭니다. 프롬프트 5요소(역할·지시·맥락·예시·출력 형식)를 직접 써 봅니다.
#
#  🟢 기본  0~4단계 : 연결 → 기사 불러오기 → 4칸 요약 프롬프트 → 원문 대조   (40분 · 실습 점수의 80%)
#  🟡 도전  도전 1~3 : JSON 형식 고정 · 안전한 JSON 꺼내기 · 예시로 형태 분류  (25분 · 가점)
#  🔴 심화  심화 1~3 : 6건 일괄 처리 → 표 · 표 분석 · 사례 분석 카드 자동 생성 (자율 · 가점)
#
#  ▶ 사용 방법
#   1. 이 파일과 day2_articles.py(가상 기사 6건)를 같은 폴더에 둡니다.
#   2. 코드 안의 ____ (밑줄 4개)가 빈칸입니다. 알맞은 코드로 바꾸고 파일을 저장하세요.
#   3. 터미널에서 실행합니다.          python Day02_실습_사례요약기.py
#      (VS Code에서는 '# %%' 로 나뉜 칸 단위로도 실행할 수 있습니다.)
#   4. 처음에는 기본 단계까지만 실행됩니다. 아래 RUN_UNTIL 값을 "도전" → "심화" 로
#      바꾸면 그 단계까지 이어서 실행됩니다.
#   5. 빈칸을 채우지 않고 실행하면 NameError 같은 오류가 납니다.
#      오류 메시지에 나온 '줄 번호(line)'로 가서 ____ 를 채우세요.
#   6. 실행 결과는 화면에 나오는 동시에 day2_실행결과.txt 파일에도 저장됩니다(제출용).
#
#  ⚠️ 약속 — 실습 기사는 모두 가상입니다. 실제 개인정보·회사 내부 자료를 입력하지 마세요.
#            LLM의 요약은 틀릴 수 있으므로 반드시 원문과 대조해 내가 검토합니다.
# =============================================================================


# %% [설정] 어디까지 실행할까요? ------------------------------------------------
RUN_UNTIL = "심화"     # "기본" → "도전" → "심화" 순서로 바꿔 가며 진행하세요

# JSON 모드: 서버가 response_format 옵션을 지원하지 않아 오류가 나면 False 로 바꾸세요.
USE_JSON_MODE = True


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


sys.stdout = _SaveOutput("day2_실행결과.txt")


# %% [0단계] 준비 🟢 -----------------------------------------------------------
# 이 파일 안이 아니라 '터미널'에서 한 번만 실행하세요. (Day 1에 설치했다면 생략)
#
#     pip install openai pandas
#
# 같은 폴더에 day2_articles.py 가 있어야 합니다. 확인:  python day2_articles.py


# %% [1단계] LLM 연결 + 도우미 함수 🟢 (Day 1 복습) ------------------------------
#  Day 1의 ask() 를 조금 키웠습니다.
#   · chat(messages, ...) : 메시지 '목록'을 통째로 보내는 기본 함수 (도전 3에서 직접 사용)
#   · ask(prompt, ...)    : 질문 하나만 보내면 되는 간편 함수 — 안에서 chat() 을 부릅니다
#   · json_mode=True      : "JSON으로만 답하라"는 서버 옵션을 켭니다 (도전 1부터 사용)

import os
import json
from getpass import getpass
from openai import OpenAI

BASE_URL = "https://api.openai.com/v1"   # ← 강사가 안내한 주소로 바꾸세요
MODEL    = "gpt-5.4-mini"            # ← 강사가 안내한 모델 이름으로 바꾸세요
API_KEY  = (os.environ.get("LLM_API_KEY")
            or getpass("API 키를 붙여넣고 Enter: "))

client = OpenAI(base_url=BASE_URL, api_key=API_KEY)


def chat(messages, temperature=0.7, json_mode=False):
    """메시지 목록을 보내고 LLM의 답변(문자열)을 돌려준다."""
    options = {}                                     # 추가 옵션을 담을 빈 딕셔너리
    if json_mode and USE_JSON_MODE:
        options["response_format"] = {"type": "json_object"}   # JSON으로만 답하게 하는 옵션
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
        **options,                                   # 딕셔너리 안의 옵션을 풀어서 전달
    )
    return response.choices[0].message.content


def ask(prompt, system=None, temperature=0.7, json_mode=False):
    """프롬프트 하나를 보내고 답변(문자열)을 돌려준다."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return chat(messages, temperature, json_mode)


print("✅ 준비 완료 — 모델:", MODEL)


# %% [2단계] 가상 기사 불러오기 🟢 -----------------------------------------------
#  day2_articles.py 안의 ARTICLES(기사 6건 리스트)를 가져옵니다.
#  기사 하나는 {"id", "industry", "title", "text"} 키를 가진 딕셔너리입니다.
#  👉 빈칸 3개를 채우세요.

from day2_articles import ARTICLES

print("\n===== 2단계: 기사 목록 =====")
for a in ARTICLES:
    print(f"[{a['id']}] ({a['industry']}) {a['title']}")

article = ARTICLES[0]            # 첫 번째 기사(A1)로 실습합니다. 리스트 번호는 0부터!
print("\n오늘 요약할 기사:", article["title"])
print("본문 글자 수:", len(article["text"]))


# %% [3단계] 4칸 요약 — 나쁜 프롬프트 vs 5요소 프롬프트 🟢 (오늘의 핵심) ------------
#  ① 먼저 '나쁜 프롬프트'로 요약해 보고, ② 5요소를 갖춘 프롬프트와 비교합니다.
#  5요소 = 역할 · 지시 · 맥락 · 예시 · 출력 형식  (예시는 도전 3에서 추가합니다)
#  👉 [규칙] 줄의 빈칸에는 기사에 없는 내용을 대신 쓸 '약속된 말'을 넣으세요.

print("\n===== 3단계-① 나쁜 프롬프트 =====")
bad_answer = ask("이 기사 요약해 줘\n\n" + article["text"], temperature=0)
print(bad_answer)

SYSTEM_4 = """[역할] 당신은 산업 AI 도입 사례를 분석하는 애널리스트입니다.
[지시] 사용자가 준 기사를 읽고 '문제 / 해결 / 효과 / 한계' 4칸으로 정리하세요.
[맥락] 정리한 내용은 AI를 처음 배우는 대학생이 사례를 공부하는 데 씁니다.
[규칙] 기사에 없는 내용은 지어내지 말고 반드시 '정보 없음'이라고 쓰세요.
[출력 형식]
문제: (누가, 무엇 때문에 힘들었나 — 1~2문장)
해결: (AI를 업무의 어디에, 어떻게 넣었나 — 1~2문장)
효과: (무엇이 얼마나 좋아졌나 — 기사에 숫자가 있으면 숫자 포함)
한계: (아직 안 되는 것, 위험 — 1~2문장)"""

print("\n===== 3단계-② 5요소 프롬프트 =====")
good_answer = ask(article["text"], system=SYSTEM_4, temperature=0)
print(good_answer)

# ✍️ 기록하기 — 두 결과를 비교해 따옴표 안을 채운 뒤 다시 저장하세요.
memo_step3 = {
    "나쁜 프롬프트 결과의 특징": "형식이 매번 다르고, 한계를 빼먹거나 홍보 문구를 그대로 옮김 (예시)",
    "5요소 프롬프트 결과의 특징": "4칸이 항상 같은 순서로 나오고, 숫자가 들어가며, 없는 내용은 '정보 없음'으로 표시됨 (예시)",
}


# %% [4단계] 원문과 대조하기 — 사람의 검토 🟢 -------------------------------------
#  LLM 요약을 그대로 믿으면 안 됩니다. 원문을 다시 읽고 아래 질문에 답하세요.
#  "예" / "아니오" 와 근거를 한 줄로 적습니다.

print("\n===== 4단계: 원문 대조 체크 =====")
check_step4 = {
    "숫자(38%, 12%, 5.1일, 3.8일)가 원문과 똑같은가?": "예 — 38%→12%, 5.1일→3.8일 모두 일치 (예시)",
    "원문에 없는 내용을 지어낸 곳이 있는가?":           "아니오 — 지어낸 내용 없음 (예시)",
    "'한계' 칸이 원문의 한계를 빠짐없이 담았는가?":      "예 — 긴 민원·새 정책 이름 오분류를 담음 (예시)",
}
for q, a in check_step4.items():
    print(f"- {q}  →  {a or '(아직 확인 안 함)'}")

print("\n🎉 기본 단계 완료! 시간이 남으면 맨 위 RUN_UNTIL 을 \"도전\" 으로 바꾸고 다시 실행하세요.")
if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] JSON 형식으로 고정하기 🟡 -----------------------------------------
#  사람이 읽는 글이 아니라 '프로그램이 읽을 수 있는' JSON으로 받으면,
#  결과를 표·파일·화면에 바로 쓸 수 있습니다. JSON ≈ 파이썬 딕셔너리!
#   · json_mode=True : 서버에 JSON으로만 답하라고 요청
#   · json.loads()   : JSON 글자 → 파이썬 딕셔너리로 바꾸기
#   · try / except   : 오류가 나도 프로그램을 멈추지 않고 except 아래를 실행

SYSTEM_JSON = """[역할] 당신은 산업 AI 도입 사례를 분석하는 애널리스트입니다.
[지시] 사용자가 준 기사를 읽고 문제/해결/효과/한계로 정리하세요.
[규칙] 기사에 없는 내용은 지어내지 말고 반드시 '정보 없음'이라고 쓰세요.
[출력 형식] 반드시 아래 키를 가진 JSON 하나로만 답하세요. 다른 말은 쓰지 마세요.
{"industry": "산업 분야", "company": "회사·기관 이름",
 "problem": "문제", "solution": "해결", "effect": "효과", "limit": "한계"}"""

print("\n===== 도전 1: JSON 형식 =====")
answer = ask(article["text"], system=SYSTEM_JSON, temperature=0, json_mode=True)
print("LLM이 보낸 글자 그대로:", answer[:120], "...")

try:
    case = json.loads(answer)        # 글자 → 딕셔너리
    print("자료형:", type(case))
    print("문제 :", case["problem"])
    print("효과 :", case["effect"])
except json.JSONDecodeError as e:          # JSON 모양이 아니면 여기로 옵니다
    print("❌ json.loads 실패:", e)
    print("   → 답에 JSON 말고 다른 글자가 섞였어요. 도전 2에서 해결합니다!")


# %% [도전 2] JSON이 깨질 때를 대비하기 🟡 ---------------------------------------
#  LLM이 ```json ... ``` 같은 꾸밈 글자나 설명을 붙이면 json.loads() 가 실패합니다.
#  → 글자 속에서 첫 '{' 부터 마지막 '}' 까지만 잘라 내고, 그래도 실패하면 다시 시도합니다.

import re


def parse_json(text):
    """LLM 답변에서 JSON 부분만 찾아 딕셔너리로 바꾼다."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)  # 일부 모델의 '생각 과정' 출력 제거
    start = text.find("{")                 # 첫 번째 여는 중괄호 위치
    end = text.rfind("}")                        # 마지막 닫는 중괄호 위치 (r = 오른쪽부터)
    if start == -1 or end == -1:                 # 못 찾으면 -1
        raise ValueError("JSON을 찾을 수 없습니다: " + text[:60])
    return json.loads(text[start:end + 1])   # 슬라이싱은 끝 번호 '앞'까지라서 +1


def summarize(text, system=SYSTEM_JSON, retries=2):
    """기사를 JSON 4칸으로 요약한다. 실패하면 retries 번까지 다시 시도한다."""
    answer = ""
    for attempt in range(retries + 1):
        answer = ask(text, system=system, temperature=0, json_mode=True)
        try:
            return parse_json(answer)
        except ValueError as e:                  # json.loads 실패도 ValueError의 한 종류
            print(f"⚠️ {attempt + 1}번째 시도 실패: {e}")
    return {"error": "JSON 변환 실패", "raw": answer[:200]}


print("\n===== 도전 2: 안전하게 꺼내기 =====")
broken = '물론입니다! 결과는 다음과 같습니다.\n```json\n{"problem": "재배정 38%"}\n```'
print("꾸밈 글자가 섞인 답 →", parse_json(broken))
print("summarize(A2) →", summarize(ARTICLES[1]["text"]))


# %% [도전 3] 예시(few-shot)로 'AI 도입 형태'까지 분류하기 🟡 ---------------------
#  프롬프트 5요소 중 '예시'를 씁니다. 예시 기사 1개와 모범 답안 1개를 대화처럼 먼저 보여 주면
#  LLM이 형식과 판단 기준을 훨씬 잘 따라 합니다.
#   · 예시 입력  → role "user"
#   · 모범 답안  → role "assistant"  (LLM이 이렇게 답했었다고 보여 주는 것)
#  👉 빈칸 2개를 채우세요.

TYPES = ["업무 자동화", "의사결정 보조", "고객 응대", "예측·탐지"]
KEYS = ["industry", "company", "problem", "solution", "effect", "limit"]

SYSTEM_TYPE = SYSTEM_JSON + f"""
추가로 "ai_type" 키에 AI 도입 형태를 {TYPES} 중 가장 핵심인 하나만 쓰세요."""

EXAMPLE_ARTICLE = (
    "바른택배는 손글씨 송장의 주소를 직원 12명이 눈으로 읽어 입력해 왔다. 하루 3만 장을 처리하느라 "
    "야간 근무가 잦았다. 회사는 AI 문자 인식으로 주소를 자동 입력하도록 바꿨고, 입력 시간이 70% 줄었다. "
    "다만 흘려 쓴 글씨 약 5%는 AI가 읽지 못해 직원이 확인한다."
)
EXAMPLE_ANSWER = json.dumps({
    "industry": "물류", "company": "바른택배",
    "problem": "직원 12명이 하루 3만 장의 손글씨 송장 주소를 직접 입력해 야간 근무가 잦았다.",
    "solution": "AI 문자 인식으로 송장 주소를 자동 입력하도록 바꿨다.",
    "effect": "입력 시간이 70% 줄었다.",
    "limit": "흘려 쓴 글씨 약 5%는 AI가 읽지 못해 직원이 확인해야 한다.",
    "ai_type": "업무 자동화",
}, ensure_ascii=False)                         # ensure_ascii=False : 한글을 그대로 저장


def classify_case(text):
    """예시 1개를 보여 준 뒤 기사를 요약하고 도입 형태까지 분류한다."""
    messages = [
        {"role": "system",    "content": SYSTEM_TYPE},
        {"role": "user",      "content": EXAMPLE_ARTICLE},   # 예시 입력
        {"role": "assistant", "content": EXAMPLE_ANSWER},    # 모범 답안
        {"role": "user",      "content": text},              # 진짜 문제
    ]
    result = {}
    for attempt in range(3):                                 # 최대 3번까지 시도
        try:
            result = parse_json(chat(messages, temperature=0, json_mode=True))
            break                                            # 성공하면 반복 멈추기
        except ValueError as e:
            print(f"⚠️ {attempt + 1}번째 시도 실패: {e}")
    for key in KEYS:
        result.setdefault(key, "정보 없음")                  # 빠진 키는 '정보 없음'으로 채우기
    if result.get("ai_type") not in TYPES:           # 목록에 없는 답이면 표시해 둔다
        result["ai_type"] = "확인 필요"
    return result


print("\n===== 도전 3: few-shot 분류 =====")
for a in ARTICLES[:3]:
    r = classify_case(a["text"])
    print(f"[{a['id']}] {r.get('company')} → {r.get('ai_type')}")

# ✍️ 위 3건의 ai_type 이 내 판단과 같은가요? 다르면 어느 쪽이 더 맞다고 생각하나요?
memo_challenge3 = "A1 업무 자동화로 나왔지만 담당자가 최종 선택하므로 의사결정 보조가 더 맞다고 봄 (예시)"

print("\n🎉 도전 단계 완료! 맨 위 RUN_UNTIL 을 \"심화\" 로 바꾸면 심화 단계까지 실행됩니다.")
if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 기사 6건 일괄 처리 → 표(DataFrame) → CSV 🔴 -------------------------
#  모든 기사를 반복문으로 처리해 하나의 표로 만들고 파일로 저장합니다.
#  encoding="utf-8-sig" 는 엑셀에서 한글이 깨지지 않게 하는 옵션입니다.

import pandas as pd

print("\n===== 심화 1: 일괄 처리 =====")
rows = []
for a in ARTICLES:
    r = classify_case(a["text"])
    r["id"] = a["id"]                            # 원래 기사 정보도 함께 기록
    r["title"] = a["title"]
    rows.append(r)
    print(f"[{a['id']}] 완료")

df = pd.DataFrame(rows)
df = df[["id", "industry", "company", "ai_type", "problem", "solution", "effect", "limit", "title"]]
df.to_csv("day2_cases.csv", index=False, encoding="utf-8-sig")
print(df[["id", "company", "ai_type", "effect"]])
print("→ day2_cases.csv 파일로 저장했습니다.")


# %% [심화 2] 표 분석 — 형태별 개수, '정보 없음' 세기 🔴 ---------------------------
#  '정보 없음'이 많은 기사는 문제·효과·한계를 밝히지 않은 홍보성 기사일 가능성이 큽니다.

print("\n===== 심화 2: 표 분석 =====")
print("도입 형태별 기사 수")
print(df["ai_type"].value_counts())

FIELDS = ["problem", "solution", "effect", "limit"]


def count_missing(row):
    """한 줄(기사 1건)에서 '정보 없음'이 들어간 칸의 수를 센다."""
    return sum("정보 없음" in str(row[f]) for f in FIELDS)


df["정보없음_칸수"] = df.apply(count_missing, axis=1)   # axis=1 : 한 줄씩 함수에 넣기
print("\n'정보 없음'이 많은 순서")
print(df.sort_values("정보없음_칸수", ascending=False)[["id", "company", "정보없음_칸수"]])

# ✍️ '정보 없음'이 가장 많은 기사는? 그 기사를 읽고 '확인할 수 없는 것'을 2가지 적어 보세요.
memo_advanced2 = "A6 하늘길여행 — 어떤 문제를 풀려 했는지, 만족도가 몇 점에서 몇 점이 됐는지 확인할 수 없음 (예시)"


# %% [심화 3] 사례 분석 카드 자동 생성 🔴 -----------------------------------------
#  팀 토의용 '사례 분석 카드' 초안을 마크다운(.md) 파일로 만듭니다.
#  AI가 채운 4칸 아래에, 사람이 직접 채울 칸을 남겨 둡니다.
#  👉 MY_PICKS 에 우리 팀이 고른 기사 번호 2개를 넣으세요.

MY_PICKS = ["A1", "A3"]


def make_card(row):
    return f"""## 사례 분석 카드 — {row['company']} ({row['id']})
- 기사 제목: {row['title']}
- 산업 / 도입 형태: {row['industry']} / {row['ai_type']}

| 칸 | 내용 (AI 초안 → 사람이 원문과 대조해 수정) |
|---|---|
| 문제 | {row['problem']} |
| 해결 | {row['solution']} |
| 효과 | {row['effect']} |
| 한계 | {row['limit']} |

- 이 기사로 확인할 수 없는 것: (직접 작성)
- 효과가 컸던 이유 (팀 의견): (직접 작성)
- AI가 아니어도 해결할 수 있었던 부분: (직접 작성)
"""


print("\n===== 심화 3: 사례 분석 카드 =====")
picked = df[df["id"].isin(MY_PICKS)]
with open("day2_사례분석카드.md", "w", encoding="utf-8") as f:
    f.write("# Day 2 사례 분석 카드 (초안)\n\n")
    for _, row in picked.iterrows():               # 표를 한 줄씩 꺼내기
        f.write(make_card(row) + "\n")
print(f"→ day2_사례분석카드.md 에 카드 {len(picked)}장을 저장했습니다.")
print("\n🎉 심화 단계까지 모두 완료했습니다!")


# =============================================================================
#  ✅ 제출 전 체크리스트 — AI 결과물 검토
#   [ ] 오류     : 요약의 숫자·이름·기간이 원문과 같은가? 지어낸 내용은 없는가?
#   [ ] 편향     : 기사의 홍보 문구를 '사실'처럼 옮겨 적지는 않았나?
#   [ ] 저작권   : 실제 기사를 쓸 때는 출처를 밝히고, 원문을 통째로 옮기지 않았나?
#   [ ] 개인정보 : 실제 이름·연락처가 들어간 글을 입력하지 않았나?
#   [ ] 보안     : API 키가 코드나 실행 결과 파일에 남아 있지 않나?
#
#  📤 제출 방법 (LMS 또는 개발 지원 시스템의 Day 2 과제함)
#   1. 이 파일   → 이름을 Day02_학번_이름.py 로 바꿔서 제출
#   2. day2_실행결과.txt  (마지막으로 실행한 결과가 저장됩니다)
#   3. (심화를 했다면) day2_cases.csv, day2_사례분석카드.md
#   4. 팀 산출물: 사례 분석 카드 2장 (팀별 1부)
#
#  수고했습니다! 내일(Day 3)은 '산업 도메인별 데이터와 AI 특성'을 배우고,
#  pandas로 고객문의 데이터를 분류·시각화합니다. 🚀
# =============================================================================
