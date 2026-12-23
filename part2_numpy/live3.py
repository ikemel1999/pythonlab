import numpy as np


def main() -> None:
    rng = np.random.default_rng(42)
    num_students = 22
    subjects = ["Матан", "Алгоритмы", "БД", "Физика", "Английский"]

    grades = rng.integers(3, 11, size=(num_students, len(subjects)))

    student_means = grades.mean(axis=1)
    subject_means = grades.mean(axis=0)

    best_idx = np.argsort(student_means)[-3:][::-1]
    worst_idx = np.argsort(student_means)[:3]

    easiest_subject = subjects[int(np.argmax(subject_means))]
    hardest_subject = subjects[int(np.argmin(subject_means))]

    fund = 10000.0
    eligible = student_means >= 7.0
    weights = np.where(eligible, student_means, 0.0)
    scholarships = (weights / weights.sum() * fund) if weights.sum() > 0 else np.zeros_like(weights)

    print("Средний балл по предметам:")
    for subj, avg in zip(subjects, subject_means):
        print(f"  {subj}: {avg:.2f}")

    print(f"\nСамый простой предмет: {easiest_subject}")
    print(f"Самый сложный предмет: {hardest_subject}")

    print("\nТоп-3 студента (средний балл, стипендия):")
    for idx in best_idx:
        print(f"  Студент #{idx + 1}: {student_means[idx]:.2f} -> {scholarships[idx]:.2f}")

    print("\nХудшие 3 студента (средний балл):")
    for idx in worst_idx:
        print(f"  Студент #{idx + 1}: {student_means[idx]:.2f}")


if __name__ == "__main__":
    main()