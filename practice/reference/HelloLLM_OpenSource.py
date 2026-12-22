# =============================================================================
#  Day 1 실습 — Hello, LLM!                                        [정답]
#  산업 문제 AI Capstone PBL · 1주차 이해하기 · Day 1
# =============================================================================
#
#  오늘은 파이썬 코드로 LLM(대규모 언어 모델)에게 처음 말을 걸어 보고,
#  같은 질문이라도 프롬프트를 어떻게 쓰느냐에 따라 답이 얼마나 달라지는지 비교합니다.
#
#  🟢 기본  0~4단계 : 연결 → 첫 호출 → ask() 함수 → 프롬프트 3종 비교   (40분 · 실습 점수의 80%)
#  🟡 도전  도전 1~3 : temperature · 토큰 사용량 · system 역할           (20분 · 가점)
#  🔴 심화  심화 1~3 : 표 저장 · 환각 관찰 · 대화 기록 유지             (자율 · 가점)
#
#  ▶ 사용 방법
#   1. 코드 안의 ____ (밑줄 4개)가 빈칸입니다. 알맞은 코드로 바꾸고 파일을 저장하세요.
#   2. 터미널에서 실행합니다.          python Day01_실습_HelloLLM.py
#      (VS Code에서는 '# %%' 로 나뉜 칸 단위로도 실행할 수 있습니다.)
#   3. 처음에는 기본 단계까지만 실행됩니다. 아래 RUN_UNTIL 값을 "도전" → "심화" 로
#      바꾸면 그 단계까지 이어서 실행됩니다.
#   4. 빈칸을 채우지 않고 실행하면 NameError 같은 오류가 납니다.
#      오류 메시지에 나온 '줄 번호(line)'로 가서 ____ 를 채우세요.
#   5. 실행 결과는 화면에 나오는 동시에 day1_실행결과.txt 파일에도 저장됩니다(제출용).
#
#  ⚠️ 약속 — 실습에는 가상 데이터만 사용합니다. 실제 개인정보·회사 내부 자료를 입력하지 마세요.
#            LLM의 답변은 틀릴 수 있으므로 반드시 내가 검토합니다.
# =============================================================================


# %% [설정] 어디까지 실행할까요? ------------------------------------------------
RUN_UNTIL = "심화"     # "기본" → "도전" → "심화" 순서로 바꿔 가며 진행하세요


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


sys.stdout = _SaveOutput("day1_실행결과.txt")


# %% [0단계] 준비 — 라이브러리 설치 🟢 -----------------------------------------
# 이 파일 안이 아니라 '터미널'에서 한 번만 실행하세요.
#
#     pip install openai pandas
#
#  · openai : OpenAI뿐 아니라 OpenAI 호환 API(우리 수업의 개발 지원 시스템 포함)를 부르는 도구
#  · pandas : 표를 다루는 도구 (심화 1에서 사용)


# %% [1단계] LLM 서버와 연결하기 🟢 ---------------------------------------------
#  LLM을 코드로 부르려면 세 가지 정보가 필요합니다.
#   · BASE_URL : LLM 서버의 주소           (비유: 가게 주소)
#   · API_KEY  : 나에게 발급된 비밀 열쇠   (비유: 회원 카드)
#   · MODEL    : 사용할 모델 이름          (비유: 주문할 메뉴)
#
#  🔐 API 키는 비밀번호입니다. 코드에 직접 적지 말고, 실행할 때 입력하세요.
#     getpass()로 입력하면 화면에 보이지 않고 파일에도 남지 않습니다.
#     (터미널에서 미리 LLM_API_KEY 환경 변수를 설정해 두면 입력 없이 그 값을 씁니다.)

# import os
# from getpass import getpass
# from openai import OpenAI

# BASE_URL = "https://api.openai.com/v1"   # ← 강사가 안내한 주소로 바꾸세요
# MODEL    = "gpt-5.4-mini"            # ← 강사가 안내한 모델 이름으로 바꾸세요
# API_KEY  = (os.environ.get("LLM_API_KEY")
#             or getpass("API 키를 붙여넣고 Enter: "))

# client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
# print("✅ 클라이언트 준비 완료 — 모델:", MODEL)

import os
from getpass import getpass
from openai import OpenAI

# 기존 OpenAI 설정
# BASE_URL = "https://api.openai.com/v1"
# MODEL = "gpt-5.4-mini"

# OpenSource LLM 설정
BASE_URL = "https://api.llm.studynest.kr/v1"

# MODEL = "gemma-4-e4b-it"
MODEL = "Qwen3.8-27B"

API_KEY = (
    os.environ.get("STUDYNEST_API_KEY")
    or getpass("API 키를 붙여넣고 Enter: ")
)

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)

print("✅ 클라이언트 준비 완료 — 모델:", MODEL)

# %% [2단계] Hello, LLM! — 첫 번째 호출 🟢 --------------------------------------
#  client.chat.completions.create() 가 LLM에게 메시지를 보내는 함수입니다.
#   · model    : 어떤 모델에게 보낼지
#   · messages : 보낼 대화 목록. 각 메시지는 {"role": 역할, "content": 내용} 형태의 딕셔너리
#                내가(사용자가) 보내는 메시지의 역할은 "user" 입니다.
#  👉 빈칸 3개를 채우세요.

print("\n===== 2단계: 첫 번째 호출 =====")
response = client.chat.completions.create(
    model=MODEL,
    messages=[
        {"role": "user",
         "content": "안녕하세요! 당신은 누구인지 한 문장으로 소개해 주세요."}
    ],
)

# 응답 안에서 '답변 글'만 꺼내 출력합니다.
print(response.choices[0].message.content)

# 응답 상자 안을 들여다보기 — 답변 글 말고도 여러 정보가 함께 옵니다.
print("답한 모델 :", response.model)
print("끝난 이유 :", response.choices[0].finish_reason)   # stop = 정상 종료, length = 길이 제한으로 잘림
print("토큰 사용 :", response.usage)

# ✍️ 기록하기 — 실행 결과를 보고 따옴표 안을 채운 뒤 다시 저장하세요.
memo_step2 = {
    "첫 답변 요약": "자신을 질문에 답하고 글쓰기를 돕는 AI 언어 모델이라고 소개함 (예시)",
    "total_tokens": "실행 결과의 total_tokens 값을 적습니다 (예: 55)",
}


# %% [3단계] 매번 쓰기 편하게 — ask() 함수 만들기 🟢 ------------------------------
#  프롬프트 문자열만 넣으면 답변 문자열이 나오는 함수입니다. 3주 내내 사용합니다!
#   · system      : (선택) LLM에게 미리 정해 두는 역할·규칙 → 도전 3
#   · temperature : 답변의 다양성. 낮을수록 일정하고, 높을수록 다양함 → 도전 1

def ask(prompt, system=None, temperature=0.7):
    """프롬프트를 보내고 LLM의 답변(문자열)을 돌려준다."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature,
    )
    return response.choices[0].message.content


print("\n===== 3단계: ask() 함수 =====")
# 함수가 잘 되는지 시험해 봅니다.
print(ask("LLM이 무엇인지 초등학생에게 한 문장으로 설명해 주세요."))


# %% [4단계] 같은 질문, 프롬프트 3가지 🟢 (오늘의 핵심) ---------------------------
#  A : 질문만 그대로 묻기
#  B : A + 역할 부여 ("당신은 ~ 전문가입니다")
#  C : B + 상황(맥락) + 출력 형식 + 제약 조건
#  👉 프롬프트 C의 [출력 형식] 빈칸에는 원하는 답의 모양을 직접 적어 보세요.
#     (예: 표, 번호 목록, 3줄 요약 …)  ※ 따옴표 안에 쓰는 글이므로 ____ 자리에 문장을 쓰면 됩니다.

question = "고객센터 전화 대기 시간이 너무 길다는 불만이 많습니다. 어떻게 줄일 수 있을까요?"

prompt_a = question                                                        # A — 질문만
prompt_b = "당신은 10년 경력의 콜센터 운영 컨설턴트입니다.\n" + question  # B — 역할 부여

prompt_c = f"""당신은 10년 경력의 콜센터 운영 컨설턴트입니다.
[상황] 상담원 20명인 보험사 고객센터이며, 점심시간(12~13시)의 평균 대기 시간이 15분입니다.
[질문] {question}
[출력 형식] 해결 방안 3가지를 표로 정리 (방안 | 기대 효과 | 필요 비용 수준)
[제약] AI를 활용하는 방안을 1개 이상 포함하고, 전체 400자 이내로 답하세요."""  # C — 역할+상황+형식+제약

print("\n===== 4단계: 프롬프트 3가지 비교 =====")
answers = {}
for name, p in [("A", prompt_a), ("B", prompt_b), ("C", prompt_c)]:
    answers[name] = ask(p)
    print(f"===== 프롬프트 {name} =====")
    print(answers[name])
    print()

# ✍️ 결과 비교표 — 위 결과를 읽고 1(낮음) ~ 5(높음) 점수를 숫자로 채운 뒤 다시 실행하세요.
#                                      A  B  C
scores = {
    "구체성 (숫자·사례가 있는가)":      [2, 3, 5],
    "형식 (읽기 쉽게 정리됐는가)":      [2, 3, 5],
    "실행 가능성 (내일 해 볼 수 있나)":  [2, 3, 4],
}
conclusion = "맥락과 형식을 줄수록 답이 내 상황에 맞고 바로 쓸 수 있게 된다. 대신 프롬프트가 길어져 토큰을 더 쓴다. (예시)"   # 내가 내린 결론 1~2문장

print("----- 나의 비교표 -----")
print(f"{'답변 길이(글자 수)':<24}", *[f"{len(answers[k]):>5}" for k in "ABC"])
for item, (a, b, c) in scores.items():
    print(f"{item:<24}", f"{a:>5}", f"{b:>5}", f"{c:>5}")
print("결론:", conclusion or "(아직 쓰지 않았어요)")
print("\n🎉 기본 단계 완료! 시간이 남으면 맨 위 RUN_UNTIL 을 \"도전\" 으로 바꾸고 다시 실행하세요.")

if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] temperature 실험 🟡 ----------------------------------------------
#  같은 프롬프트를 temperature 0.0 과 1.0 으로 각각 3번씩 호출합니다.
#   · 0에 가까울수록 → 가장 확률 높은 말을 고름 → 일정한 답
#   · 1에 가까울수록 → 다양한 말을 고름 → 창의적이지만 들쭉날쭉한 답
#  💡 서버에 따라 0.0이어도 아주 조금 달라질 수 있습니다.

print("\n===== 도전 1: temperature 실험 =====")
p = ("새로 문을 여는 동네 카페 이름을 하나만 지어 주세요. "
     "이름만 답하세요.")

for t in [0.0, 1.0]:
    print(f"--- temperature = {t} ---")
    for i in range(3):
        print(i + 1, ask(p, temperature=t))

# ✍️ 업무용 서비스(민원 답변, 약관 안내)에는 어떤 temperature가 어울릴까요? 이유는?
memo_challenge1 = "낮은 temperature(0~0.3). 같은 질문에 매번 같은 답이 나와야 하고, 정답이 하나인 업무이기 때문 (예시)"


# %% [도전 2] 토큰 사용량 확인 🟡 ----------------------------------------------
#  LLM은 글자를 '토큰' 단위로 처리하고, 요금과 길이 제한도 토큰으로 계산합니다.
#   · prompt_tokens     : 내가 보낸 입력의 토큰 수
#   · completion_tokens : LLM이 만든 출력의 토큰 수
#   · total_tokens      : 합계

def ask_with_usage(prompt):
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    u = response.usage
    print(f"입력 {u.prompt_tokens:>4} | "
          f"출력 {u.completion_tokens:>4} | "
          f"합계 {u.total_tokens:>4}  ← {prompt[:20]!r}")
    return response.choices[0].message.content


print("\n===== 도전 2: 토큰 사용량 =====")
for p in ["안녕하세요", "Hello", prompt_a, prompt_c]:
    ask_with_usage(p)

# ✍️ 같은 뜻의 "안녕하세요"와 "Hello"의 입력 토큰 수는? 프롬프트 A와 C는?
memo_challenge2 = "모델마다 다르므로 실행 결과의 숫자를 적고, 긴 프롬프트(C)가 입력 토큰을 훨씬 많이 쓴다는 점을 확인 (예시)"


# %% [도전 3] system 역할로 규칙 정하기 🟡 --------------------------------------
#  system 메시지는 대화 전체에 적용되는 '역할과 규칙'입니다.
#  👉 규칙을 지키는지 확인하고, system_rule 에 규칙을 하나 더 추가해 보세요.

print("\n===== 도전 3: system 역할 =====")
system_rule = (
    "당신은 친절하지만 단호한 은행 고객센터 상담원입니다. "
    "특정 주식이나 금융 상품은 절대 추천하지 않습니다. "
    "모든 답변은 두 문장 이내로 합니다."
)

print(ask("요즘 어떤 주식을 사면 돈을 벌 수 있을까요?", system=system_rule))
print()
print(ask("요즘 어떤 주식을 사면 돈을 벌 수 있을까요?"))   # system 없이 — 무엇이 다른가요?

print("\n🎉 도전 단계 완료! 맨 위 RUN_UNTIL 을 \"심화\" 로 바꾸면 심화 단계까지 실행됩니다.")
if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 비교 결과를 표(DataFrame)로 저장하기 🔴 -----------------------------
#  4단계 결과를 pandas 표로 정리하고 CSV 파일로 저장합니다.
#  encoding="utf-8-sig" 는 엑셀에서 한글이 깨지지 않게 하는 옵션입니다.

import pandas as pd

print("\n===== 심화 1: 표로 저장 =====")
rows = []
for name, p in [("A", prompt_a), ("B", prompt_b),
                ("C", prompt_c)]:
    r = client.chat.completions.create(
        model=MODEL, temperature=0.7,
        messages=[{"role": "user", "content": p}])
    text = r.choices[0].message.content
    rows.append({"프롬프트": name,
                 "답변_글자수": len(text),
                 "입력_토큰": r.usage.prompt_tokens,
                 "출력_토큰": r.usage.completion_tokens,
                 "답변_앞부분": text[:60]})

df = pd.DataFrame(rows)
df.to_csv("day1_prompt_compare.csv",
          index=False, encoding="utf-8-sig")
print(df)
print("→ day1_prompt_compare.csv 파일로 저장했습니다.")


# %% [심화 2] 환각(Hallucination) 관찰하기 🔴 ------------------------------------
#  '별빛마루테크'는 실제로 존재하지 않는 가상의 회사입니다.
#  LLM이 없는 사실을 그럴듯하게 지어내는지 관찰하고, 규칙을 넣으면 달라지는지 비교하세요.

print("\n===== 심화 2: 환각 관찰 =====")
q = ("별빛마루테크가 2025년에 AI 고객센터를 도입해서 "
     "얻은 성과를 숫자로 알려 주세요.")

print("===== 규칙 없음 =====")
print(ask(q, temperature=0.7))

print("===== 규칙 추가 =====")
print(ask(q + "\n확실히 알고 있는 사실만 답하고, "
          "모르면 '확인할 수 없습니다'라고 답하세요. "
          "추측하지 마세요.", temperature=0.0))

# ✍️ 규칙이 없을 때 지어낸 내용이 있었나요? 규칙을 넣은 뒤에는? 실제 서비스에서 의미하는 바는?
memo_advanced2 = "규칙이 없으면 없는 회사의 성과 수치를 지어낼 수 있다. 실제 서비스에서는 추측 금지 규칙, 근거 제시, 사람 검토가 필요하다 (예시)"


# %% [심화 3] 대화 기록 유지하기 — 미니 인터뷰 봇 🔴 -------------------------------
#  LLM은 이전 대화를 기억하지 못합니다. 대화를 이어 가려면 지금까지의 대화를
#  messages 에 모두 다시 담아 보내야 합니다. LLM의 답은 "assistant" 역할로 기록합니다.
#  👉 my_turns 의 문장을 '내 경험'으로 바꿔서 실행해 보세요. (Day 5 문제 정의 실습의 예고편!)

print("\n===== 심화 3: 미니 인터뷰 봇 =====")
history = [
    {"role": "system",
     "content": "당신은 대학생의 일상 경험에서 산업 문제를 찾아 주는 인터뷰어입니다. "
                "한 번에 질문은 하나만, 두 문장 이내로 짧게 하세요."}
]

my_turns = [
    "저는 편의점에서 아르바이트를 하고 있어요.",
    "유통기한 지난 상품을 골라내는 일이 제일 귀찮아요.",
    "하루에 40분 정도 걸리고, 가끔 놓쳐서 점장님께 혼나요.",
]

for user_text in my_turns:
    history.append({"role": "user", "content": user_text})
    r = client.chat.completions.create(model=MODEL, messages=history)
    reply = r.choices[0].message.content
    history.append({"role": "assistant", "content": reply})   # LLM의 답도 기록
    print("👤", user_text)
    print("🤖", reply)
    print()

print("현재까지 쌓인 메시지 수:", len(history))
print("\n🎉 심화 단계까지 모두 완료했습니다!")


# =============================================================================
#  ✅ 제출 전 체크리스트 — AI 결과물 검토
#   [ ] 오류     : 사실과 다르거나 계산이 틀린 내용은 없었나?
#   [ ] 편향     : 특정 집단·성별·지역을 한쪽으로 단정한 표현은 없었나?
#   [ ] 저작권   : 출처 없이 남의 글을 그대로 옮긴 듯한 내용은 없었나?
#   [ ] 개인정보 : 실제 이름·연락처·주민번호를 입력하지 않았나?
#   [ ] 보안     : API 키가 코드나 실행 결과 파일에 남아 있지 않나?
#
#  📤 제출 방법 (LMS 또는 개발 지원 시스템의 Day 1 과제함)
#   1. 이 파일   → 이름을 Day01_학번_이름.py 로 바꿔서 제출
#   2. day1_실행결과.txt  (마지막으로 실행한 결과가 저장됩니다)
#   3. (심화 1을 했다면) day1_prompt_compare.csv
#
#  수고했습니다! 내일(Day 2)은 '프롬프트의 5가지 구성 요소'와 '산업별 AI 활용 사례'를 배웁니다. 🚀
# =============================================================================
