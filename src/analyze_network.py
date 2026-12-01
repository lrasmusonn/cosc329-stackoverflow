import os
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt


INPUT_FILE = "data/stackoverflow_python.csv"
OUTPUT_DIR = "outputs"
TOP_USERS = 20


def load_data():
    return pd.read_csv(INPUT_FILE)


def create_user_labels(df):
    user_ids = sorted(
        set(df["asker_id"]) |
        set(df["answerer_id"])
    )

    labels = {}

    for number, user_id in enumerate(user_ids, start=1):
        labels[user_id] = f"User_{number}"

    return labels


def build_graph(df):
    graph = nx.DiGraph()

    for _, row in df.iterrows():
        answerer = row["answerer_id"]
        asker = row["asker_id"]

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

    return graph


def calculate_activity(df):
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

    return activity, questions_asked, answers_given


def filter_graph(graph, df, activity):
    components = list(
        nx.weakly_connected_components(graph)
    )

    best_component = None
    most_questions = -1

    for component in components:
        # Keep components close to the desired graph size
        if len(component) > TOP_USERS:
            continue

        users = set(component)

        question_count = df[
            df["asker_id"].isin(users)
            & df["answerer_id"].isin(users)
        ]["question_id"].nunique()

        if question_count > most_questions:
            most_questions = question_count
            best_component = component

    return graph.subgraph(best_component).copy()

def calculate_metrics(graph):
    in_centrality = nx.in_degree_centrality(graph)
    out_centrality = nx.out_degree_centrality(graph)

    hubs, authorities = nx.hits(
        graph,
        normalized=True,
        method="svd"
    )

    hubs = {
        user: 0 if abs(value) < 1e-10 else value
        for user, value in hubs.items()
    }

    authorities = {
        user: 0 if abs(value) < 1e-10 else value
        for user, value in authorities.items()
    }

    return in_centrality, out_centrality, hubs, authorities


def save_metrics(
    graph,
    user_labels,
    activity,
    questions_asked,
    answers_given,
    in_centrality,
    out_centrality,
    hubs,
    authorities
):
    rows = []

    for user in graph.nodes():
        rows.append({
            "user": user_labels[user],
            "questions_asked": questions_asked.get(user, 0),
            "answers_given": answers_given.get(user, 0),
            "activity": activity.get(user, 0),
            "in_degree_centrality": in_centrality.get(user, 0),
            "out_degree_centrality": out_centrality.get(user, 0),
            "hub": hubs.get(user, 0),
            "authority": authorities.get(user, 0)
        })

    results = pd.DataFrame(rows)

    results = results.sort_values(
        "activity",
        ascending=False
    )

    results.to_csv(
        f"{OUTPUT_DIR}/centrality.csv",
        index=False
    )

    return results


def draw_graph(graph, user_labels, activity):
    plt.figure(figsize=(14, 10))

    pos = nx.spring_layout(
        graph,
        seed=42,
        k=1.2
    )

    node_sizes = [
        500 + activity.get(node, 0) * 350
        for node in graph.nodes()
    ]

    edge_widths = [
        1 + graph[u][v]["weight"]
        for u, v in graph.edges()
    ]

    labels = {
        node: user_labels[node]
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
        "StackOverflow Python Knowledge Network\n"
        "Answerer → Asker"
    )

    plt.axis("off")
    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/network_overall.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    df = load_data()

    user_labels = create_user_labels(df)

    graph = build_graph(df)

    activity, questions_asked, answers_given = (
        calculate_activity(df)
    )

    filtered_graph = filter_graph(
        graph,
        df,
        activity
    )
    displayed_users = set(filtered_graph.nodes())

    displayed_questions = df[
        df["asker_id"].isin(displayed_users)
        & df["answerer_id"].isin(displayed_users)
    ]["question_id"].nunique()

    in_centrality, out_centrality, hubs, authorities = (
        calculate_metrics(filtered_graph)
    )

    results = save_metrics(
        filtered_graph,
        user_labels,
        activity,
        questions_asked,
        answers_given,
        in_centrality,
        out_centrality,
        hubs,
        authorities
    )

    draw_graph(
        filtered_graph,
        user_labels,
        activity
    )

    print("Full graph nodes:", graph.number_of_nodes())
    print("Full graph edges:", graph.number_of_edges())

    print("Displayed nodes:", filtered_graph.number_of_nodes())
    print("Displayed edges:", filtered_graph.number_of_edges())

    print(
        "Questions represented in displayed network:",
        displayed_questions
    )

    print("\nTop users:")

    print(
        results[
            [
                "user",
                "activity",
                "in_degree_centrality",
                "out_degree_centrality",
                "hub",
                "authority"
            ]
        ].to_string(index=False)
    )

    print("\nSaved: outputs/network_overall.png")
    print("Saved: outputs/centrality.csv")


if __name__ == "__main__":
    main()