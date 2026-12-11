"""Compare the candidate models: python -m callcenter.train"""

from callcenter import data, evaluation


def main() -> None:
    df = data.clean(data.load_raw())
    X, y = data.split_features_target(df)
    print(f"{len(X)} customers, {y.mean():.1%} bought (base rate)\n")
    result = evaluation.evaluate_models(evaluation.build_models(), X, y)
    print(result[list(evaluation.scoring())].round(3).to_string())


if __name__ == "__main__":
    main()
