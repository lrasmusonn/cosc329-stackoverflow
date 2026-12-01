import os
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt


INPUT_FILE = "data/stackoverflow_python_bloom.csv"
OUTPUT_DIR = "outputs"
TOP_USERS = 20

BLOOM_LEVELS = [
    "Remembering",
    "Understanding",
    "Applying",
    "Analyzing",
    "Evaluating",
    "Creating"
]


def build_graph(df):
    graph = nx.DiGraph()
    user_names = {}

    for _, row in df.iterrows():
        answerer = row["answerer_id"]
        asker = row["asker_id"]

        user_names[answerer] = row["answerer_name"]
        user_names[asker] = row["asker_name"]

        if answerer == asker:
            continue

        if graph.has_edge(answerer, asker):
            graph[answerer][asker]["weight"] += 1
        else:
            graph.add_edge(
                answerer,
                asker,
                weight=1
            )

    return graph, user_names


def get_activity(df):
    questions_asked = (
        df.groupby("asker_id")["question_id"]
        .nunique()
        .to_dict()
    )

    answers_given = (
        df.groupby("answerer_id")["answer_id"]
        .count()
        .to_dict()
    )

    all_users = set(questions_asked) | set(answers_given)

    activity = {}

    for user in all_users:
        activity[user] = (
            questions_asked.get(user, 0)
            + answers_given.get(user, 0)
        )

    return activity


def filter_graph(graph, activity):
    if graph.number_of_nodes() <= TOP_USERS:
        return graph.copy()

    largest_component = max(
        nx.weakly_connected_components(graph),
        key=len
    )

    connected_graph = graph.subgraph(
        largest_component
    ).copy()

    if connected_graph.number_of_nodes() <= TOP_USERS:
        return connected_graph

    start_user = max(
        connected_graph.nodes(),
        key=lambda user: activity.get(user, 0)
    )

    selected = []
    queue = [start_user]
    seen = {start_user}

    while queue and len(selected) < TOP_USERS:
        current = queue.pop(0)
        selected.append(current)

        neighbors = (
            set(connected_graph.predecessors(current))
            | set(connected_graph.successors(current))
        )

        neighbors = sorted(
            neighbors,
            key=lambda user: activity.get(user, 0),
            reverse=True
        )

        for neighbor in neighbors:
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)

    return connected_graph.subgraph(selected).copy()


def safe_label(name, user_id):
    name = str(name)

    safe_name = name.encode(
        "ascii",
        errors="ignore"
    ).decode().strip()

    if safe_name == "":
        return str(user_id)

    return safe_name


def draw_graph(
    graph,
    user_names,
    activity,
    bloom_level
):
    plt.figure(figsize=(14, 10))

    pos = nx.spring_layout(
        graph,
        seed=42,
        k=1.2
    )

    node_sizes = [
        500 + activity.get(node, 0) * 300
        for node in graph.nodes()
    ]

    edge_widths = [
        1 + graph[u][v]["weight"]
        for u, v in graph.edges()
    ]

    labels = {
        node: safe_label(
            user_names.get(node, str(node)),
            node
        )
        for node in graph.nodes()
    }

    nx.draw_networkx_nodes(
        graph,
        pos,
        node_size=node_sizes
    )

    nx.draw_networkx_edges(
        graph,
        pos,
        width=edge_widths,
        arrows=True,
        arrowsize=15
    )

    nx.draw_networkx_labels(
        graph,
        pos,
        labels=labels,
        font_size=8
    )

    plt.title(
        f"StackOverflow Python Network - {bloom_level}\n"
        "Answerer → Asker"
    )

    plt.axis("off")
    plt.tight_layout()

    filename = (
        f"{OUTPUT_DIR}/"
        f"network_bloom_{bloom_level.lower()}.png"
    )

    plt.savefig(
        filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

    return filename


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = pd.read_csv(INPUT_FILE)

    summary = []

    for bloom_level in BLOOM_LEVELS:
        level_df = df[
            df["bloom_level"] == bloom_level
        ]

        graph, user_names = build_graph(level_df)
        activity = get_activity(level_df)

        filtered_graph = filter_graph(
            graph,
            activity
        )

        filename = draw_graph(
            filtered_graph,
            user_names,
            activity,
            bloom_level
        )

        unique_questions = (
            level_df["question_id"].nunique()
        )

        summary.append({
            "bloom_level": bloom_level,
            "questions": unique_questions,
            "nodes": filtered_graph.number_of_nodes(),
            "edges": filtered_graph.number_of_edges()
        })

        print(
            f"{bloom_level}: "
            f"{unique_questions} questions, "
            f"{filtered_graph.number_of_nodes()} nodes, "
            f"{filtered_graph.number_of_edges()} edges"
        )

        print(f"Saved: {filename}")

    summary_df = pd.DataFrame(summary)

    summary_df.to_csv(
        f"{OUTPUT_DIR}/bloom_summary.csv",
        index=False
    )

    print("\nSaved: outputs/bloom_summary.csv")


if __name__ == "__main__":
    main()