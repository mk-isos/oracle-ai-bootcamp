
# =============================================================================
# Step 03 - 고객 문의 데이터 분석 및 LLM 자동 분류
# 산업 문제 AI Capstone PBL
# 학번: 2021041023
# 이름: 김문기
# 실습일: 2026.12.28 (DAY 5)
# =============================================================================

# %% [설정]
RUN_UNTIL = "심화"  # 기본 / 도전 / 심화
SAMPLE_SIZE = 30

import sys
import os
import time
from pathlib import Path
from getpass import getpass

import pandas as pd
from openai import OpenAI

# 파일 경로 설정
BASE_DIR = Path(__file__).resolve().parent
RESULT_DIR = BASE_DIR / "results"
RESULT_DIR.mkdir(exist_ok=True)

# DATA_FILE = BASE_DIR / "step03_inquiries.csv"
DATA_FILE = BASE_DIR / "data" / "step03_inquiries.csv"

# %% 실행 결과를 화면과 파일에 동시에 저장
class _SaveOutput:
    def __init__(self, path):
        self.screen = sys.stdout
        self.file = open(path, "w", encoding="utf-8")

    def write(self, text):
        self.screen.write(text)
        self.file.write(text)
        self.file.flush()

    def flush(self):
        self.screen.flush()
        self.file.flush()


sys.stdout = _SaveOutput(
    RESULT_DIR / "step03_실행결과.txt"
)


# %% [0단계] 데이터 파일 확인
print("===== 0단계: 실습 준비 =====")

if not DATA_FILE.exists():
    print(f"❌ {DATA_FILE} 파일이 없습니다.")
    sys.exit(1)

print("✅ 데이터 파일 확인 완료:", DATA_FILE.name)


# %% [1단계] LLM 서버 연결
print("\n===== 1단계: LLM 연결 =====")

BASE_URL = "https://api.openai.com/v1"
MODEL = "gpt-5.4-mini"

API_KEY = (
    os.environ.get("LLM_API_KEY")
    or getpass("API 키를 붙여넣고 Enter: ")
).strip()

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)


def ask(prompt, system=None, temperature=0.7):
    """LLM에 프롬프트를 전달하고 답변을 반환한다."""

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

    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=temperature
    )

    return response.choices[0].message.content


print(
    "✅ 연결 시험:",
    ask("'준비 완료'라고만 답하세요.", temperature=0)
)


# %% [2단계] 데이터 살펴보기
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 80)

print("\n===== 2단계: 데이터 살펴보기 =====")

df = pd.read_csv(DATA_FILE)

print("① 앞 5행 미리보기")
print(df.head())

print("\n② 표의 크기 (행 수, 열 수):", df.shape)

print("③ 열 이름:", list(df.columns))

print("\n④ 채널별 문의 건수 (비어 있는 값 포함)")
print(df["channel"].value_counts(dropna=False))

print("\n⑤ 비어 있는 칸 개수 (열별)")
print(df.isnull().sum())

print("\n⑥ 문의 글 길이(글자 수) 요약")
df["length"] = df["text"].str.len()
print(df["length"].describe().round(1))

print("\n⑦ 날짜별 문의 건수 (앞 5일)")
print(
    df["date"]
    .value_counts()
    .sort_index()
    .head()
)

# 데이터 분석 결과 기록
memo_step2 = {
    "전체 문의 건수": len(df),
    "가장 많은 채널": df["channel"].value_counts().idxmax(),
    "비어 있는 칸이 있었던 열": (
        df.columns[df.isnull().any()].tolist()
    )
}

print("\n[데이터 분석 요약]")
for key, value in memo_step2.items():
    print(f"- {key}: {value}")


# %% [3단계] LLM 고객 문의 자동 분류
CATEGORIES = [
    "결제",
    "배송",
    "환불",
    "회원정보",
    "기타"
]

SYSTEM_PROMPT = f"""
당신은 온라인 쇼핑몰 고객센터의 문의 분류 담당자입니다.

고객 문의를 읽고 다음 중 하나로만 분류하세요:
{CATEGORIES}

- 결제: 결제 오류, 이중 결제, 쿠폰·적립금, 영수증
- 배송: 배송 지연, 송장 조회, 미수령, 배송지 변경
- 환불: 반품, 주문 취소, 환불 지연·금액
- 회원정보: 로그인, 비밀번호, 회원 등급, 탈퇴
- 기타: 위에 해당하지 않는 문의

분류 이름 한 단어만 답하세요.
"""


def classify(text):
    """고객 문의를 5개 유형 중 하나로 분류한다."""

    answer = ask(
        text,
        system=SYSTEM_PROMPT,
        temperature=0
    )

    return answer.strip()


print("\n===== 3단계: LLM 분류 =====")

sample = df.head(SAMPLE_SIZE).copy()

results = []
start = time.time()

for i, text in enumerate(sample["text"], start=1):

    category = classify(text)
    results.append(category)

    print(
        f"[{i:>2}/{len(sample)}] "
        f"{category:<6} ← {text[:28]}"
    )

elapsed = time.time() - start

sample["category"] = results

print(
    f"\n⏱ {len(sample)}건 분류에 "
    f"{elapsed:.1f}초 걸렸습니다."
)

print(
    f"300건 처리 예상 시간: "
    f"{elapsed / len(sample) * 300:.0f}초"
)

sample.to_csv(
    RESULT_DIR / "step03_분류결과.csv",
    index=False,
    encoding="utf-8-sig"
)

print("→ step03_분류결과.csv 저장 완료")


# %% [4단계] 문의 유형별 시각화
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import font_manager


def set_korean_font():
    """설치된 한글 폰트를 찾아 설정한다."""

    candidates = [
        "IBM Plex Sans KR",
        "NanumGothic",
        "Malgun Gothic",
        "AppleGothic",
        "Noto Sans CJK KR",
        "Noto Sans KR"
    ]

    installed = {
        f.name
        for f in font_manager.fontManager.ttflist
    }

    for name in candidates:
        if name in installed:
            plt.rcParams["font.family"] = name
            plt.rcParams["axes.unicode_minus"] = False
            return name

    print("⚠️ 한글 폰트를 찾지 못했습니다.")
    return None


print("\n===== 4단계: 시각화 =====")
print("사용한 글꼴:", set_korean_font())

counts = sample["category"].value_counts()

print(counts)

ax = counts.plot(
    kind="bar",
    color="#3D5A80",
    figsize=(7, 4)
)

ax.set_title(
    f"별빛마켓 고객 문의 유형별 건수 "
    f"(LLM 분류, {len(sample)}건)"
)

ax.set_xlabel("문의 유형")
ax.set_ylabel("건수")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "step03_문의유형.png",
    dpi=150
)

plt.close()

print("→ step03_문의유형.png 저장 완료")

memo_step4 = (
    f"가장 많은 문의 유형은 {counts.idxmax()}이며 "
    f"{counts.max()}건이다. "
    "해당 유형의 상담 인력 배치 및 "
    "FAQ 개선을 검토할 수 있다."
)

print("\n[그래프 해석]")
print(memo_step4)

print("\n🎉 기본 단계 완료!")

if RUN_UNTIL == "기본":
    sys.exit()


# %% [도전 1] 목록 밖 답변 점검 및 수정
print("\n===== 도전 1: 목록 밖 답 점검 =====")

outside = sample[
    ~sample["category"].isin(CATEGORIES)
]

print("목록 밖 답:", len(outside), "건")
print(outside[["id", "category", "text"]])

# 엄격한 출력 규칙 추가
STRICT_PROMPT = SYSTEM_PROMPT + """
[출력 규칙]
반드시 목록에 있는 단어 그대로 한 단어만 쓰세요.
'문의', '분류:' 같은 다른 말이나 설명을 붙이지 마세요.

[예시]
송장 조회가 안 돼요 → 배송
쿠폰이 적용이 안 돼요 → 결제
"""


def clean_label(answer):
    """LLM 답변을 정해진 카테고리로 정규화한다."""

    for cat in CATEGORIES:
        if cat in answer:
            return cat

    return "기타"


fixed = []

for text in outside["text"]:

    answer = ask(
        text,
        system=STRICT_PROMPT,
        temperature=0
    ).strip()

    fixed.append(clean_label(answer))

sample.loc[outside.index, "category"] = fixed

print(
    "고친 뒤 목록 밖 답:",
    (~sample["category"].isin(CATEGORIES)).sum(),
    "건"
)

memo_challenge1 = (
    "엄격한 프롬프트는 잘못된 출력 형식의 발생을 줄이고, "
    "후처리는 남아 있는 형식 오류를 보완한다. "
    "두 방법을 함께 사용하면 출력 형식의 안정성을 "
    "높일 수 있다. 단, 형식이 올바르다고 해서 "
    "분류 내용까지 정확한 것은 아니다."
)

print(memo_challenge1)

# 개선된 분류 결과 다시 저장
sample.to_csv(
    RESULT_DIR / "step03_분류결과.csv",
    index=False,
    encoding="utf-8-sig"
)


# %% [도전 2] 채널별 × 유형별 교차표
print("\n===== 도전 2: 채널별 × 유형별 교차표 =====")

table = pd.crosstab(
    sample["channel"].fillna("(비어 있음)"),
    sample["category"]
)

print(table)

ax = table.plot(
    kind="bar",
    stacked=True,
    figsize=(7, 4)
)

ax.set_title("채널별 문의 유형 (누적)")
ax.set_xlabel("접수 채널")
ax.set_ylabel("건수")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "step03_채널별유형.png",
    dpi=150
)

plt.close()

print("→ step03_채널별유형.png 저장 완료")

memo_challenge2 = (
    "채널별 문의 유형의 분포를 분석하면 "
    "각 채널에 필요한 상담 역량을 파악하고 "
    "상담원 배치 계획에 활용할 수 있다."
)

print(memo_challenge2)
print("\n🎉 도전 단계 완료!")

if RUN_UNTIL == "도전":
    sys.exit()


# %% [심화 1] 정답 라벨 비교 및 정확도 계산
print("\n===== 심화 1: 정확도 =====")

sample["correct"] = (
    sample["category"] == sample["label"]
)

acc = sample["correct"].mean()

print(
    f"전체 정확도: {acc:.2%} "
    f"({sample['correct'].sum()}/{len(sample)}건)"
)

print("\n정답 유형별 정확도")

print(
    sample.groupby("label")["correct"]
    .mean()
    .round(2)
)


# %% [심화 2] 오분류 분석
print("\n===== 심화 2: 틀린 문의 분석 =====")

print("혼동표 (행=정답, 열=LLM 분류)")

confusion_matrix = pd.crosstab(
    sample["label"],
    sample["category"]
)

print(confusion_matrix)

wrong = sample[~sample["correct"]]

print(f"\n틀린 문의 {len(wrong)}건")

for _, row in wrong.iterrows():
    print(
        f"- 정답 {row['label']} / "
        f"LLM {row['category']} : "
        f"{row['text']}"
    )

# 실제 오분류 결과를 확인한 뒤 구체적으로 작성
memo_advanced2 = (
    "오분류된 문의의 표현과 정답 유형을 비교하여 "
    "분류 기준의 모호함, 복합적인 문의 내용, "
    "프롬프트 설명 부족 등의 원인을 검토한다."
)

print("\n[오분류 분석 방향]")
print(memo_advanced2)

# 최종 결과 저장
sample.to_csv(
    RESULT_DIR / "step03_분류결과.csv",
    index=False,
    encoding="utf-8-sig"
)

confusion_matrix.to_csv(
    RESULT_DIR / "step03_혼동행렬.csv",
    encoding="utf-8-sig"
)

wrong.to_csv(
    RESULT_DIR / "step03_오분류결과.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n🎉 심화 단계까지 모두 완료했습니다!")
print(f"최종 정확도: {acc:.2%}")
print(f"전체 분류 건수: {len(sample)}건")
print(f"오분류 건수: {len(wrong)}건")
print(f"결과 저장 위치: {RESULT_DIR}")

# =============================================================================
# END
# =============================================================================
