import gradio as gr
from dotenv import load_dotenv
from implemention.QA import QA

load_dotenv(override=True)
# create UI
def format_context(context):
    result = "<h2 style='color: #ff7800;'>Relevant Context</h2>\n\n"
    for doc in context:
        result += f"<span style='color: #ff7800;'>Source: {doc.metadata['source']}</span>\n\n"
        result += doc.page_content + "\n\n"
    return result

def chat(history, message):
    prior = history[:-1]
    answer, context = QA(message, prior)
    history.append({"role": "assistant", "content": answer})
    return history, format_context(context)
    
def main():
    def put_user_message(history, message):
        history.append({"role": "user", "content": message})
        return history, "", message
    
    theme = gr.themes.Soft(font=["Inter", "system-ui", "sans-serif"])

    with gr.Blocks(title="Assistant") as demo:
        gr.Markdown("#Assistant")
        current_msg = gr.State("")
        
        with gr.Row():
            with gr.Column(scale=2):
                chatbot = gr.Chatbot(
                    height=500,
                )
                message_input = gr.Textbox(
                    label="Message", 
                    placeholder="Type your message...",
                )
            with gr.Column(scale=1):
                context_display = gr.HTML(elem_id="context-display", label="Context")

        message_input.submit(
            put_user_message,
            inputs=[chatbot, message_input],
            outputs=[chatbot, message_input, current_msg]
        ).then(
            chat,
            inputs=[chatbot, current_msg],
            outputs=[chatbot, context_display]
        )
        demo.queue()
        demo.launch(theme=theme)

if __name__ == "__main__":
    main()  