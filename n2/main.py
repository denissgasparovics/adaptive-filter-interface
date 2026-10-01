import csv
import random
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

SEED = 42
USERS_PER_GROUP = 10
SESSIONS_PER_USER = 4

OUTPUT_FILE = Path(__file__).parent / "data" / "user_log.csv"

# Sintētiski lietotāju profili, no kuriem tiek ģenerēti mācību dati.
USER_GROUPS = {
    "Personāla analītiķis": {
        "users": 10,
        "filters_per_session": (10, 14),
        "filter_time": 18,
        "error_probability": 0.05,
        "template_probability": 0.30,
        "complex_probability": 0.70,
        "help_probability": 0.02,
    },

    "Personāla speciālists": {
        "users": 10,
        "filters_per_session": (6, 9),
        "filter_time": 30,
        "error_probability": 0.12,
        "template_probability": 0.30,
        "complex_probability": 0.35,
        "help_probability": 0.10,
    },

    "Reti lietojošs darbinieks": {
        "users": 10,
        "filters_per_session": (2, 4),
        "filter_time": 50,
        "error_probability": 0.28,
        "template_probability": 0.20,
        "complex_probability": 0.10,
        "help_probability": 0.35,
    },
}

def add_event(events, user_id, session_id, timestamp, event_type, value=1):
    events.append({
        "user_id": user_id,
        "session_id": session_id,
        "timestamp": timestamp.isoformat(),
        "event_type": event_type,
        "value": round(value, 2),
    })

def generate_log():
    random.seed(SEED)

    events = []

    start_date = datetime(2026, 9, 1, 9, 0, 0)

    user_number = 1

    for group_name, group_config in USER_GROUPS.items():

        for _ in range(group_config["users"]):

            user_id = f"U{user_number:02d}"

            # Faktors saglabā individuālu darba ātrumu visās viena lietotāja sesijās.
            personal_factor = random.uniform(0.85, 1.15)

            for session_number in range(1, SESSIONS_PER_USER + 1):

                session_id = f"{user_id}_S{session_number}"

                session_start = (
                    start_date
                    + timedelta(
                        days=(user_number - 1) * 2 + session_number - 1
                    )
                )

                filters_count = random.randint(
                    group_config["filters_per_session"][0],
                    group_config["filters_per_session"][1],
                )

                current_time = session_start

                for _ in range(filters_count):

                    filter_time = random.gauss(
                        group_config["filter_time"] * personal_factor,
                        group_config["filter_time"] * 0.15
                    )

                    # Normālais sadalījums var radīt pārāk mazu vērtību, minimums ir 5 sekundes.
                    filter_time = max(5, filter_time)

                    add_event(
                        events,
                        user_id,
                        session_id,
                        current_time,
                        "filter_run",
                        filter_time
                    )

                    current_time += timedelta(seconds=filter_time)

                    if random.random() < group_config["error_probability"]:

                        error_type = random.choice([
                            "syntax_error",
                            "semantic_error"
                        ])

                        add_event(
                            events,
                            user_id,
                            session_id,
                            current_time,
                            error_type
                        )

                        current_time += timedelta(seconds=2)

                    if random.random() < group_config["template_probability"]:

                        add_event(
                            events,
                            user_id,
                            session_id,
                            current_time,
                            "template_used"
                        )

                        current_time += timedelta(seconds=1)

                    if random.random() < group_config["complex_probability"]:

                        add_event(
                            events,
                            user_id,
                            session_id,
                            current_time,
                            "complex_filter"
                        )

                        current_time += timedelta(seconds=1)

                    if random.random() < group_config["help_probability"]:

                        add_event(
                            events,
                            user_id,
                            session_id,
                            current_time,
                            "help_open"
                        )

                        current_time += timedelta(seconds=3)

                    current_time += timedelta(seconds=random.uniform(2, 6))

            user_number += 1

    return events

def save_csv(events):
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "user_id",
                "session_id",
                "timestamp",
                "event_type",
                "value",
            ]
        )

        writer.writeheader()
        writer.writerows(events)

def compute_features(events):
    users = {}

    for event in events:

        user_id = event["user_id"]

        if user_id not in users:
            users[user_id] = {
                "filter_times": [],
                "syntax_errors": 0,
                "semantic_errors": 0,
                "templates": 0,
                "complex_filters": 0,
                "help_opens": 0,
                "filter_runs": 0,
            }

        user = users[user_id]

        event_type = event["event_type"]

        if event_type == "filter_run":
            user["filter_runs"] += 1
            user["filter_times"].append(float(event["value"]))

        elif event_type == "syntax_error":
            user["syntax_errors"] += 1

        elif event_type == "semantic_error":
            user["semantic_errors"] += 1

        elif event_type == "template_used":
            user["templates"] += 1

        elif event_type == "complex_filter":
            user["complex_filters"] += 1

        elif event_type == "help_open":
            user["help_opens"] += 1

    features = {}

    for user_id, user in users.items():

        filter_runs = user["filter_runs"]

        if filter_runs == 0:
            continue

        # x1 - vidējais filtra izpildes laiks; x2 - kļūdas uz izpildi;
        # x3 un x4 - šablonu un sarežģītu filtru īpatsvars; x5 - palīdzības atvēršanas uz izpildi.
        x1 = sum(user["filter_times"]) / filter_runs

        total_errors = (
            user["syntax_errors"]
            + user["semantic_errors"]
        )

        x2 = 10 * total_errors / filter_runs

        x3 = 100 * user["templates"] / filter_runs

        x4 = 100 * user["complex_filters"] / filter_runs

        x5 = 10 * user["help_opens"] / filter_runs

        features[user_id] = {
            "x1": x1,
            "x2": x2,
            "x3": x3,
            "x4": x4,
            "x5": x5,
        }

    return features

def normalize_features(features):
    feature_names = ["x1", "x2", "x3", "x4", "x5"]

    min_values = {}
    max_values = {}

    for feature in feature_names:
        values = [user[feature] for user in features.values()]

        min_values[feature] = min(values)
        max_values[feature] = max(values)

    normalized = {}

    for user_id, user in features.items():
        normalized[user_id] = {}

        for feature in feature_names:
            min_value = min_values[feature]
            max_value = max_values[feature]

            if max_value == min_value:
                normalized_value = 0.0
            else:
                normalized_value = (
                    (user[feature] - min_value)
                    / (max_value - min_value)
                )

            # Šiem rādītājiem mazāka sākotnējā vērtība nozīmē labāku lietošanas pieredzi.
            if feature in ["x1", "x2", "x5"]:
                normalized_value = 1 - normalized_value

            normalized[user_id][feature] = normalized_value

    return normalized, min_values, max_values

def run_kmeans(normalized_features):
    feature_names = ["x1", "x2", "x3", "x4", "x5"]

    user_ids = list(normalized_features.keys())

    X = np.array([
        [
            normalized_features[user_id][feature]
            for feature in feature_names
        ]
        for user_id in user_ids
    ])

    results = {}

    for k in [2, 3, 4]:
        best_model = None
        best_score = -1

        for random_state in range(10):
            model = KMeans(
                n_clusters=k,
                random_state=random_state,
                n_init=10
            )

            labels = model.fit_predict(X)

            score = silhouette_score(X, labels)

            if score > best_score:
                best_score = score
                best_model = model

        results[k] = {
            "model": best_model,
            "labels": best_model.labels_,
            "silhouette": best_score,
            "inertia": best_model.inertia_,
            "centers": best_model.cluster_centers_,
            "user_ids": user_ids
        }

    return results

def compare_with_generated_groups(kmeans_results):
    result = kmeans_results[3]

    labels = result["labels"]
    user_ids = result["user_ids"]

    def get_generated_group(user_id):
        user_number = int(user_id[1:])

        if user_number <= 10:
            return "Personāla analītiķis"
        elif user_number <= 20:
            return "Personāla speciālists"
        else:
            return "Reti lietojošs darbinieks"

    for cluster_id in range(3):
        print()
        print(f"Klase {cluster_id + 1}")

        group_counts = {}

        for user_id, label in zip(user_ids, labels):
            if label == cluster_id:
                group = get_generated_group(user_id)

                if group not in group_counts:
                    group_counts[group] = 0

                group_counts[group] += 1

        for group, count in group_counts.items():
            print(f"  {group}: {count}")

def classify_new_users(kmeans_results):
    result = kmeans_results[3]

    centers = result["centers"]
    feature_names = ["x1", "x2", "x3", "x4", "x5"]

    new_users = {
        "NEW01": {
            "x1": 0.90,
            "x2": 0.88,
            "x3": 0.60,
            "x4": 0.85,
            "x5": 0.90,
        },
        "NEW02": {
            "x1": 0.62,
            "x2": 0.72,
            "x3": 0.50,
            "x4": 0.45,
            "x5": 0.80,
        },
        "NEW03": {
            "x1": 0.15,
            "x2": 0.25,
            "x3": 0.30,
            "x4": 0.12,
            "x5": 0.30,
        },
        "NEW04": {
            "x1": 0.75,
            "x2": 0.80,
            "x3": 0.55,
            "x4": 0.60,
            "x5": 0.85,
        },
        "NEW05": {
            "x1": 0.35,
            "x2": 0.50,
            "x3": 0.40,
            "x4": 0.25,
            "x5": 0.55,
        },
    }

    for user_id, user_features in new_users.items():
        user_vector = np.array([
            user_features[feature]
            for feature in feature_names
        ])

        distances = [
            np.linalg.norm(user_vector - center)
            for center in centers
        ]

        cluster_id = np.argmin(distances)

        print(
            f"{user_id} → Klase {cluster_id + 1}, "
            f"attālums = {distances[cluster_id]:.3f}"
        )

def calculate_ema(values, alpha):
    ema_values = []

    if not values:
        return ema_values

    ema = values[0]
    ema_values.append(ema)

    for value in values[1:]:
        ema = alpha * value + (1 - alpha) * ema
        ema_values.append(ema)

    return ema_values

def normalize_session_profile(
    profile,
    min_values,
    max_values
):

    feature_names = ["x1", "x2", "x3", "x4", "x5"]

    normalized = []

    for feature, value in zip(feature_names, profile):

        min_value = min_values[feature]
        max_value = max_values[feature]

        if max_value == min_value:
            normalized_value = 0.0
        else:
            normalized_value = (
                (value - min_value)
                / (max_value - min_value)
            )

        if feature in ["x1", "x2", "x5"]:
            normalized_value = 1 - normalized_value

        normalized.append(normalized_value)

    return normalized

def classify_session_profile(profile, centers):
    vector = np.array(profile)

    distances = [
        np.linalg.norm(vector - center)
        for center in centers
    ]

    sorted_distances = sorted(distances)

    best_cluster = int(np.argmin(distances))

    best_distance = sorted_distances[0]
    second_distance = sorted_distances[1]

    # Starpība līdz diviem tuvākajiem centriem nosaka klasifikācijas pārliecību.
    margin = second_distance - best_distance

    return best_cluster, distances, margin

def apply_hysteresis(
    session_predictions,
    delta=0.1,
    n=2
):

    if not session_predictions:
        return []

    stable_class = session_predictions[0]["predicted_class"]

    candidate_class = None
    candidate_count = 0

    results = []

    for prediction in session_predictions:

        predicted_class = prediction["predicted_class"]
        margin = prediction["margin"]

        # Klase mainās tikai pēc n secīgām prognozēm ar pietiekamu pārliecību.
        if predicted_class == stable_class:

            candidate_class = None
            candidate_count = 0

        else:

            if margin < delta:

                candidate_class = None
                candidate_count = 0

            else:

                if candidate_class == predicted_class:
                    candidate_count += 1
                else:
                    candidate_class = predicted_class
                    candidate_count = 1

                if candidate_count >= n:

                    stable_class = candidate_class

                    candidate_class = None
                    candidate_count = 0

        results.append({
            "session": prediction["session"],
            "predicted_class": predicted_class,
            "stable_class": stable_class,
            "margin": margin,
            "candidate_count": candidate_count
        })

    return results

def demonstrate_hysteresis_switch():
    session_predictions = [
        {
            "session": 1,
            "predicted_class": 2,
            "margin": 0.30
        },
        {
            "session": 2,
            "predicted_class": 2,
            "margin": 0.35
        },
        {
            "session": 3,
            "predicted_class": 0,
            "margin": 0.25
        },
        {
            "session": 4,
            "predicted_class": 0,
            "margin": 0.30
        }
    ]

    return apply_hysteresis(
        session_predictions,
        delta=0.1,
        n=2
    )

def demonstrate_ema(events):
    user_id = "U01"

    user_events = [
        event for event in events
        if event["user_id"] == user_id
    ]

    sessions = {}

    for event in user_events:
        session_id = event["session_id"]

        if session_id not in sessions:
            sessions[session_id] = []

        sessions[session_id].append(event)

    session_ids = sorted(sessions.keys())[:4]

    session_values = []

    for session_id in session_ids:
        filter_times = [
            float(event["value"])
            for event in sessions[session_id]
            if event["event_type"] == "filter_run"
        ]

        if filter_times:
            average_time = sum(filter_times) / len(filter_times)
            session_values.append(average_time)

    results = {}

    for alpha in [0.3, 0.6]:
        results[alpha] = calculate_ema(
            session_values,
            alpha
        )

    return user_id, session_values, results

def demonstrate_hysteresis_with_user(
    events,
    kmeans_results,
    min_values,
    max_values
):
    user_id = "U01"

    result = kmeans_results[3]
    centers = result["centers"]

    user_events = [
        event
        for event in events
        if event["user_id"] == user_id
    ]

    sessions = {}

    for event in user_events:
        session_id = event["session_id"]

        if session_id not in sessions:
            sessions[session_id] = []

        sessions[session_id].append(event)

    session_profiles = []

    for session_id in sorted(sessions.keys()):

        session_events = sessions[session_id]

        filter_times = [
            float(event["value"])
            for event in session_events
            if event["event_type"] == "filter_run"
        ]

        filter_count = len(filter_times)

        if filter_count == 0:
            continue

        syntax_errors = sum(
            1
            for event in session_events
            if event["event_type"] == "syntax_error"
        )

        semantic_errors = sum(
            1
            for event in session_events
            if event["event_type"] == "semantic_error"
        )

        template_used = sum(
            1
            for event in session_events
            if event["event_type"] == "template_used"
        )

        complex_filter = sum(
            1
            for event in session_events
            if event["event_type"] == "complex_filter"
        )

        help_open = sum(
            1
            for event in session_events
            if event["event_type"] == "help_open"
        )

        x1 = sum(filter_times) / filter_count

        x2 = (
            10 * (syntax_errors + semantic_errors)
            / filter_count
        )

        x3 = (
            100 * template_used
            / filter_count
        )

        x4 = (
            100 * complex_filter
            / filter_count
        )

        x5 = (
            10 * help_open
            / filter_count
        )

        raw_profile = [
            x1,
            x2,
            x3,
            x4,
            x5
        ]

        normalized_profile = normalize_session_profile(
            raw_profile,
            min_values,
            max_values
        )

        session_profiles.append({
            "session_id": session_id,
            "profile": normalized_profile
        })

    session_predictions = []

    for index, session in enumerate(
        session_profiles,
        start=1
    ):
        predicted_class, distances, margin = (
            classify_session_profile(
                session["profile"],
                centers
            )
        )

        session_predictions.append({
            "session": index,
            "predicted_class": predicted_class,
            "distances": distances,
            "margin": margin
        })

    hysteresis_results = apply_hysteresis(
        session_predictions,
        delta=0.1,
        n=2
    )

    return user_id, hysteresis_results

def main():
    # ==========================================
    # 1. Datu kopa
    # ==========================================

    events = generate_log()
    save_csv(events)

    users = len(set(event["user_id"] for event in events))
    sessions = len(set(event["session_id"] for event in events))

    print("=" * 60)
    print("N2 Adaptīvā filtru saskarne")
    print("=" * 60)

    print()
    print("1. Datu kopa")
    print("-" * 60)
    print(f"Lietotāji:        {users}")
    print(f"Sesijas:          {sessions}")
    print(f"Notikumi:         {len(events)}")
    print(f"Nejaušības sēkla: {SEED}")
    print(f"CSV fails:        {OUTPUT_FILE}")

    # ==========================================
    # 2. Lietotāju pazīmes
    # ==========================================

    features = compute_features(events)

    print()
    print("2. Lietotāju pazīmes")
    print("-" * 60)

    print(
        f"{'Lietotājs':<8}"
        f"{'x1':>10}"
        f"{'x2':>10}"
        f"{'x3':>10}"
        f"{'x4':>10}"
        f"{'x5':>10}"
    )

    for user_id in sorted(features.keys())[:5]:
        f = features[user_id]

        print(
            f"{user_id:<8}"
            f"{f['x1']:>10.2f}"
            f"{f['x2']:>10.2f}"
            f"{f['x3']:>10.2f}"
            f"{f['x4']:>10.2f}"
            f"{f['x5']:>10.2f}"
        )

    # ==========================================
    # 3. Min–Max normalizācija
    # ==========================================

    normalized_features, min_values, max_values = normalize_features(
        features
    )

    print()
    print("3. Min–Max normalizācija")
    print("-" * 60)

    for feature in ["x1", "x2", "x3", "x4", "x5"]:
        print(
            f"{feature}: "
            f"minimālā vērtība = {min_values[feature]:.2f}, "
            f"maksimālā vērtība = {max_values[feature]:.2f}"
        )

    # ==========================================
    # 4. K-vidējo klasterizācija
    # ==========================================

    kmeans_results = run_kmeans(normalized_features)

    print()
    print("4. K-vidējo klasterizācija")
    print("-" * 60)

    feature_names = ["x1", "x2", "x3", "x4", "x5"]

    for k, result in kmeans_results.items():
        print()
        print(f"k = {k}")
        print(f"Silueta rādītājs = {result['silhouette']:.4f}")

        if "inertia" in result:
            print(f"Inerce = {result['inertia']:.4f}")

        labels = result["labels"]
        centers = result["centers"]

        for cluster_id in range(k):
            user_count = sum(labels == cluster_id)

            center = ", ".join(
                f"{feature}={value:.3f}"
                for feature, value in zip(
                    feature_names,
                    centers[cluster_id]
                )
            )

            print(
                f"  Klase {cluster_id + 1}: "
                f"n={user_count}, "
                f"centrs=({center})"
            )

    # ==========================================
    # 5. Salīdzinājums ar N1 lietotāju grupām
    # ==========================================

    print()
    print("5. Salīdzinājums ar N1 lietotāju grupām")
    print("-" * 60)

    compare_with_generated_groups(kmeans_results)

    # ==========================================
    # 6. Jaunu lietotāju klasifikācija
    # ==========================================

    print()
    print("6. Jaunu lietotāju klasifikācija")
    print("-" * 60)

    classify_new_users(kmeans_results)

    # ==========================================
    # 7. EMA laika modelis
    # ==========================================

    print()
    print("7. EMA laika modelis")
    print("-" * 60)

    user_id, session_values, ema_results = demonstrate_ema(events)

    print(f"Lietotājs: {user_id}")
    print(f"Sesijas: {len(session_values)}")

    for alpha, ema_values in ema_results.items():
        print()
        print(f"alpha = {alpha}")

        for i, (value, ema) in enumerate(
            zip(session_values, ema_values),
            start=1
        ):
            print(
                f"  Sesija {i}: "
                f"x1 = {value:.2f}, "
                f"EMA = {ema:.2f}"
            )

    # ==========================================
    # 8. Histerēze
    # ==========================================

    print()
    print("8. Histerēze")
    print("-" * 60)

    user_id, hysteresis_results = demonstrate_hysteresis_with_user(
        events,
        kmeans_results,
        min_values,
        max_values
    )

    print(f"Lietotājs: {user_id}")
    print("delta = 0.1")
    print("N = 2")

    print()
    print(
        "Sesija | Prognozētā | Margin | "
        "Stabilā klase"
    )

    for result in hysteresis_results:
        print(
            f"{result['session']:>6} | "
            f"{result['predicted_class'] + 1:>10} | "
            f"{result['margin']:>6.3f} | "
            f"{result['stable_class'] + 1:>13}"
        )

    # ==========================================
    # 8.1 Kontrolēts histerēzes tests
    # ==========================================

    switch_results = demonstrate_hysteresis_switch()

    print()
    print("Kontrolēta klases maiņa ar histerēzi")
    print("-" * 60)
    print("delta = 0.1")
    print("N = 2")

    print()
    print(
        "Sesija | Prognozētā | Margin | "
        "Stabilā klase"
    )

    for result in switch_results:
        print(
            f"{result['session']:>6} | "
            f"{result['predicted_class'] + 1:>10} | "
            f"{result['margin']:>6.2f} | "
            f"{result['stable_class'] + 1:>13}"
        )


if __name__ == "__main__":
    main()