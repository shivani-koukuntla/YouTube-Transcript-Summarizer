"""
qa_engine.py

Retrieval-Augmented Generation (RAG)
Question Answering Engine

Uses:
- FAISS Retriever
- FLAN-T5
- LangChain

Author:
Shivani
"""

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    pipeline
)

from langchain_huggingface import HuggingFacePipeline

from .config import (
    QA_MODEL,
    QA_MAX_LENGTH
)


class QAEngine:

    def __init__(self):

        print("Loading Question Answering Model...")

        tokenizer = AutoTokenizer.from_pretrained(QA_MODEL)

        model = AutoModelForSeq2SeqLM.from_pretrained(QA_MODEL)

        pipe = pipeline(

            task="text2text-generation",

            model=model,

            tokenizer=tokenizer,

            max_length=QA_MAX_LENGTH,

            do_sample=False

        )

        self.llm = HuggingFacePipeline(

            pipeline=pipe

        )

        print("Question Answering Model Loaded.")

    #######################################################
    # Ask Question
    #######################################################

    def ask(self, retriever, question):

        docs = retriever.invoke(question)

        context = "\n\n".join(

            doc.page_content

            for doc in docs

        )

        prompt = f"""
You are an intelligent AI assistant.

Answer ONLY using the transcript below.

If the answer cannot be found in the transcript,
reply:

"The transcript does not contain this information."

Transcript:

{context}

Question:

{question}

Answer:
"""

        answer = self.llm.invoke(prompt)

        return {

            "answer": answer,

            "context": context

        }