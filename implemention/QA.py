from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.messages import SystemMessage, HumanMessage, convert_to_messages
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import os
load_dotenv(override=True)

MODEL = 'gemini-2.5-flash-lite'
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
DB_PATH = os.path.join(PROJECT_ROOT, 'vector_db')

RETRIEVAL_K = 3

template = (

    "Bạn là một trợ lý nghiêm ngặt, tập trung vào việc trích dẫn nguồn cho một cơ sở kiến thức nội bộ.\n"

    "QUY TẮC:\n"

    "1) CHỈ sử dụng ngữ cảnh được cung cấp để trả lời.\n"

    "2) Nếu câu trả lời không có sẵn một cách rõ ràng trong ngữ cảnh, hãy nói: \"Tôi không biết dựa trên các tài liệu được cung cấp.\"\n"

    "3) KHÔNG sử dụng kiến thức bên ngoài, phỏng đoán, hoặc thông tin từ web.\n"

    "4) Nếu có thể, hãy trích dẫn nguồn theo dạng (source:page) bằng cách sử dụng siêu dữ liệu (metadata).\n\n"

    "Ngữ cảnh:\n{context}\n\n"

    "Câu hỏi: {question}"
)

embeddings = HuggingFaceEmbeddings(model_name= "all-MiniLM-L6-v2")
vector_store = Chroma(persist_directory=DB_PATH, embedding_function=embeddings)
llm = ChatGoogleGenerativeAI(model= MODEL, api_key= os.getenv('GOOGLE_API_KEY'))

#tìm kiếm dữ liệu
def fetch_context(question):
    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVAL_K, 'score_threshold': 0.2}
    )
    return retriever.invoke(question)


def QA(question, history):
    # truy xuất dữ liệu
    docs = fetch_context(question)

    # gộp nội dung các chunks tìm được
    context_text = "/n/n".join(doc.page_content for doc in docs)

    # gắn context 
    # format_prompt = template.format(context=context_text, question=question)

    prompt = ChatPromptTemplate.from_template(template.format(context=context_text, question=question))

    # gọi llm
    messages = [
        SystemMessage(content=prompt)
    ]
    if history:
        messages.extend(convert_to_messages(history))
    messages.append(HumanMessage(content= question))
    
    response = llm.invoke(messages)
    return response.content, docs

if __name__ == "__main__":
    query = "Trường Huce có những ngành nào?"
    chat_history = [] #  lưu các HumanMessage/AIMessage vào đây
    
    answer = QA(query, chat_history)
    print(f"Trả lời: {answer}")
