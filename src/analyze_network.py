import os
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt


INPUT_FILE = "data/stackoverflow_python.csv"
OUTPUT_DIR = "outputs"
TOP_USERS = 20


def load_data():
    return pd.read_csv(INPUT_FILE)


def build_graph(df):
    graph = nx.DiGraph()

    user_names = {}

    # Store names
    for _, row in df.iterrows():
        user_names[row["asker_id"]] = row["asker_name"]
        user_names[row["answerer_id"]] = row["answerer_name"]

    # Add directed edges: answerer -> asker
    for _, row in df.iterrows():
        answerer = row["answerer_id"]
        asker = row["asker_id"]

        # Skip self-answers
        if answerer == asker:
            continue

        if graph.has_edge(answerer, asker):
            graph[answerer][asker]["weight"] += 1
        else:
            graph.add_edge(answerer, asker, weight=1)

    return graph, user_names


def calculate_activity(df):
    # Number of unique questions asked by each user
    questions_asked = (
        df.groupby("asker_id")["question_id"]
        .nunique()
        .to_dict()
    )

    # Number of answers given by each user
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


def filter_graph(graph, activity):
    largest_component = max(
        nx.weakly_connected_components(graph),
        key=len
    )

    connected_graph = graph.subgraph(
        largest_component
    ).copy()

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

        neighbors = set(
            connected_graph.predecessors(current)
        ) | set(
            connected_graph.successors(current)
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


def calculate_metrics(graph):
    in_centrality = nx.in_degree_centrality(graph)
    out_centrality = nx.out_degree_centrality(graph)

    hubs, authorities = nx.hits(
        graph,
        normalized=True,
        method="svd"
    )

    return in_centrality, out_centrality, hubs, authorities


def save_metrics(
    graph,
    user_names,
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
            "user_id": user,
            "user_name": user_names.get(user, str(user)),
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


def draw_graph(graph, user_names, activity):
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

    labels = {}

    for node in graph.nodes():
        name = user_names.get(node, str(node))
        safe_name = name.encode(
            "ascii",
            errors="ignore"
        ).decode().strip()

        if safe_name == "":
            safe_name = str(node)

        labels[node] = safe_name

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

    graph, user_names = build_graph(df)

    activity, questions_asked, answers_given = (
        calculate_activity(df)
    )

    filtered_graph = filter_graph(
        graph,
        activity
    )

    in_centrality, out_centrality, hubs, authorities = (
        calculate_metrics(filtered_graph)
    )

    results = save_metrics(
        filtered_graph,
        user_names,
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
        user_names,
        activity
    )

    print("Full graph nodes:", graph.number_of_nodes())
    print("Full graph edges:", graph.number_of_edges())

    print("Displayed nodes:", filtered_graph.number_of_nodes())
    print("Displayed edges:", filtered_graph.number_of_edges())

    print("\nTop users:")
    print(
        results[
            [
                "user_name",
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