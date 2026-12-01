import html
import re
import pandas as pd

INPUT_FILE = "data/stackoverflow_python.csv"
OUTPUT_FILE = "data/stackoverflow_python_bloom.csv"

# subset of verbs from ACM Blooms for computing table
BLOOM_VERBS = {
    "Remembering": [
        "define", "find", "identify", "list",
        "name", "recall", "recognize", "state"
    ],

    "Understanding": [
        "classify", "describe", "discuss", "explain",
        "interpret", "summarize", "translate"
    ],

    "Applying": [
        "apply", "build", "calculate", "code",
        "compile", "compute", "execute", "implement",
        "install", "modify", "solve", "use", "write"
    ],

    "Analyzing": [
        "analyze", "compare", "contrast", "detect",
        "examine", "investigate", "organize",
        "predict", "simulate", "trace"
    ],

    "Evaluating": [
        "assess", "choose", "critique", "debug",
        "decide", "estimate", "evaluate",
        "justify", "optimize", "test", "verify"
    ],

    "Creating": [
        "assemble", "construct", "create", "design",
        "develop", "generate", "make",
        "plan", "program", "script"
    ]
}


# Highest Bloom level first.
LEVEL_ORDER = [
    "Creating",
    "Evaluating",
    "Analyzing",
    "Applying",
    "Understanding",
    "Remembering"
]


def clean_text(text):
    text = str(text)

    # Remove code blocks so programming code does not affect matching.
    text = re.sub(
        r"<pre.*?>.*?</pre>",
        " ",
        text,
        flags=re.DOTALL | re.IGNORECASE
    )
    text = re.sub(
        r"<code.*?>.*?</code>",
        " ",
        text,
        flags=re.DOTALL | re.IGNORECASE
    )
    # Remove remaining HTML tags.
    text = re.sub(r"<.*?>", " ", text)
    text = html.unescape(text)
    return text.lower()


def find_level(text):
    for level in LEVEL_ORDER:
        for verb in BLOOM_VERBS[level]:
            if re.search(rf"\b{re.escape(verb)}\b", text):
                return level, verb

    return None, None


def classify_question(title, body):
    # try the title first since  it usually states the main task
    title_text = clean_text(title)

    level, verb = find_level(title_text)

    if level is not None:
        return level, verb

    # If no verb appears in the title, try the question body
    body_text = clean_text(body)

    level, verb = find_level(body_text)

    if level is not None:
        return level, verb

    # simple fallback for questions with no matching verb
    return "Understanding", "default"


def main():
    df = pd.read_csv(INPUT_FILE)

    question_levels = {}

    for question_id, group in df.groupby("question_id"):
        row = group.iloc[0]

        level, verb = classify_question(
            row["question_title"],
            row["question_body"]
        )

        question_levels[question_id] = (level, verb)

    df["bloom_level"] = df["question_id"].map(
        lambda q: question_levels[q][0]
    )

    df["bloom_verb"] = df["question_id"].map(
        lambda q: question_levels[q][1]
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    unique_questions = (
        df[
            [
                "question_id",
                "question_title",
                "bloom_level",
                "bloom_verb"
            ]
        ]
        .drop_duplicates("question_id")
    )

    print("Unique questions:", len(unique_questions))

    print("\nBloom level counts:")
    print(
        unique_questions["bloom_level"]
        .value_counts()
        .to_string()
    )

    print("\nExample classifications:")

    print(
        unique_questions[
            [
                "question_title",
                "bloom_level",
                "bloom_verb"
            ]
        ]
        .head(15)
        .to_string(index=False)
    )

    print(
        "\nSaved:",
        OUTPUT_FILE
    )



if __name__ == "__main__":
    main()