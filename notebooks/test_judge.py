from src.generation import answers_question

cases = [
    ("Combien coûtent les frais d'inscription ?",
     "L'accès aux installations sportives est gratuit pour les étudiants inscrits.", False),
    ("Puis-je emprunter 12 livres à la bibliothèque ?",
     "Non, les étudiants peuvent emprunter jusqu'à 3 documents.", True),
]
for question, answer, expected in cases:
    print(answers_question(question, answer), "expected", expected, "|", question)