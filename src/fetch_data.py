import csv
import html
import os
import time
import requests

API_URL = "https://api.stackexchange.com/2.3"
TAG = "python"
NUM_QUESTIONS = 100
OUTPUT_FILE = "data/stackoverflow_python.csv"


def get_questions():
    url = f"{API_URL}/questions"

    params = {
        "site": "stackoverflow",
        "tagged": TAG,
        "pagesize": NUM_QUESTIONS,
        "sort": "activity",
        "order": "desc",
        "filter": "withbody"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    if "backoff" in data:
        time.sleep(data["backoff"])

    return data["items"], data.get("quota_remaining")


def get_answers(question_ids):
    ids = ";".join(str(question_id) for question_id in question_ids)

    url = f"{API_URL}/questions/{ids}/answers"

    answers = []
    page = 1

    while True:
        params = {
            "site": "stackoverflow",
            "pagesize": 100,
            "page": page,
            "sort": "activity",
            "order": "desc"
        }

        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        answers.extend(data["items"])

        if "backoff" in data:
            time.sleep(data["backoff"])

        if not data.get("has_more", False):
            break

        page += 1

    return answers


def save_csv(questions, answers):
    question_lookup = {
        question["question_id"]: question
        for question in questions
    }

    rows = []

    for answer in answers:
        question_id = answer["question_id"]
        question = question_lookup.get(question_id)

        if question is None:
            continue

        asker = question.get("owner", {})
        answerer = answer.get("owner", {})

        asker_id = asker.get("user_id")
        answerer_id = answerer.get("user_id")

        # Skip deleted or unavailable users.
        if asker_id is None or answerer_id is None:
            continue

        rows.append({
            "question_id": question_id,
            "question_title": html.unescape(question.get("title", "")),
            "question_body": html.unescape(question.get("body", "")),
            "asker_id": asker_id,
            "asker_name": html.unescape(asker.get("display_name", "")),
            "answer_id": answer["answer_id"],
            "answerer_id": answerer_id,
            "answerer_name": html.unescape(answerer.get("display_name", "")),
            "is_accepted": answer.get("is_accepted", False),
            "question_score": question.get("score", 0),
            "answer_score": answer.get("score", 0),
            "question_link": question.get("link", ""),
            "tags": ",".join(question.get("tags", []))
        })

    os.makedirs("data", exist_ok=True)

    fieldnames = [
        "question_id",
        "question_title",
        "question_body",
        "asker_id",
        "asker_name",
        "answer_id",
        "answerer_id",
        "answerer_name",
        "is_accepted",
        "question_score",
        "answer_score",
        "question_link",
        "tags"
    ]

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    return len(rows)


def main():
    print("Downloading StackOverflow questions...")

    questions, quota = get_questions()

    print(f"Questions downloaded: {len(questions)}")

    question_ids = [
        question["question_id"]
        for question in questions
    ]

    print("Downloading answers...")

    answers = get_answers(question_ids)

    print(f"Answers downloaded: {len(answers)}")

    rows = save_csv(questions, answers)

    print(f"CSV rows saved: {rows}")
    print(f"Saved to: {OUTPUT_FILE}")

    if quota is not None:
        print(f"API quota remaining: {quota}")


if __name__ == "__main__":
    main()