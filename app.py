from flask import Flask, render_template, request, redirect
from transcript_processor import YouTubeTranscriptProcessor  # Replace with your actual file name

# LangChain and model imports
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
from langchain.chains import RetrievalQA, summarize
# Replace:
# from langchain.embeddings import HuggingFaceEmbeddings
# With:


# Then install the package:
# pip install -U langchain-huggingface

app = Flask(__name__)

processor = YouTubeTranscriptProcessor()
retriever = None
llm = None
docs = None

@app.route("/", methods=["GET", "POST"])
def index():
    global retriever, llm, docs
    summary = ""
    transcript = ""
    error = ""
    if request.method == "POST":
        video_url = request.form.get("video_url")

        try:
            result = processor.process_video(video_url, target_lang='en')
            if not result or not result.get("text"):
                raise ValueError("No transcript found.")

            result_text = result.get("translated_text") or result["text"]
            transcript = result_text

            # LangChain processing
            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
            docs = [Document(page_content=t) for t in text_splitter.split_text(result_text)]

            embedding_model = HuggingFaceEmbeddings(
                model_name="all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': False}
                    )
            vectorstore = FAISS.from_documents(docs, embedding_model)
            retriever = vectorstore.as_retriever()

            tokenizer = AutoTokenizer.from_pretrained("google/flan-t5-large")
            model = AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-large")
            pipe = pipeline("text2text-generation", model=model, tokenizer=tokenizer, max_length=512)
            llm = HuggingFacePipeline(pipeline=pipe)

            summary_chain = summarize.load_summarize_chain(llm, chain_type="map_reduce")
            summary = summary_chain.run(docs)

        except Exception as e:
            error = str(e)

    return render_template("index.html", transcript=transcript, summary=summary, error=error)

@app.route("/ask", methods=["POST"])
def ask():
    global retriever, llm, docs
    question = request.form.get("question")
    answer = ""
    error = ""

    if not retriever or not llm or not docs:
        error = "Transcript not processed. Please submit a video first."
        return render_template("index.html", answer=answer, error=error)

    try:
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            chain_type="stuff",
            return_source_documents=True
        )
        result = qa_chain({"query": question})
        answer = result["result"]

    except Exception as e:
        error = str(e)

    return render_template("index.html", answer=answer, transcript="", summary="", error=error)

if __name__ == "__main__":
    app.run(debug=True)
