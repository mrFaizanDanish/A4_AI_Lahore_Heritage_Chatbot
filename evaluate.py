from rag import retrieve

TEST_QUESTIONS = [
    ("Who ordered the construction of Badshahi Mosque?", "badshahi_mosque.txt"),
    ("How many worshippers can the mosque courtyard hold?", "badshahi_mosque.txt"),
    ("When did Akbar lay the foundation of the fort?", "lahore_fort.txt"),
    ("What is the Picture Wall and who ordered it?", "lahore_fort.txt"),
    ("Who designed the national monument in Iqbal Park?", "minar_e_pakistan.txt"),
    ("How was the money for the tower collected?", "minar_e_pakistan.txt"),
    ("How many fountains does the Mughal garden have?", "shalimar_gardens.txt"),
    ("Which festival was stopped in 1958?", "shalimar_gardens.txt"),
    ("Which gates of the old city are still standing today?", "walled_city.txt"),
    ("Which mosque is famous for kashi kari tile work?", "walled_city.txt"),
]


def main():
    top1 = top3 = 0
    reciprocal_ranks = []

    print(f"{'#':<3}{'Question':<56}{'Expected file':<22}{'Rank':<6}{'Score'}")
    print("-" * 95)
    for number, (question, expected) in enumerate(TEST_QUESTIONS, start=1):
        results = retrieve(question)
        sources = [result["source"] for result in results]
        rank = sources.index(expected) + 1 if expected in sources else None

        if rank == 1:
            top1 += 1
        if rank is not None:
            top3 += 1
        reciprocal_ranks.append(1 / rank if rank else 0)

        score = f"{results[0]['similarity']:.4f}" if results else "-"
        rank_text = rank if rank else "miss"
        print(f"{number:<3}{question:<56}{expected:<22}{rank_text:<6}{score}")

    total = len(TEST_QUESTIONS)
    print("-" * 95)
    print(f"Top-1 accuracy : {top1}/{total} = {top1 / total:.0%}")
    print(f"Top-3 accuracy : {top3}/{total} = {top3 / total:.0%}")
    print(f"MRR            : {sum(reciprocal_ranks) / total:.3f}")


if __name__ == "__main__":
    main()
