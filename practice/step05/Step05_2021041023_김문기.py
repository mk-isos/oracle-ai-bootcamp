# =============================================================================
# Step 05 실습 — AI 인터뷰 역할극 · 5 Why · 문제정의서 v0
# 산업 문제 AI Capstone PBL
#
# 학번: 2021041023
# 이름: 김문기
# 시나리오: 공공 — 새솔구청 '구민의 소리' 민원접수팀
# =============================================================================

# %% [설정] 실행 환경 및 경로 설정

import os
import sys
import re
import json

from pathlib import Path
from getpass import getpass

from dotenv import load_dotenv
from openai import OpenAI, BadRequestError


STEP_DIR = (
    Path(__file__).resolve().parent
    if "__file__" in globals()
    else Path.cwd()
)

if "__file__" not in globals() and STEP_DIR.name != "step05":
    STEP_DIR = STEP_DIR / "practice" / "step05"

DATA_DIR = STEP_DIR / "data"
RESULT_DIR = STEP_DIR / "results"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(STEP_DIR.parent.parent / ".env", encoding="utf-8-sig")
load_dotenv(STEP_DIR.parent / ".env", encoding="utf-8-sig")

RUN_UNTIL = os.environ.get("STEP_RUN_UNTIL", "심화")

if RUN_UNTIL not in {"기본", "도전", "심화"}:
    raise SystemExit("STEP_RUN_UNTIL은 기본, 도전, 심화 중 하나여야 합니다.")

SCENARIO = "public"
FREE_TALK = False

TEAM = "김문기"


# %% [설정] 실행 결과를 화면과 파일에 동시에 저장

class _SaveOutput:
    """print() 결과를 화면과 파일에 동시에 기록한다."""

    def __init__(self, path):
        self.screen = sys.stdout
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        self.screen.write(text)
        self.file.write(text)
        self.file.flush()
        return len(text)

    def flush(self):
        self.screen.flush()
        self.file.flush()


sys.stdout = _SaveOutput(RESULT_DIR / "step05_실행결과.txt")

print("=" * 70)
print("Step05 - AI 문제 정의 방법론 및 실습")
print("학번: 2021041023")
print("이름: 김문기")
print("실행 범위:", RUN_UNTIL)
print("=" * 70)


# %% [0단계] 준비 — 시나리오 파일 확인

SCENARIO_FILES = {
    "public": "step05_scenario_public.md",
    "finance": "step05_scenario_finance.md",
    "factory": "step05_scenario_factory.md",
}

DATA_FILE = DATA_DIR / SCENARIO_FILES[SCENARIO]

if not DATA_FILE.exists():
    print(f"❌ {DATA_FILE.name} 파일이 없습니다.")
    print("data 폴더를 확인하세요.")
    sys.exit(1)

print("\n✅ 시나리오 파일 확인 완료:", DATA_FILE.name)


# %% [1단계] LLM 서버와 연결하기

BASE_URL = os.environ.get(
    "LLM_BASE_URL",
    "https://api.openai.com/v1"
)

MODEL = os.environ.get(
    "LLM_MODEL",
    "gpt-5.4-mini"
)

API_KEY = (
    os.environ.get("LLM_API_KEY")
    or getpass("API 키를 붙여넣고 Enter: ")
)

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)

temperature_supported = True


def call_llm(messages, temperature=0.7):
    """LLM API를 호출하고 응답 문자열을 반환한다."""

    global temperature_supported

    params = {
        "model": MODEL,
        "messages": messages,
    }

    if temperature_supported:
        params["temperature"] = temperature

    try:
        response = client.chat.completions.create(**params)

    except BadRequestError as e:
        # temperature 설정을 지원하지 않는 모델에 대응
        if "temperature" in str(e).lower() and "temperature" in params:
            temperature_supported = False
            params.pop("temperature", None)
            response = client.chat.completions.create(**params)
        else:
            raise

    content = response.choices[0].message.content

    if not content:
        raise ValueError("LLM에서 빈 응답을 반환했습니다.")

    return content.strip()


def ask(prompt, system=None, temperature=0.7):
    """단일 질문을 LLM에 전달하고 답변을 반환한다."""

    messages = []

    if system:
        messages.append({
            "role": "system",
            "content": system
        })

    messages.append({
        "role": "user",
        "content": prompt
    })

    return call_llm(messages, temperature)


print("\n===== 1단계: LLM 연결 =====")
print("사용 모델:", MODEL)
print("✅ 연결 시험:", ask("'준비 완료'라고만 답하세요.", temperature=0))


# %% [2단계] 시나리오 패키지 읽기 — 숫자 단서 찾기

print("\n===== 2단계: 시나리오 읽기 =====")


def read_sections(path):
    """Markdown의 ## 제목을 기준으로 내용을 분리한다."""

    with open(path, encoding="utf-8") as f:
        text = f.read()

    sections = {}

    for block in text.split("\n## ")[1:]:
        title, body = block.split("\n", 1)
        sections[title.strip()] = body.strip()

    return sections


pkg = read_sections(DATA_FILE)

print("섹션 목록:", list(pkg.keys()))

print("\n[회사 소개]")
print(pkg["회사 소개"])

print("\n[인터뷰 상대]")
print(pkg["인터뷰 상대"])

print("\n[인터뷰 기록 속 숫자 단서]")

for line in pkg["인터뷰 기록"].split("\n"):
    if re.search(r"\d", line):
        print("  🔢", line)


# 인터뷰 상대가 원하는 해결책과 실제 문제의 차이

memo_step2 = (
    "정민수 주무관은 AI 챗봇을 통한 민원 자동 답변을 원한다. "
    "그러나 민원 답변에는 담당 부서의 현장 확인이 필요한 경우가 있다. "
    "현재 핵심 문제는 민원 배정 과정에서 약 20%의 재배정이 발생하고, "
    "재배정 1회당 평균 1.8일의 처리 지연이 발생한다는 점이다. "
    "따라서 민원 배정 정확도와 업무 효율성을 개선하는 방향을 우선 검토해야 한다."
)

print("\n[2단계 분석 메모]")
print(memo_step2)


# %% [3단계] 역할극 인터뷰 — LLM에게 담당자 역할 맡기기

print("\n===== 3단계: 역할극 인터뷰 =====")

PERSONA_SYSTEM = f"""
당신은 지금부터 아래 인물을 연기합니다.
대학생 인터뷰어의 질문에 해당 인물의 입장에서 답하세요.

[인물]
{pkg["인터뷰 상대"]}

[일하는 곳]
{pkg["회사 소개"]}

[기존 인터뷰 기록]
{pkg["인터뷰 기록"]}

[알고 있는 사실]
{pkg["알고 있는 사실"]}

[숨은 사실]
{pkg["숨은 사실"]}

규칙:
1. 해당 인물의 말투로 1인칭 구어체를 사용하세요.
2. 답변은 기본적으로 2~4문장 이내로 작성하세요.
3. 자료에 없는 숫자나 사실을 지어내지 마세요.
4. 알 수 없는 내용은 "정확히는 모르겠어요, 확인해 봐야 해요"라고 답하세요.
5. 숨은 사실은 관련 내용을 구체적으로 질문할 때만 공개하세요.
6. 이전 질문과 답변의 맥락을 유지하세요.
7. 한 문장으로 요청하는 경우 한 문장으로만 답하세요.
"""

history = [
    {
        "role": "system",
        "content": PERSONA_SYSTEM
    }
]


def interview(question):
    """이전 대화 기록을 유지하는 멀티턴 인터뷰를 수행한다."""

    history.append({
        "role": "user",
        "content": question
    })

    answer = call_llm(history, temperature=0.5)

    history.append({
        "role": "assistant",
        "content": answer
    })

    return answer


QUESTIONS = [
    "하루 일과를 아침부터 순서대로 이야기해 주세요.",

    "가장 최근에 일이 꼬였던 날은 언제였나요? 무슨 일이 있었나요?",

    "담당자의 경력에 따라 민원 재배정 비율은 어느 정도 차이가 있나요?",

    "업무분장표를 참고해도 담당 부서를 정확하게 판단하기 어려운 이유는 무엇인가요?",

    "과거 민원 내용과 최종 처리 부서에 대한 기록은 어떤 형태로 얼마나 축적되어 있나요?",
]

print("⚠️ 모든 인터뷰 답변은 LLM이 연기하는 가상 인물의 답변입니다.")

for q in QUESTIONS:
    if not q.strip():
        continue

    print("\n🙋 질문:", q)
    print("💬 답변:", interview(q))


# 자유 인터뷰

if FREE_TALK:
    print("\n[자유 인터뷰]")
    print("종료하려면 아무것도 입력하지 않고 Enter를 누르세요.")

    while True:
        try:
            q = input("🙋 질문: ").strip()

        except EOFError:
            break

        if not q:
            break

        print("💬 답변:", interview(q))


# 일반 인터뷰 질문 기록 보관
# 이후 5 Why 질문은 질문 품질 평가 대상에서 제외한다.

my_questions = [
    m["content"]
    for m in history[1:]
    if m["role"] == "user"
]


# 인터뷰 기록 저장

with open(
    RESULT_DIR / "step05_인터뷰기록.md",
    "w",
    encoding="utf-8"
) as f:

    f.write("# 역할극 인터뷰 기록\n\n")
    f.write(f"- 작성자: {TEAM}\n")
    f.write(f"- 시나리오: {DATA_FILE.name}\n")
    f.write("- 수업용 가상 인물 인터뷰이며 실제 조사 결과가 아님\n\n")

    for m in history[1:]:

        who = (
            "🙋 인터뷰어"
            if m["role"] == "user"
            else "💬 정민수 주무관(가상 인물)"
        )

        f.write(f"**{who}**\n\n")
        f.write(f"{m['content']}\n\n")


print("\n→ step05_인터뷰기록.md 저장 완료")


# 시나리오 근거를 바탕으로 작성한 인터뷰 분석 메모

memo_step3 = (
    "시나리오에 따르면 조직개편 이후 업무분장표가 갱신되지 않아 "
    "담당자의 개인 경험에 의존하는 구조가 형성되어 있다. "
    "신규 담당자의 재배정 비율은 숙련 담당자보다 두 배 높다. "
    "또한 최근 2년간 약 25만 건의 민원 글과 최종 처리 부서 기록이 "
    "축적되어 있어 AI 기반 부서 추천에 활용할 가능성이 있다. "
    "다만 개인정보 처리와 데이터 사용 권한을 사전에 검토해야 한다."
)

print("\n[3단계 분석 메모]")
print(memo_step3)


# %% [4단계] 5 Why — 근본 원인 분석

print("\n===== 4단계: 5 Why =====")

PROBLEM = "민원이 잘못 배정되어 재배정과 처리 지연이 반복된다."

why_chain = [PROBLEM]
current = PROBLEM

unknown_reason = ""

for i in range(5):

    answer = interview(
        f"'{current}' — 왜 그런 일이 생기나요? "
        "가장 큰 이유 하나만 한 문장으로 말해 주세요."
    )

    print(f"\nWhy {i + 1}. {current}")
    print(f"  → {answer}")

    if any(
        word in answer
        for word in ["모르겠", "알 수 없", "확인해 봐야"]
    ):
        unknown_reason = answer

        print("  ⚠️ 추가적인 현장 확인이 필요하여 분석을 중단합니다.")
        break

    why_chain.append(answer)
    current = answer


print(f"\n출발 불편: {why_chain[0]}")

if len(why_chain) > 1:
    print(f"가장 깊은 원인(가설): {why_chain[-1]}")
else:
    print("가장 깊은 원인: 추가 조사 필요")


memo_step4 = (
    "담당자의 숙련도 차이는 재배정이 발생하는 원인 중 하나이다. "
    "그러나 조직개편 이후 업무분장표가 갱신되지 않고 "
    "배정 노하우가 개인에게 집중되어 있다는 구조적인 문제도 존재한다. "
    "업무분장표 갱신 책임과 지식 공유 체계가 적절하게 운영되고 있는지는 "
    "추가적인 현장 인터뷰를 통해 검증해야 한다."
)

print("\n[4단계 분석 메모]")
print(memo_step4)


# %% [5단계] 문제정의서 v0 및 AI 적합성 판단

print("\n===== 5단계: 문제정의서 v0 =====")


PROBLEM_DEF = {

    "누가": (
        "새솔구청 민원접수팀의 민원 배정 담당자 2명"
    ),

    "어떤 상황에서": (
        "하루 평균 약 380건의 온라인 민원을 읽고 "
        "32개 담당 부서 중 적절한 부서를 배정하는 과정에서"
    ),

    "무엇 때문에": (
        "다양한 주제가 혼합된 민원과 조직개편 이후 갱신되지 않은 "
        "업무분장표로 인해 담당자의 개인 경험에 의존하여"
    ),

    "얼마나": (
        "전체 민원의 약 20%가 재배정되고, "
        "재배정 1회당 평균 1.8일이 추가로 소요되며, "
        "월평균 약 140건의 민원이 처리기한을 초과한다"
    ),

    "어떻게 측정": (
        "민원 시스템의 재배정 이력 및 처리 기록을 활용하여 "
        "도입 전후 각 1개월간 재배정 비율을 20%에서 10% 이하로, "
        "월 처리기한 초과 건수를 140건에서 70건 이하로 "
        "줄이는 것을 목표로 한다"
    ),
}


# 현재 업무 흐름

AS_IS = (
    "민원 접수 → 담당자 수작업 검토 → 업무분장표 및 개인 경험 기반 배정 "
    "→ 담당 부서 확인 → 오배정 시 반송 및 재배정 → 민원 처리"
)


# 개선 목표 업무 흐름

TO_BE = (
    "최신 업무분장표 관리 → 민원 접수 → AI 기반 민원 내용 분석 "
    "→ 담당 부서 후보 3개 및 추천 근거 제공 "
    "→ 담당자 검토 및 최종 확정 → 민원 처리 "
    "→ 배정 결과 및 재배정 이력 축적"
)


# AI 적합성 판단

AI_FIT = [

    (
        "반복적인가?",
        "예",
        "하루 평균 약 380건의 민원 배정 업무가 반복적으로 발생한다."
    ),

    (
        "데이터가 있는가?",
        "예",
        "최근 2년간 약 25만 건의 민원 글과 최종 처리 부서 기록이 존재한다. "
        "개인정보 처리 및 데이터 사용 권한 확인이 필요하다."
    ),

    (
        "규칙(if문·엑셀)만으로는 안 되는가?",
        "예",
        "여러 주제가 혼합된 비정형 민원은 단순 키워드 규칙으로 "
        "문맥과 담당 업무를 구분하기 어렵다. 규칙 기반 방식과 비교 검증한다."
    ),

    (
        "틀려도 감당 가능한가? (사람 확인 포함)",
        "예",
        "AI는 후보 부서와 추천 근거만 제공하고 담당자가 최종 배정을 결정한다. "
        "담당자는 추천을 거부하거나 수정할 수 있다."
    ),

    (
        "효과를 숫자로 측정할 수 있는가?",
        "예",
        "재배정 비율, 처리기한 초과 건수, 부서 추천 정확도 등을 측정할 수 있다."
    ),
]


# (1) 빠진 항목 및 숫자 확인

empty = [
    k for k, v in PROBLEM_DEF.items()
    if not v.strip()
]

if empty:
    print("⚠️ 아직 비어 있는 칸:", ", ".join(empty))

if not re.search(r"\d", PROBLEM_DEF["얼마나"]):
    print("⚠️ '얼마나'에 숫자가 없습니다.")


# (2) 문제 진술

statement = (
    f"{PROBLEM_DEF['누가']}은 "
    f"{PROBLEM_DEF['어떤 상황에서']} "
    f"{PROBLEM_DEF['무엇 때문에']} "
    f"정확한 민원 배정에 어려움을 겪고 있다. "
    f"현재 {PROBLEM_DEF['얼마나']}. "
    f"{PROBLEM_DEF['어떻게 측정']}."
)

print("\n📌 문제 진술")
print(statement)


# (3) AI 적합성 판정

yes = sum(
    1 for q, ans, why in AI_FIT
    if ans == "예"
)

# Q3 규칙 대체 가능성 및 Q4 오류 감당 가능성을 우선 확인

if AI_FIT[3][1] == "아니오":
    verdict = "오류 위험을 감당할 수 있도록 검토 및 복구 절차 설계 필요"

elif AI_FIT[2][1] == "아니오":
    verdict = "규칙 기반 방법을 우선 검토"

elif yes == 5:
    verdict = "AI 후보로 적합 — 해결 설계 및 검증 단계 진행 가능"

elif yes >= 3:
    verdict = "조건부 적합 — 아니오 및 모름 항목 보완 필요"

else:
    verdict = "규칙 및 업무 프로세스 개선 우선 검토"


print(f"\n🤖 AI 적합성: 5문항 중 '예' {yes}개")
print("판정:", verdict)

for question, answer, reason in AI_FIT:
    print(f"\n[{question}] {answer}")
    print("근거:", reason)


# (4) 문제정의서 Markdown 작성

lines = [
    f"# 문제정의서 v0 — {TEAM}",
    "",
    "- 학번: 2021041023",
    f"- 시나리오: {DATA_FILE.name}",
    "- 대상 기관: 새솔구청 민원접수팀",
    "- 데이터 출처: 수업용 가상 시나리오",
    "- 목표값은 제안 수치이며 실제 개선 성과는 측정하지 않음",
    "",
    "## 1. 문제 정의 (5요소)",
    "",
    "| 요소 | 내용 |",
    "|---|---|",
]

lines += [
    f"| {k} | {v} |"
    for k, v in PROBLEM_DEF.items()
]

lines += [
    "",
    "## 2. 문제 진술",
    "",
    statement,
    "",
    "## 3. 근거 및 5 Why 분석",
    "",
    "※ LLM 역할극에 기반한 원인 가설이며 실제 검증이 필요함",
    "",
    f"- 출발 불편: {why_chain[0]}",
]

lines += [
    f"- Why {i}: {w}"
    for i, w in enumerate(why_chain[1:], start=1)
]

if unknown_reason:
    lines.append(f"- 추가 확인 필요: {unknown_reason}")

lines += [
    "",
    "## 4. As-Is → To-Be",
    "",
    f"- As-Is: {AS_IS}",
    f"- To-Be: {TO_BE}",
    "",
    "## 5. AI 적합성 판단",
    "",
    "| 질문 | 답 | 근거 |",
    "|---|---|---|",
]

lines += [
    f"| {q} | {a} | {w} |"
    for q, a, w in AI_FIT
]

lines += [
    "",
    f"**판정: '예' {yes}개 → {verdict}**",
    "",
    "## 6. 아직 모르는 것 (다음에 확인할 것)",
    "",
    "- 민원 유형별 재배정 비율과 주요 오배정 원인",
    "- 과거 최종 처리 부서 데이터의 정답 라벨 신뢰성",
    "- 개인정보 제거 및 데이터 활용 권한 확보 가능성",
    "- 최신 업무분장표 적용만으로 개선되는 효과",
    "- 규칙 기반 분류와 AI 기반 추천의 성능 차이",
    "- 제안한 목표값의 현실적인 달성 가능성",
    "- 접수일 및 법정 처리기한 정보의 확보 여부",
    "",
    "## 7. 핵심 성과 지표(KPI)",
    "",
    "| 측정 지표 | 현재 기준값 | 제안 목표값 |",
    "|---|---|---|",
    "| 민원 재배정 비율 | 약 20% | 10% 이하 |",
    "| 월 처리기한 초과 건수 | 약 140건 | 70건 이하 |",
    "| 담당 부서 Top-3 추천 정확도 | 미측정 | 90% 이상 |",
    "",
    "### 측정 방법",
    "",
    "- 재배정 비율 = 1회 이상 재배정된 민원 수 / 전체 접수 민원 수 × 100",
    "- 처리기한 초과 건수 = 처리 완료일이 해당 민원의 처리기한을 넘긴 건수",
    "- Top-3 정확도 = 추천 후보 3개 안에 정답 부서가 포함된 건수 / 평가 건수 × 100",
    "- 실제 도입 전후 각 1개월을 동일한 기준으로 비교한다.",
    "- Top-3 정확도는 학습에 사용하지 않은 별도 평가 데이터로 측정한다.",
    "- 재배정 감소가 처리기한 초과 감소로 이어지는지는 별도 검증한다.",
    "",
]

doc = "\n".join(lines)

with open(
    RESULT_DIR / "step05_문제정의서_v0.md",
    "w",
    encoding="utf-8"
) as f:
    f.write(doc)

print("\n→ step05_문제정의서_v0.md 저장 완료")
print("\n🎉 기본 단계 완료!")

if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] LLM 검토관 — 문제정의서 피드백 받기

print("\n===== 도전 1: LLM 검토관 피드백 =====")

REVIEW_SYSTEM = """
당신은 AI 프로젝트 문제정의서를 검토하는 깐깐한 멘토입니다.

아래 5요소를 하나씩 보고 각 요소에 대해
'좋음' 또는 '보완'으로 판정하고 한 줄 조언을 작성하세요.

- 누가: 실제 사람과 역할이 구체적인가?
- 어떤 상황에서: 언제 어디서 생기는 일인지 그려지는가?
- 무엇 때문에: 증상이 아니라 원인을 설명하고 있는가?
- 얼마나: 정량적인 숫자와 근거가 있는가?
- 어떻게 측정: 지표, 기준값, 목표값, 측정 방법이 있는가?

추가 검토 사항:
1. 목표값에 충분한 근거가 있는지 확인하세요.
2. 검증되지 않은 가설을 사실처럼 주장하는지 확인하세요.
3. AI 적용의 필요성이 충분한지 확인하세요.
4. 측정 방법이 실제로 실행 가능한지 확인하세요.

출력 형식:
요소 | 판정 | 조언

5개 요소를 각각 한 줄로 작성하고,
마지막 줄에 '가장 먼저 고칠 것'을 작성하세요.
"""

feedback = ask(
    doc,
    system=REVIEW_SYSTEM,
    temperature=0
)

print(feedback)


# 실제 검토 결과를 바탕으로 동의 및 재검토 의견 초안 생성

memo_challenge1 = ask(
    f"""
    다음 문제정의서와 검토관의 피드백을 비교하세요.

    [문제정의서]
    {doc}

    [검토관 피드백]
    {feedback}

    아래 형식으로 검토 의견 초안을 작성하세요.

    1. 동의하는 의견 한 가지와 그 이유
    2. 동의하기 어렵거나 추가 검토가 필요한 의견 한 가지와 그 이유
    3. 다음 개선 방향

    피드백에 없는 주장을 검토관이 언급한 것처럼 작성하지 마세요.
    명확한 반대 의견이 없다면 추가 검토가 필요한 부분을 설명하세요.
    """,
    system="당신은 문제정의서를 검토하는 AI 프로젝트 분석가입니다.",
    temperature=0
)

print("\n[도전 1 검토 의견 초안 - 본인 확인 필요]")
print(memo_challenge1)


# %% [도전 2] 문제 나무 초안 만들기 — JSON으로 받기

print("\n===== 도전 2: 문제 나무 =====")

TREE_SYSTEM = """
인터뷰 기록을 읽고 문제 나무를 만드세요.

반드시 아래 JSON 형식으로만 답하세요.
Markdown 코드 블록과 추가 설명은 작성하지 마세요.

{
    "핵심 문제": "한 문장",
    "원인": ["원인1", "원인2", "원인3"],
    "결과": ["결과1", "결과2"]
}

규칙:
1. 원인과 결과는 인터뷰 및 시나리오 기록에 근거해 작성합니다.
2. 제공된 자료에 없는 숫자는 생성하지 않습니다.
3. 핵심 문제는 해결책을 포함하지 않습니다.
4. 원인은 3개, 결과는 2개 작성합니다.
5. 확인되지 않은 원인은 가설임을 표시합니다.
"""

talk = "\n".join(
    f"{m['role']}: {m['content']}"
    for m in history[1:]
)

tree_prompt = (
    pkg["인터뷰 기록"]
    + "\n"
    + pkg["알고 있는 사실"]
    + "\n"
    + talk
)


def create_problem_tree(prompt, max_retries=3):
    """문제 나무를 생성하고 JSON 구조를 검증한다."""

    for attempt in range(max_retries):

        raw = ask(
            prompt,
            system=TREE_SYSTEM,
            temperature=0
        )

        try:
            start = raw.find("{")
            end = raw.rfind("}")

            if start == -1 or end == -1:
                raise ValueError("JSON 객체를 찾을 수 없습니다.")

            raw = raw[start:end + 1]

            tree = json.loads(raw)

            if not isinstance(tree, dict):
                raise ValueError("JSON 객체 형식이 아닙니다.")

            required_keys = ["핵심 문제", "원인", "결과"]

            if not all(key in tree for key in required_keys):
                raise ValueError("필수 항목이 누락되었습니다.")

            if not isinstance(tree["핵심 문제"], str):
                raise ValueError("핵심 문제 형식이 올바르지 않습니다.")

            for key, size in [("원인", 3), ("결과", 2)]:

                if not isinstance(tree[key], list):
                    raise ValueError(f"{key} 항목이 리스트가 아닙니다.")

                if len(tree[key]) != size:
                    raise ValueError(f"{key} 항목 개수가 올바르지 않습니다.")

                if not all(isinstance(item, str) for item in tree[key]):
                    raise ValueError(f"{key} 항목의 자료형이 잘못되었습니다.")

            return tree

        except (json.JSONDecodeError, ValueError) as e:

            print(f"⚠️ JSON 처리 오류 ({attempt + 1}/{max_retries}): {e}")

    raise ValueError("문제 나무 JSON 생성에 실패했습니다.")


tree = create_problem_tree(tree_prompt)


print("\n🍃 결과(가지)")

for effect in tree["결과"]:
    print("   └", effect)

print("\n🌳 핵심 문제(줄기):", tree["핵심 문제"])

print("\n🌱 원인(뿌리)")

for cause in tree["원인"]:
    print("   └", cause)


# 문제 나무 저장

with open(
    RESULT_DIR / "step05_문제나무.md",
    "w",
    encoding="utf-8"
) as f:

    f.write("# 문제 나무 초안\n\n")
    f.write("※ LLM이 작성한 가설이며 추가 검증이 필요함\n\n")

    f.write("## 결과 (가지)\n\n")

    for effect in tree["결과"]:
        f.write(f"- {effect}\n")

    f.write("\n## 핵심 문제 (줄기)\n\n")
    f.write(f"- {tree['핵심 문제']}\n")

    f.write("\n## 원인 (뿌리)\n\n")

    for cause in tree["원인"]:
        f.write(f"- {cause}\n")


print("\n→ step05_문제나무.md 저장 완료")


memo_challenge2 = (
    "복합적인 민원 내용 분석, 유사 민원 검색, 담당 부서 추천에는 "
    "자연어 처리 및 AI 기술을 활용할 수 있다. "
    "업무분장표 갱신, 조직개편 반영, 담당자 지정 및 인수인계 체계 구축은 "
    "업무 프로세스 개선을 통해 해결해야 한다. "
    "최신 업무 기준을 먼저 정비하고 AI 도입에 따른 추가 효과를 검증해야 한다."
)

print("\n[도전 2 분석 메모]")
print(memo_challenge2)

print("\n🎉 도전 단계 완료!")

if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 내 질문 품질 점검 — 열린·닫힌·유도 질문

print("\n===== 심화 1: 질문 품질 점검 =====")

LABELS = ["열린", "닫힌", "유도"]

QTYPE_SYSTEM = """
인터뷰 질문을 '열린', '닫힌', '유도' 중 하나로 분류하세요.

열린: 구체적인 경험이나 설명을 이끌어 내는 질문
닫힌: 예 또는 아니오, 제한된 사실 확인으로 답할 수 있는 질문
유도: 이미 답을 정해 두고 상대방의 동의를 구하는 질문

반드시 '열린', '닫힌', '유도' 중 하나만 출력하세요.
"""

counts = {
    label: 0
    for label in LABELS
}

counts["미분류"] = 0

question_results = []

for q in my_questions:

    label = ask(
        q,
        system=QTYPE_SYSTEM,
        temperature=0
    ).strip()

    label = label.strip("'\"` .")

    if label not in LABELS:
        label = "미분류"

    counts[label] += 1

    question_results.append((q, label))

    print(f"\n[{label}] {q}")


print("\n[질문 유형별 개수]")

for label, count in counts.items():
    print(f"- {label}: {count}개")


total_questions = len(my_questions)

if total_questions > 0:

    open_ratio = counts["열린"] / total_questions * 100

    print(f"\n전체 질문 수: {total_questions}개")
    print(f"열린 질문 비율: {open_ratio:.2f}%")


if counts["유도"] > 0:

    print("\n💡 유도 질문을 열린 질문으로 변경할 필요가 있습니다.")

    for q, label in question_results:

        if label == "유도":

            improved_question = ask(
                q,
                system=(
                    "다음 유도 질문을 중립적인 열린 질문으로 변경하세요. "
                    "수정한 질문 한 문장만 출력하세요."
                ),
                temperature=0
            )

            print("기존 질문:", q)
            print("개선 질문:", improved_question)

else:
    print("\n✅ 유도 질문으로 분류된 질문이 없습니다.")


# %% [심화 2] 두 번째 인물 인터뷰 — 이해관계자 관점 비교

print("\n===== 심화 2: 두 번째 인물과 관점 비교 =====")

SECOND_SYSTEM = f"""
당신은 다음 가상 인물을 연기합니다.

[인물]
{pkg["두 번째 인터뷰 상대"]}

규칙:
1. 해당 인물의 관점에서 1인칭 구어체로 답변합니다.
2. 2~4문장 이내로 대답합니다.
3. 민원인 입장에서 경험할 수 있는 내용만 답변합니다.
4. 구청 내부의 업무분장표, 인력 구성, 데이터 규모 등은 모른다고 답합니다.
5. 제공된 인물 정보에 없는 구체적인 수치나 사건을 만들지 않습니다.
6. 개인적인 의견이나 우려는 가상의 인물 관점에서 자연스럽게 설명합니다.
"""

history2 = [
    {
        "role": "system",
        "content": SECOND_SYSTEM
    }
]


def interview2(question):
    """두 번째 인물과 독립적인 대화 기록으로 인터뷰한다."""

    history2.append({
        "role": "user",
        "content": question
    })

    answer = call_llm(
        history2,
        temperature=0.5
    )

    history2.append({
        "role": "assistant",
        "content": answer
    })

    return answer


SAME_QUESTIONS = [
    "이 일에서 가장 불편한 점은 무엇인가요?",
    "그 불편이 해결되면 무엇이 가장 달라지나요?",
    "AI가 이 일을 돕는다면 가장 걱정되는 점은 무엇인가요?",
]


def markdown_cell(text):
    """Markdown 표가 깨지지 않도록 특수문자와 줄바꿈을 처리한다."""

    return text.replace("|", "\\|").replace("\n", "<br>")


compare = [
    "| 질문 | 정민수 주무관 | 한서윤 민원인 |",
    "|---|---|---|",
]

for q in SAME_QUESTIONS:

    a1 = interview(q)
    a2 = interview2(q)

    print(f"\n🙋 질문: {q}")
    print(f"  👤 정민수 주무관: {a1}")
    print(f"  👤 한서윤 민원인: {a2}")

    compare.append(
        f"| {markdown_cell(q)} "
        f"| {markdown_cell(a1)} "
        f"| {markdown_cell(a2)} |"
    )


memo_advanced2 = (
    "민원 배정 담당자는 업무 부담과 배정 정확성을 중요하게 생각하고, "
    "민원인은 신속한 처리와 진행 상황의 투명성을 중요하게 생각한다. "
    "두 이해관계자는 민원 처리 과정의 비효율성을 서로 다른 관점에서 경험한다. "
    "핵심 사용자는 민원 배정 담당자로 유지하고 민원인을 주요 이해관계자로 정의한다. "
    "향후 민원 진행 상황 안내 기능이 필요한지도 추가적으로 검토할 수 있다."
)


with open(
    RESULT_DIR / "step05_관점비교.md",
    "w",
    encoding="utf-8"
) as f:

    f.write("# 두 인물의 관점 비교\n\n")
    f.write("※ LLM 역할극 기반의 가상 인터뷰 결과\n\n")
    f.write("\n".join(compare))
    f.write("\n\n## 관점 비교 및 분석\n\n")
    f.write(memo_advanced2)
    f.write("\n")


print("\n→ step05_관점비교.md 저장 완료")

print("\n[심화 2 분석 메모]")
print(memo_advanced2)


# %% 실습 회고 및 분석 결과 정리

print("\n" + "=" * 70)
print("Step05 실습 회고 및 분석")
print("=" * 70)

memos = {
    "2단계 - 시나리오 분석": memo_step2,
    "3단계 - 인터뷰 분석": memo_step3,
    "4단계 - 5 Why 분석": memo_step4,
    "도전 1 - 검토관 피드백 분석 초안": memo_challenge1,
    "도전 2 - 문제 나무 분석": memo_challenge2,
    "심화 2 - 이해관계자 관점 비교": memo_advanced2,
}

for title, memo in memos.items():
    print(f"\n[{title}]")
    print(memo)


# %% 최종 실행 결과 확인

print("\n" + "=" * 70)
print("Step05 최종 실행 결과")
print("=" * 70)

print(f"작성자: {TEAM}")
print(f"사용 모델: {MODEL}")
print(f"시나리오: {SCENARIO}")
print(f"인터뷰 질문 수: {len(my_questions)}개")
print(f"5 Why 유효 응답 수: {len(why_chain) - 1}개")
print(f"AI 적합성 평가: {yes}/5")
print(f"AI 적합성 판정: {verdict}")
print(f"질문 유형 분석: {counts}")

print("\n[생성된 결과 파일]")

result_files = [
    "step05_실행결과.txt",
    "step05_인터뷰기록.md",
    "step05_문제정의서_v0.md",
    "step05_문제나무.md",
    "step05_관점비교.md",
]

for filename in result_files:

    file_path = RESULT_DIR / filename

    if file_path.exists():
        print(f"✅ {filename}")
    else:
        print(f"❌ {filename}")

print("\n🏁 기본·도전·심화 단계까지 모두 완료!")
print("=" * 70)

sys.stdout.flush()