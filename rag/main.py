from langchain_core.tools import tool
from langchain_pdfmuse import PdfmuseLoader
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from dotenv import dotenv_values
from langchain_core.vectorstores import InMemoryVectorStore
from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver

# Load the PDF document
pdf = Path(__file__).parent / "data" / "1706.03762v7.pdf"
docs = PdfmuseLoader(str(pdf), mode="page").load()

#print(len(docs), docs[0].metadata)
#print(docs[0].page_content[:800])

# Chunk the document
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=145)
chunks = text_splitter.split_documents(docs)

# Embedding
config = dotenv_values(".env")
embeddings = OpenAIEmbeddings(api_key=config["OPENAI_API_KEY"]
            , model="text-embedding-3-small")

vector_store = InMemoryVectorStore(embeddings)
vector_store.add_documents(chunks)


TOP_K = 3
MIN_SCORE = 0.3

@tool("VectorStoreRetriever", description="Retrieve relevant chunks from the vector store")
def vector_store_retriever(query: str):
    response = vector_store.similarity_search_with_score(query, k=TOP_K)
    filtered_result = []
    for i, (doc, score) in enumerate(response):
        if score > MIN_SCORE:
            filtered_result.append({
                "rank": i,
                "score": round(score, 4),
                "page": doc.metadata.get("page"),
                "content": doc.page_content,
            })
    return filtered_result

# test = vector_store_retriever.invoke({"query": "What is multi-head attention?"})
# print(test)

model = init_chat_model(
    "openai:gpt-4o-mini",
    api_key= config["OPENAI_API_KEY"],
    temperature=0.5,
    timeout=200,
    max_tokens=10000, # Model gpt-4o-mini supports up to 16,384 output tokens.
)

checkpointer = InMemorySaver()

agent = create_agent(
    model=model,
    tools=[vector_store_retriever],
    system_prompt="You are a helpful assistant. You help to answer questions about `Attention is all you need` paper ",
    checkpointer=checkpointer,
)

content = "What is multi-head attention?"

response = agent.invoke(
    {"messages": [{"role": "user", "content": content}]},
    config={"configurable": {"thread_id": "1"}},
)

print("\ncreate_agent:")
print(response["messages"][-1].content_blocks)
print("\ncreate_deep_agent:")

# retriever = vector_store.as_retriever()
# results = retriever.invoke(query)
# page = results[0].page_content
# print(page)

# print(len(docs), "pages ->", len(chunks), "chunks")
# print(chunks[0].metadata)
# print(chunks[0].page_content)