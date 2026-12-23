from src.generation import generate
from src.retrieval import search

for question in [
    "Puis-je m'inscrire après le 15 septembre ?",
    "La bibliothèque est-elle ouverte le samedi 3 octobre 2026 ?",
    "Quelle est la politique de l'université concernant les fusées étudiantes ?",
]:
    print(f"\n{question}\n{generate(question, search(question))}")