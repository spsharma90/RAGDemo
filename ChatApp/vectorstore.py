from langchain_community.vectorstores import PGVector
from langchain_huggingface import HuggingFaceEmbeddings

embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-base-en",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

pg_vector = PGVector(
    connection_string="postgresql+psycopg2://postgres:root@localhost/ChatbotDB",
    embedding_function=embedding_model,
    collection_name="documents",
)
