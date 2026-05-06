# 🧠 SimpleRAG - Trợ Lý Hỏi Đáp Thông Minh Với Kiến Thức Nội Bộ

Dự án **SimpleRAG** là một hệ thống hỏi đáp thông minh dựa trên kỹ thuật **Retrieval-Augmented Generation (RAG)**. Hệ thống cho phép truy xuất thông tin từ cơ sở dữ liệu tài liệu nội bộ (định dạng Markdown `.md`) để sinh câu trả lời chính xác, khách quan và đáng tin cậy bằng cách sử dụng mô hình ngôn ngữ lớn.

Hệ thống được tích hợp giao diện người dùng trực quan bằng **Gradio**, phân tách rõ ràng giữa câu trả lời trò chuyện và phần ngữ cảnh gốc được trích xuất (Context), giúp người dùng dễ dàng đối chiếu thông tin.

---

## ✨ Tính Năng Nổi Bật

- **🔄 Semantic Chunking**: Sử dụng phương pháp chia tách văn bản dựa trên ngữ nghĩa (`SemanticChunker` kết hợp với Embeddings `all-MiniLM-L6-v2`), giúp bảo toàn trọn vẹn mạch ý nghĩa của các đoạn tài liệu thay vì chia nhỏ cơ học theo độ dài chữ.
- **💾 Chroma Vector Database**: Lưu trữ và tìm kiếm vector nội bộ hiệu quả bằng cơ sở dữ liệu vector ChromaDB cục bộ với chiến lược khoảng cách Cosine (`COSINE`).
- **🎨 Giao Diện Gradio Premium**: Thiết kế UI mượt mà với theme `Soft` hiện đại, chia cột thông minh: một bên hiển thị hội thoại, một bên hiển thị tài liệu nguồn (Relevant Context) có highlight màu cam bắt mắt.
- **💬 Trò Chuyện Có Lịch Sử (Memory)**: Khả năng ghi nhớ ngữ cảnh hội thoại trước đó, cho phép hỏi tiếp các câu lệnh liên quan một cách tự nhiên.
- **⚠️ Kiểm Soát Ảo Tưởng Nghiêm Ngặt (Strict QA Rules)**: System Prompt cấu hình chặt chẽ để mô hình **CHỈ** sử dụng tài liệu được cung cấp và từ chối trả lời ("Tôi không biết...") nếu thông tin nằm ngoài phạm vi tài liệu.

---

## 📂 Sơ Đồ Thư Mục Dự Án

```text
SimpleRAG/
├── data/                       # Thư mục lưu trữ tài liệu đầu vào
├── implemention/               # Thư mục chứa logic lõi của hệ thống RAG
│   ├── ingest.py               # Nạp tài liệu, phân đoạn ngữ nghĩa, tạo vector và lưu DB
│   ├── QA.py                   # Tìm kiếm ngữ cảnh tương đồng & kết nối mô hình LLM sinh câu trả lời
│   └── vector_db/              # Cơ sở dữ liệu ChromaDB cục bộ (Được tạo tự động sau khi ingest)
├── app.py                      # Giao diện Gradio tương tác người dùng (Web Application)
├── .env                        # Chứa các biến môi trường bí mật (API Key)
├── .gitignore                  # Cấu hình bỏ qua các file thừa không push lên Git
└── README.md                   # Tài liệu hướng dẫn sử dụng này
```

---

## 🛠️ Quy Trình Hoạt Động (System Architecture)

### 1. Luồng Nạp Dữ Liệu (Ingestion Pipeline)
```mermaid
graph TD
    A[Thư mục dữ liệu: data/] -->|Quét tất cả file .md| B[DirectoryLoader & UnstructuredFileLoader]
    B -->|Tải tài liệu| C[Semantic Chunker - HuggingFaceEmbeddings]
    C -->|Tạo các phân đoạn ngữ nghĩa| D[Tạo Embedding - all-MiniLM-L6-v2]
    D -->|Lưu trữ vector| E[Chroma Vector Database - vector_db/]
```

### 2. Luồng Truy Vấn & Sinh Trả Lời (Retrieval & Generation Pipeline)
```mermaid
graph TD
    UserQuery[Câu hỏi từ người dùng] -->|Tải lịch sử chat| Chat[Chat History]
    UserQuery -->|Tìm kiếm tương đồng| VectorDB[Chroma Vector Store]
    VectorDB -->|Lấy ra top 3 chunks có điểm tương đồng cao nhất| Context[Relevant Contexts]
    Context -->|Nhúng vào System Prompt| SystemPrompt[Prompt Template]
    Chat & UserQuery & SystemPrompt -->|Gửi Payload| LLM[LLM]
    LLM -->|Sinh phản hồi| FinalAnswer[Hiển thị câu trả lời + Chi tiết tài liệu nguồn]
```

---

## 🚀 Hướng Dẫn Cài Đặt & Sử Dụng

### Bước 1: Tạo Môi Trường Ảo (Virtual Environment)
Bạn nên tạo môi trường ảo Python để tránh xung đột thư viện giữa các dự án:
```bash
# Tạo môi trường ảo
python -m venv .venv

# Kích hoạt môi trường ảo (Windows)
.venv\Scripts\activate

# Kích hoạt môi trường ảo (Linux/macOS)
source .venv/bin/activate
```

### Bước 2: Cài Đặt Các Thư Viện Cần Thiết
Cài đặt các gói phụ thuộc phục vụ cho việc xử lý RAG và giao diện người dùng:
```bash
pip install langchain langchain-chroma langchain-google-genai langchain-huggingface langchain-community langchain-experimental gradio python-dotenv unstructured sentence-transformers
```

### Bước 3: Cấu Hình Biến Môi Trường (`.env`)
Tạo file `.env` tại thư mục gốc của dự án và điền khóa API Gemini của bạn:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
```
--- 
Dùng api_key của google vì free =)))))

## 🏃 Chạy Ứng Dụng

### 1. Bước 1: Nhúng Dữ Liệu (Ingest Data)
Hãy chắc chắn rằng bạn đã đặt các file tài liệu `.md` của mình vào thư mục `data/`. Sau đó chạy lệnh dưới đây để khởi động pipeline nạp dữ liệu:
```bash
python implemention/ingest.py
```
Sau khi hoàn tất, hệ thống sẽ in ra số lượng văn bản nạp thành công và tạo thư mục `vector_db` để lưu trữ dữ liệu vector.

### 2. Bước 2: Khởi Chạy Giao Diện Hỏi Đáp (Web Chat)
Chạy tệp `app.py` để mở giao diện web tương tác trực quan:
```bash
python app.py
```
Màn hình console sẽ hiển thị địa chỉ máy chủ cục bộ, ví dụ: **`http://127.0.0.1:7860`**. Hãy mở liên kết này trên trình duyệt để bắt đầu đặt câu hỏi cho trợ lý thông minh của bạn!

---

## 💡 Chi Tiết Kỹ Thuật Lõi

- **Semantic Chunking**: Thay vì chia nhỏ văn bản theo số ký tự cố định dễ gây mất mát thông tin giữa chừng, `SemanticChunker` của LangChain Experimental phân tích sự thay đổi ngữ nghĩa giữa các câu dựa trên embeddings của HuggingFace, giúp chia cắt văn bản một cách thông minh và trọn vẹn ngữ nghĩa hơn.
- **HuggingFace Embeddings**: Sử dụng mô hình `all-MiniLM-L6-v2` chuyển hóa văn bản thành vector có kích thước 384 chiều, hoạt động hoàn toàn cục bộ giúp tăng tốc độ xử lý và bảo mật dữ liệu tuyệt đối.
- **ChromaDB**: Cơ sở dữ liệu mã nguồn mở lưu trữ dưới dạng file cục bộ trực tiếp trong thư mục `vector_db`, hỗ trợ tìm kiếm láng giềng gần nhất cực kỳ nhanh chóng.
