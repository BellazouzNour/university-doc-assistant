"""Streamlit interface for the university document assistant."""
import ollama
import streamlit as st

from src.generation import LLM_MODEL, REFUSAL
from src.loading import load_documents
from src.pipeline import answer

EXAMPLES = [
    "Puis-je m'inscrire après le 15 septembre ?",
    "Combien de livres puis-je emprunter ?",
    "Comment obtenir la bourse sociale ?",
]
AVATARS = {"user": ":material/person:", "assistant": ":material/school:"}


@st.cache_data
def get_documents() -> dict:
    return {d.filename: d for d in load_documents("data/corpus")}


def llm_alone(question: str) -> str:
    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": question}],
        think=False,
        options={"temperature": 0},
    )
    return response["message"]["content"]


def pick_example():
    st.session_state.pending = st.session_state.example
    st.session_state.example = None


def show(item: dict, documents: dict):
    st.chat_message("user", avatar=AVATARS["user"]).write(item["question"])
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        result = item["result"]
        if result["answer"] == REFUSAL:
            st.markdown(f":gray[{REFUSAL}]")
        else:
            st.write(result["answer"])
        if result["sources"]:
            with st.expander(f"Sources ({len(result['sources'])})"):
                for s in result["sources"]:
                    meta = documents[s["file"]].metadata
                    st.markdown(f"**[{s['number']}] {meta['titre']}**")
                    st.caption(f"{s['section']} · version {meta['version']} · {meta['date_publication']}")
                    st.text(s["excerpt"])
        st.caption(f"{result['total_time']:.1f} s")
        if item["alone"]:
            with st.expander("Réponse du LLM seul (sans documents)"):
                st.write(item["alone"])


st.set_page_config(page_title="Assistant Université X", page_icon=":material/school:")
documents = get_documents()
history = st.session_state.setdefault("history", [])

with st.sidebar:
    st.subheader("Assistant Université X")
    if st.button("Nouvelle conversation", icon=":material/add:", width="stretch"):
        history.clear()
    page = st.segmented_control(
        "Affichage", ["Assistant", "Documents"], default="Assistant", width="stretch"
    )
    st.divider()
    compare = st.toggle("Comparer avec le LLM seul")

if page == "Documents":
    st.subheader("Documents consultés")
    for doc in documents.values():
        meta = doc.metadata
        with st.expander(meta["titre"]):
            st.caption(f"Version {meta['version']} · {meta['date_publication']}")
            st.markdown(doc.text)
else:
    typed = st.chat_input("Posez votre question")
    question = typed or st.session_state.pop("pending", None)

    if not history and not question:
        st.space("large")
        st.markdown("## Comment puis-je vous aider ?")
        st.pills("Exemples", EXAMPLES, key="example", on_change=pick_example, label_visibility="collapsed")

    for item in history:
        show(item, documents)

    if question:
        with st.spinner("Recherche en cours..."):
            item = {
                "question": question,
                "result": answer(question),
                "alone": llm_alone(question) if compare else None,
            }
        history.append(item)
        show(item, documents)