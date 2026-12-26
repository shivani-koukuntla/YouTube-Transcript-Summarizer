"""
vector_store.py

Creates the Vector Database
using Sentence Transformers
and FAISS.

Author:
Shivani
"""

from langchain.docstore.document import Document

from langchain.text_splitter import (

    RecursiveCharacterTextSplitter

)

from langchain_huggingface import (

    HuggingFaceEmbeddings

)

from langchain_community.vectorstores import (

    FAISS

)

from .config import (

    EMBEDDING_MODEL,

    CHUNK_SIZE,

    CHUNK_OVERLAP,

    TOP_K_RESULTS

)


class VectorStoreManager:

    def __init__(self):

        print("Loading Embedding Model...")

        self.embedding_model = HuggingFaceEmbeddings(

            model_name=EMBEDDING_MODEL,

            model_kwargs={

                "device": "cpu"

            }

        )

        self.vectorstore = None

        print("Embedding Model Loaded.")

    ############################################################
    # Split Transcript
    ############################################################

    def split_text(self, transcript):

        splitter = RecursiveCharacterTextSplitter(

            chunk_size=CHUNK_SIZE,

            chunk_overlap=CHUNK_OVERLAP

        )

        chunks = splitter.split_text(transcript)

        docs = [

            Document(

                page_content=chunk

            )

            for chunk in chunks

        ]

        return docs

    ############################################################
    # Build FAISS
    ############################################################

    def create_vector_store(self, transcript):

        documents = self.split_text(transcript)

        self.vectorstore = FAISS.from_documents(

            documents,

            self.embedding_model

        )

        return self.vectorstore

    ############################################################
    # Retriever
    ############################################################

    def get_retriever(self):

        if self.vectorstore is None:

            raise Exception(

                "Vector Store has not been created."

            )

        return self.vectorstore.as_retriever(

            search_kwargs={

                "k": TOP_K_RESULTS

            }

        )